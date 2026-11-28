#!/usr/bin/env python3
"""装配并打包《微信读书 EPUB 样板书》。

    python3 epub/build_sample.py --sync-css     # 同步样式模板后打包
    python3 epub/build_sample.py --check        # 只校验，不出包

设计原则：
1. 只用标准库，不装任何依赖；
2. 打包顺序写死并自检：mimetype → META-INF/container.xml → OEBPS/content.opf → 其余按路径排序；
3. 能用机器检查的规则一律写成断言，包括「样式表必须与公共模板逐字节一致」；
4. 固定条目时间戳，同一份源码构建两次得到逐字节相同的包。
"""

import argparse
import re
import shutil
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
SRC = ROOT / "src"
OEBPS = SRC / "OEBPS"
TEMPLATE_CSS = REPO / "assets" / "weread-safe.css"
BOOK_CSS = OEBPS / "style.css"
DEFAULT_OUT = ROOT / "weread-epub-style-sample-1.0.epub"

WORD_MIN, WORD_MAX = 11000, 13500
EXPECT_XHTML, EXPECT_SPINE = 22, 21
FIXED_TIME = (2026, 11, 28, 0, 0, 0)

CJK = re.compile(r"[\u4e00-\u9fff]")
# 盘古之白：汉字与西文/数字之间的半角空格。全角空格不在此列（章扉页下推、CIP 对齐要用）
PANGU = re.compile(r"[\u4e00-\u9fff][ \u00a0][A-Za-z0-9]|[A-Za-z0-9][ \u00a0][\u4e00-\u9fff]")
TAG = re.compile(r"<[^>]+>")


class CheckError(SystemExit):
    pass


def fail(msg):
    raise CheckError("✗ " + msg)


# --------------------------------------------------------------------------- #
# 静态检查
# --------------------------------------------------------------------------- #

def check_css(path: Path):
    text = path.read_text(encoding="utf-8")
    code = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    low = code.lower()

    if "text-indent" in low:
        fail("样式表出现 text-indent（被 App 接管）")
    if "line-height" in low:
        fail("样式表出现 line-height（被 App 接管）")
    if "@media" in low:
        fail("样式表出现 @media（真机不可靠）")
    if "::" in code:
        fail("样式表出现伪元素")
    if re.search(r"font-size\s*:\s*[\d.]+px", low):
        fail("样式表用 px 写字号（会被压回正文大小）")
    if re.search(r"font-family\s*:", low) and re.search(r"font-family:(?!\s)", low):
        fail("font-family 冒号后缺空格（整条声明会被丢弃）")

    headers = []
    for line in code.splitlines():
        if "{" in line:
            headers.append(line.split("{")[0].strip())
    for h in headers:
        if not h:
            continue
        if "," in h:
            fail("选择器使用了逗号分组：%s" % h)
        if re.search(r"\s", h):
            fail("选择器含空格（后代选择器）：%s" % h)
        if ":" in h:
            fail("选择器含伪类：%s" % h)

    return len(headers)


def check_content():
    xhtmls = sorted(OEBPS.glob("*.xhtml"))
    if len(xhtmls) != EXPECT_XHTML:
        fail("xhtml 数量为 %d，期望 %d" % (len(xhtmls), EXPECT_XHTML))

    words = 0
    for p in xhtmls:
        try:
            ET.parse(p)
        except ET.ParseError as exc:
            fail("%s 不是合法 XML：%s" % (p.name, exc))
        text = p.read_text(encoding="utf-8")
        if 'style="' in text:
            fail("%s 含内联 style" % p.name)
        if 'href="#' in text:
            fail("%s 含章内锚点跳转" % p.name)
        if "<figure" in text or "<figcaption" in text:
            fail("%s 使用了 figure / figcaption" % p.name)
        if "text-indent" in text:
            fail("%s 含 text-indent" % p.name)
        for img in re.findall(r"<img\b[^>]*>", text):
            if "alt=" not in img:
                fail("%s 有 img 缺 alt" % p.name)
        if p.name != "nav.xhtml":
            body = text.split("<body", 1)[1].split(">", 1)[1].rsplit("</body>", 1)[0]
            plain = TAG.sub("", body)
            words += len(CJK.findall(plain))

            bad = PANGU.search(plain)
            if bad:
                fail("%s 有中西文之间的空格（盘古之白）：…%s…" % (p.name, plain[max(0, bad.start() - 6):bad.end() + 6]))

            if "ShannonChenCHN" in text.replace("github.com/ShannonChenCHN", ""):
                fail("%s 里还有旧署名（作者现为「大肥鱼」）" % p.name)

            # 图题/表题在上、图注/表注在下
            if 'class="cap-t"' in text:
                i_t = text.find('class="cap-t"')
                i_s = text.find('class="cap-s"')
                if i_s < 0:
                    fail("%s 有图题却没有图注（cap-t / cap-s 必须成对）" % p.name)
                if i_s < i_t:
                    fail("%s 的图注排在图题之前（应当图题在上、图注在下）" % p.name)

    if not (WORD_MIN <= words <= WORD_MAX):
        fail("正文字数 %d 不在 [%d, %d] 区间" % (words, WORD_MIN, WORD_MAX))

    # 清单与 spine
    opf = OEBPS / "content.opf"
    try:
        tree = ET.parse(opf)
    except ET.ParseError as exc:
        fail("content.opf 不是合法 XML：%s" % exc)

    ns = {"opf": "http://www.idpf.org/2007/opf"}
    package = tree.getroot()
    if package.get("version") != "3.0":
        fail("package/@version 不是 3.0")

    items = {el.get("id"): el for el in package.findall(".//opf:item", ns)}
    for item in items.values():
        href = item.get("href")
        if not (OEBPS / href).exists():
            fail("清单里的文件不存在：%s" % href)

    spine = [el.get("idref") for el in package.findall(".//opf:itemref", ns)]
    if len(spine) != EXPECT_SPINE:
        fail("spine 条目 %d，期望 %d" % (len(spine), EXPECT_SPINE))
    for idref in spine:
        if idref not in items:
            fail("spine 引用了不存在的 id：%s" % idref)
        if items[idref].get("properties") and "nav" in items[idref].get("properties"):
            fail("导航文件不能放进 spine")

    nav_ids = [i for i, el in items.items() if el.get("properties") == "nav"]
    if len(nav_ids) != 1:
        fail("应当有且仅有一个 nav 文档")

    cover_ids = [i for i, el in items.items() if (el.get("properties") or "").find("cover-image") >= 0]
    if len(cover_ids) != 1:
        fail("封面图必须且只能标一次 cover-image")

    meta_cover = [el for el in package.findall(".//opf:meta", ns) if el.get("name") == "cover"]
    if not meta_cover:
        fail("metadata 缺少 <meta name=\"cover\">")

    # 导航与清单一致
    nav = (OEBPS / "nav.xhtml").read_text(encoding="utf-8")
    for href in re.findall(r'href="([^"]+\.xhtml)"', nav):
        if not (OEBPS / href).exists():
            fail("nav 指向不存在的文件：%s" % href)

    # 样式表必须与公共模板逐字节一致
    if BOOK_CSS.read_bytes() != TEMPLATE_CSS.read_bytes():
        fail("src/OEBPS/style.css 与 assets/weread-safe.css 不一致，先跑 --sync-css")

    rules = check_css(BOOK_CSS)
    return words, len(xhtmls), len(spine), rules


# --------------------------------------------------------------------------- #
# 打包
# --------------------------------------------------------------------------- #

def build(out: Path, uid: str | None, date: str | None):
    stage = Path(tempfile.mkdtemp(prefix="weread-sample-"))
    try:
        shutil.copytree(SRC, stage / "src")
        stage_src = stage / "src"

        opf = stage_src / "OEBPS" / "content.opf"
        text = opf.read_text(encoding="utf-8")
        if uid:
            text = re.sub(r"<dc:identifier id=\"uid\">[^<]*</dc:identifier>",
                          '<dc:identifier id="uid">%s</dc:identifier>' % uid, text)
        if date:
            text = re.sub(r'(<meta property="dcterms:modified">)[^<]*(</meta>)',
                          r"\g<1>%s\g<2>" % date, text)
        opf.write_text(text, encoding="utf-8")

        entries = ["mimetype", "META-INF/container.xml", "OEBPS/content.opf"]
        rest = []
        for p in stage_src.rglob("*"):
            if p.is_file():
                rel = p.relative_to(stage_src).as_posix()
                if rel not in entries:
                    rest.append(rel)
        rest.sort()

        out.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for rel in entries + rest:
                data = (stage_src / rel).read_bytes()
                info = zipfile.ZipInfo(rel, date_time=FIXED_TIME)
                info.external_attr = 0o644 << 16
                info.compress_type = (
                    zipfile.ZIP_STORED if rel == "mimetype" else zipfile.ZIP_DEFLATED
                )
                z.writestr(info, data)

        with zipfile.ZipFile(out) as z:
            bad = z.testzip()
            if bad:
                fail("包内条目损坏：%s" % bad)
            names = z.namelist()
        if names[:3] != entries:
            fail("条目顺序不对，前三项是：%s" % names[:3])
        return out, len(names)
    finally:
        shutil.rmtree(stage, ignore_errors=True)


def sync_css():
    shutil.copyfile(TEMPLATE_CSS, BOOK_CSS)
    return BOOK_CSS.stat().st_size


def main():
    ap = argparse.ArgumentParser(description="装配并打包样板书")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--sync-css", action="store_true", help="把 assets/weread-safe.css 复制为书内 style.css")
    ap.add_argument("--uid", help="覆盖书的唯一标识（默认沿用 content.opf 里的值）")
    ap.add_argument("--date", help="覆盖 dcterms:modified，如 2026-11-28T00:00:00Z")
    ap.add_argument("--check", action="store_true", help="只校验，不打包")
    args = ap.parse_args()

    if args.sync_css:
        size = sync_css()
        print("· 同步样式表：%s（%d B）" % (BOOK_CSS.name, size))

    words, nxhtml, nspine, rules = check_content()
    print("· 校验通过：xhtml=%d spine=%d 字数=%d 规则=%d" % (nxhtml, nspine, words, rules))

    if args.check:
        # 顺带确认仓库里的成品包确实由当前源码构建（防止改了源码忘了重新打包）
        with tempfile.TemporaryDirectory() as tmp:
            fresh = Path(tmp) / "fresh.epub"
            build(fresh, None, None)
            if not DEFAULT_OUT.exists():
                fail("仓库里没有成品包：%s" % DEFAULT_OUT.name)
            if fresh.read_bytes() != DEFAULT_OUT.read_bytes():
                fail("成品包与当前源码不一致，先跑一次 python3 epub/build_sample.py")
        print("· 成品包与源码一致：%s" % DEFAULT_OUT.name)
        return

    out, nentries = build(args.out, args.uid, args.date)
    # 屏数估算：正文按每屏 400 字，另加封面、前置页与 5 张章扉页各占一屏
    screens = words / 400 + 13
    print("· 已写出 %s" % out)
    print("  条目 %d 个，体积 %.1f KB（约 %.0f 屏）"
          % (nentries, out.stat().st_size / 1024, screens))


if __name__ == "__main__":
    sys.exit(main())
