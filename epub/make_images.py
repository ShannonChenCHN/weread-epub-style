#!/usr/bin/env python3
"""生成《微信读书 EPUB 样板书》用的图片（一次性脚本，产物入库）。

产物写入 epub/src/OEBPS/images/，构建脚本 build_sample.py 只读不生成，
所以构建过程不依赖 Pillow，也不依赖本机字体。

    python3 epub/make_images.py

字体缺失会直接报错退出，不做静默回退——图片里的中文一旦缺字，
在微信读书里是不可修的（CSS 改不动位图）。
"""

import argparse
import shutil
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover
    sys.exit("需要 Pillow：python3 -m pip install --user Pillow")

ROOT = Path(__file__).resolve().parent
DEFAULT_OUT = ROOT / "src" / "OEBPS" / "images"
NOTE_SRC = ROOT.parent / "assets" / "note-badge-48.png"

PAPER = (246, 241, 230)
INK = (43, 42, 38)
ACCENT = (138, 59, 46)
MUTED = (107, 107, 98)
FAINT = (138, 138, 138)
FRAME = (217, 207, 189)

# (路径, ttc 索引, 说明)。优先宋体；Hiragino 作系统兜底。
FONT_SERIF_REGULAR = [
    ("/System/Library/Fonts/Supplemental/Songti.ttc", 6),
    ("/System/Library/Fonts/Supplemental/Songti.ttc", 7),
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
]
FONT_SERIF_BOLD = [
    ("/System/Library/Fonts/Supplemental/Songti.ttc", 1),
    ("/System/Library/Fonts/Supplemental/Songti.ttc", 0),
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 2),
]
FONT_LATIN = [
    ("/System/Library/Fonts/Supplemental/Times New Roman.ttf", 0),
    ("/System/Library/Fonts/Hiragino Sans GB.ttc", 0),
]


def pick_font(candidates, size):
    for path, index in candidates:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size, index=index)
            except OSError:
                continue
    raise SystemExit("找不到可用的中文字体，检查系统字体：%r" % (candidates,))


def fit_font(draw, text, candidates, target_width, start_size, min_size=24):
    """把字号缩到文字宽度不超过 target_width。"""
    size = start_size
    while size > min_size:
        font = pick_font(candidates, size)
        left, _, right, _ = draw.textbbox((0, 0), text, font=font)
        if right - left <= target_width:
            return font
        size -= 2
    return pick_font(candidates, min_size)


def make_cover(out: Path):
    w, h = 1000, 1500
    img = Image.new("RGB", (w, h), PAPER)
    draw = ImageDraw.Draw(img)

    draw.rectangle([48, 48, w - 49, h - 49], outline=FRAME, width=2)
    draw.rectangle([60, 60, w - 61, h - 61], outline=FRAME, width=1)

    line1 = "微信读书"
    line2 = "EPUB样板书"
    f1 = fit_font(draw, line1, FONT_SERIF_BOLD, 470, 104)
    f2 = fit_font(draw, line2, FONT_SERIF_BOLD, 530, 88)
    draw.text((w / 2, 520), line1, font=f1, fill=INK, anchor="mm")
    draw.text((w / 2, 650), line2, font=f2, fill=INK, anchor="mm")

    # 封面只留书名、署名与免责小字：副标题与装饰横线都不留（2026-11-28 按要求去掉）
    f_author = pick_font(FONT_SERIF_REGULAR, 42)
    draw.text((w / 2, 1024), "大肥鱼", font=f_author, fill=INK, anchor="mm")

    f_note = pick_font(FONT_SERIF_REGULAR, 24)
    draw.text((w / 2, 1362), "非官方示例·开源项目", font=f_note, fill=FAINT, anchor="mm")

    path = out / "cover.jpg"
    img.save(path, "JPEG", quality=88, optimize=True, progressive=True)
    return path


def make_rule(out: Path):
    # 画布必须比手机屏窄：微信读书按图片原始像素显示，CSS 定宽无效。
    # 1400 宽的画布在 375 的屏上会被缩到一半以下，线细到看不见。
    # 线宽画 1px、色取浅灰：1px 已是可控的最细值，再细只能靠减淡颜色。
    w, h, seg = 300, 20, 208
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    x0 = (w - seg) // 2
    draw.line([(x0, h // 2), (x0 + seg, h // 2)], fill=(138, 138, 138, 255), width=1)
    path = out / "rule-center.png"
    img.save(path, "PNG", optimize=True)
    return path


def make_fig_table(out: Path):
    """表格示例：整张表格画成图片（微信读书里复杂表格用截图，不用原生 table）。

    画布就是表格本身（720×304，四边零留白）：微信读书会把图整体缩放，
    画布上多余的空白最后都变成表格外面的一圈空气，排版上没有任何用处。
    画布越窄、字号越大，缩到屏宽之后越清楚。
    """
    w, row_h, rows = 720, 76, 4
    h = rows * row_h
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    x0, x1 = 0, w - 1
    bottom = h - 1
    cols = [240, 240, 240]
    top = 0

    line = (170, 160, 142, 255)
    head_bg = (238, 232, 218, 255)
    body_bg = (250, 247, 240, 255)

    # 行底色
    draw.rectangle([x0, top, x1, top + row_h], fill=head_bg)
    for r in range(1, rows):
        y = top + r * row_h
        draw.rectangle([x0, y, x1, y + row_h], fill=body_bg)

    # 1px 网格：最右与最下两条取到画布最后一像素，否则外框会缺两条边
    for r in range(rows + 1):
        y = min(top + r * row_h, bottom)
        draw.line([(x0, y), (x1, y)], fill=line, width=1)
    draw.line([(x0, top), (x0, bottom)], fill=line, width=1)
    cx = x0
    for c in cols:
        cx = min(cx + c, x1)
        draw.line([(cx, top), (cx, bottom)], fill=line, width=1)

    data = [
        ("处理方式", "三列的表格", "七列的表格"),
        ("原生table", "勉强可读", "挤成一团"),
        ("改成列表", "可读，层次变平", "层次全平"),
        ("出成图片", "保持原样", "保持原样"),
    ]
    f_head = pick_font(FONT_SERIF_BOLD, 30)
    f_body = pick_font(FONT_SERIF_REGULAR, 30)

    for r, row in enumerate(data):
        y = top + r * row_h + row_h // 2
        x = x0
        for c, text in enumerate(row):
            cx_cell = x + cols[c] // 2
            draw.text(
                (cx_cell, y), text,
                font=f_head if r == 0 else f_body,
                fill=INK,
                anchor="mm",
            )
            x += cols[c]

    path = out / "fig-table.png"
    img.save(path, "PNG", optimize=True)
    return path


def make_fig_plate(out: Path):
    """版心与页边：页面框 + 版心块 + 四边页边距标记，纯几何无文字。"""
    w, h = 900, 640
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    page = (70, 70, 830, 570)
    inner = (160, 140, 740, 500)

    # 版心：唯一实心块，视觉焦点
    draw.rectangle(inner, fill=(240, 232, 215, 255), outline=ACCENT + (255,), width=2)

    # 版心内的示意文本行
    for i in range(7):
        y = inner[1] + 34 + i * 46
        draw.line([(inner[0] + 30, y), (inner[2] - 30, y)], fill=(201, 189, 166, 255), width=2)

    # 四边页边距：细标记线 + 端部小刻度，不填充，避免糊成一块
    mark = (138, 59, 46, 150)
    cy_top = (page[1] + inner[1]) // 2
    cy_bot = (inner[3] + page[3]) // 2
    cx_left = (page[0] + inner[0]) // 2
    cx_right = (inner[2] + page[2]) // 2

    draw.line([(inner[0], cy_top), (inner[2], cy_top)], fill=mark, width=1)
    draw.line([(inner[0], cy_top - 6), (inner[0], cy_top + 6)], fill=mark, width=1)
    draw.line([(inner[2], cy_top - 6), (inner[2], cy_top + 6)], fill=mark, width=1)

    draw.line([(inner[0], cy_bot), (inner[2], cy_bot)], fill=mark, width=1)
    draw.line([(inner[0], cy_bot - 6), (inner[0], cy_bot + 6)], fill=mark, width=1)
    draw.line([(inner[2], cy_bot - 6), (inner[2], cy_bot + 6)], fill=mark, width=1)

    draw.line([(cx_left, inner[1]), (cx_left, inner[3])], fill=mark, width=1)
    draw.line([(cx_left - 6, inner[1]), (cx_left + 6, inner[1])], fill=mark, width=1)
    draw.line([(cx_left - 6, inner[3]), (cx_left + 6, inner[3])], fill=mark, width=1)

    draw.line([(cx_right, inner[1]), (cx_right, inner[3])], fill=mark, width=1)
    draw.line([(cx_right - 6, inner[1]), (cx_right + 6, inner[1])], fill=mark, width=1)
    draw.line([(cx_right - 6, inner[3]), (cx_right + 6, inner[3])], fill=mark, width=1)

    # 页面框最后画，防止被前面的填充盖住
    draw.rectangle(page, outline=(184, 171, 147, 255), width=2)

    path = out / "fig-plate.png"
    img.save(path, "PNG", optimize=True)
    return path


def make_fig_grid(out: Path):
    """字行与网格：等距基线 + 版心边线，纯几何无文字。"""
    w, h = 900, 520
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    left, right = 150, 750
    draw.line([(left, 60), (left, 460)], fill=(184, 171, 147, 255), width=2)
    draw.line([(right, 60), (right, 460)], fill=(184, 171, 147, 255), width=2)

    y = 80
    i = 0
    while y <= 460:
        heavy = i % 4 == 0
        draw.line(
            [(left, y), (right, y)],
            fill=(138, 59, 46, 220) if heavy else (201, 189, 166, 255),
            width=2 if heavy else 1,
        )
        y += 38
        i += 1

    # 左侧行高标注：一段短竖线跨越四个基线间距
    draw.line([(left - 26, 80), (left - 26, 232)], fill=(107, 107, 98, 255), width=2)
    draw.line([(left - 34, 80), (left - 18, 80)], fill=(107, 107, 98, 255), width=2)
    draw.line([(left - 34, 232), (left - 18, 232)], fill=(107, 107, 98, 255), width=2)

    path = out / "fig-grid.png"
    img.save(path, "PNG", optimize=True)
    return path


def main():
    ap = argparse.ArgumentParser(description="生成样板书图片")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--force", action="store_true", help="覆盖已存在的图片")
    args = ap.parse_args()

    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)

    if not NOTE_SRC.exists():
        sys.exit("缺少角标源图：%s" % NOTE_SRC)

    targets = [
        "cover.jpg",
        "rule-center.png",
        "fig-plate.png",
        "fig-grid.png",
        "fig-table.png",
        "note.png",
    ]
    if not args.force:
        exists = [n for n in targets if (out / n).exists()]
        if exists:
            sys.exit("已存在产物 %s；加 --force 覆盖" % ", ".join(exists))

    written = [
        make_cover(out),
        make_rule(out),
        make_fig_plate(out),
        make_fig_grid(out),
        make_fig_table(out),
    ]
    note_dst = out / "note.png"
    shutil.copyfile(NOTE_SRC, note_dst)
    written.append(note_dst)

    for path in written:
        with Image.open(path) as im:
            print("%-16s %s  %d×%d  %d B" % (
                path.name, im.mode, im.width, im.height, path.stat().st_size))


if __name__ == "__main__":
    main()
