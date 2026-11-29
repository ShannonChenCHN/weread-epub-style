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

# 封面专用色（2026-11-29 改版）：墨蓝底 + 米白字 + 一点陶土红。
# 不用正文那套米色纸底——书架上米色封面扎堆，深色封面在缩略图里也认得出。
COVER_INK_TOP = (0x26, 0x39, 0x4C)
COVER_INK_BOTTOM = (0x1C, 0x2B, 0x3A)
COVER_CREAM = (0xF6, 0xF1, 0xE6)
COVER_CLAY = (0xCF, 0x70, 0x57)
COVER_SS = 2  # 封面超采样倍数：按 2 倍画再降采样，字边更干净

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
# 公式里的变量要斜体：数学排版的铁律（变量斜体、函数名与单位正体）
FONT_LATIN_ITALIC = [
    ("/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf", 0),
    ("/System/Library/Fonts/Supplemental/Times New Roman.ttf", 0),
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


def make_formula(out: Path):
    """整行公式出图：k = 1 /（1 − c），编号（2.1）画在图内右侧。

    为什么只能出图：分式要画一条横线、把分子分母上下对齐，CSS 里没有这个东西，
    真机又不支持 flex/grid，负 margin 叠层在不同字号下会错位。
    画布 720 宽、透明底、字色取正文墨色：微信读书会把超过版心的图按比例缩，
    720 缩到手机上约 362，正好两倍密度，笔画不发虚。

    编号画在图内（不是图下的式题），照《宏观经济学二十五讲》的做法：
    那条书里每张带编号的式图，都是整版心宽的一条，公式在左/居中、编号顶右缘。
    好处是编号与公式永远对齐，读者放大缩小都不会错位；坏处是图的右侧必须留出
    编号的位置，公式再宽也不能碰右缘——所以居中对象是「版心减编号」这一整条，
    不是纯粹的版心中心。编号用全角括号配 Times 数字，与正文式号写法一致。
    """
    w, h, em = 720, 150, 44
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    f_roman = pick_font(FONT_LATIN, em)
    f_ital = pick_font(FONT_LATIN_ITALIC, em)
    f_cjk = pick_font(FONT_SERIF_REGULAR, int(em * 0.8))
    f_num = pick_font(FONT_LATIN, int(em * 0.8))

    def seg_w(segs):
        total = 0
        for text, font in segs:
            left, _, right, _ = draw.textbbox((0, 0), text, font=font)
            total += right - left
        return total

    def draw_segs(x_left, y, segs, vanchor):
        x = x_left
        for text, font in segs:
            draw.text((x, y), text, font=font, fill=INK, anchor="l" + vanchor)
            left, _, right, _ = draw.textbbox((0, 0), text, font=font)
            x += right - left

    # 编号：（2.1）——全角括号 + Times 数字，右端距画布 14px（2 倍密度下约 7px）。
    # 按「墨迹右缘」对齐，不按字宽：全角右括号自带一大截右侧边距，
    # 用字宽顶边会让编号看着往左缩进十几个像素。
    num_segs = [("\uff08", f_cjk), ("2.1", f_num), ("\uff09", f_cjk)]
    probe = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pdraw = ImageDraw.Draw(probe)
    px = 0
    for text, font in num_segs:
        pdraw.text((px, h // 2), text, font=font, fill=INK, anchor="lm")
        left, _, right, _ = pdraw.textbbox((0, 0), text, font=font)
        px += right - left
    pb = probe.getbbox()
    x_num = w - 14 - pb[2]

    # 左半截：k = （变量斜体，等号正体）
    head = [("k", f_ital), (" = ", f_roman)]
    # 右半截：1 /（1 − c）；减号用 U+2212，两侧留空格，c 斜体
    num = [("1", f_roman)]
    den = [("1 \u2212 ", f_roman), ("c", f_ital)]

    bar_gap = 12
    frac_w = max(seg_w(num), seg_w(den)) + 16
    gap_head = 14

    # 公式在「版心 − 编号」这一条里居中，避免压到右边的编号
    body_w = x_num - 14
    total = seg_w(head) + gap_head + frac_w
    x_head = (body_w - total) / 2
    y_bar = h // 2

    for text, font in head:
        draw.text((x_head, y_bar), text, font=font, fill=INK, anchor="lm")
        left, _, right, _ = draw.textbbox((0, 0), text, font=font)
        x_head += right - left

    xf = x_head + gap_head + frac_w / 2
    draw_segs(xf - seg_w(num) / 2, y_bar - bar_gap, num, "s")
    draw_segs(xf - seg_w(den) / 2, y_bar + bar_gap, den, "a")
    # 分数线 2px：画布是两倍密度，落到屏幕上正好 1px
    draw.line([(xf - frac_w / 2, y_bar), (xf + frac_w / 2, y_bar)], fill=INK, width=2)

    draw_segs(x_num, y_bar, num_segs, "m")

    path = out / "fig-formula.png"
    img.save(path, "PNG", optimize=True)
    return path


def make_glyph(out: Path, base="M", sup="d", sub="1"):
    """行内字形图：上下标挂在同一个基位上，供图文混排插进段落。

    纯文字做不到「同一基位上下各挂一个」（要绝对定位，阅读器里没有）。把这一小组
    字形画成小图、当行内图插进去，是做得到的，但有两个参数必须一起给对：

    1）宽高用 em 给。图的底边贴基线，字号一变，px 尺寸的图立刻与字脱节。
    2）图底不留白——下标本身就伸到基线以下。图底对齐基线时，下标的下沉量会把整组字
       顶起同样的高度，所以 CSS 要配一条等量的负 vertical-align 压回去。

    函数把三个数一并打印出来（width / height / 下压量），直接填进 .gx 类名。
    本机实测：60px 字号下，图内基线落点与正文基线的误差 <2px（即 <0.03em）。
    """
    em = 68  # 4 倍密度：正文 17px 时 1em = 68px
    f_base = pick_font(FONT_LATIN_ITALIC, em)
    f_sup = pick_font(FONT_LATIN_ITALIC, int(em * 0.66))
    f_sub = pick_font(FONT_LATIN, int(em * 0.66))

    tmp = Image.new("RGBA", (600, 500), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bx, by = 60, 300
    d.text((bx, by), base, font=f_base, fill=INK, anchor="ls")
    _, _, br, _ = d.textbbox((bx, by), base, font=f_base, anchor="ls")
    cx = br - int(em * 0.03)  # 上下标同一起点，只让掉斜体右探
    d.text((cx, by - int(em * 0.40)), sup, font=f_sup, fill=INK, anchor="ls")
    d.text((cx, by + int(em * 0.19)), sub, font=f_sub, fill=INK, anchor="ls")

    box = tmp.getbbox()
    ink = tmp.crop(box)
    descent = box[3] - by  # 墨迹落到基线下多少 = 下压量

    canvas = Image.new("RGBA", (ink.width + 4, ink.height), (0, 0, 0, 0))
    canvas.paste(ink, (2, 0))  # 底部不留白
    path = out / "glyph-m1d.png"
    canvas.save(path, "PNG", optimize=True)

    w, h = canvas.size
    print(f"  字形图 {base}{sup}/{sub}：{w}x{h}px → width:{w/em:.3f}em "
          f"height:{h/em:.3f}em vertical-align:-{descent/em:.2f}em")
    return path


def draw_tracked(draw, cx, cy, text, font, tracking, fill):
    """以 (cx, cy) 为视觉中心画一行带字距的字。

    字距按 em 比例给；逐字落笔而不是整串 draw.text，Pillow 没有 letter-spacing。
    居中按首末两字的墨迹边界算，不含字身两侧的空白——字距大时按步进宽居中会偏。
    """
    sp = tracking * font.size
    widths = [font.getlength(ch) for ch in text]
    left = draw.textbbox((0, 0), text[0], font=font)[0]
    right = widths[-1] - draw.textbbox((0, 0), text[-1], font=font)[2]
    total = sum(widths) + sp * (len(text) - 1) - left - right
    asc, desc = font.getmetrics()
    x = cx - total / 2 - left
    y = cy - (asc + desc) / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill)
        x += w + sp


def make_cover(out: Path):
    w, h = 1000 * COVER_SS, 1500 * COVER_SS
    # 底色：上浅下深的竖向渐变，先画 1 像素宽的色带再横向拉满
    band = Image.new("RGB", (1, h))
    band.putdata([
        tuple(int(COVER_INK_TOP[i] + (COVER_INK_BOTTOM[i] - COVER_INK_TOP[i]) * y / (h - 1))
              for i in range(3))
        for y in range(h)
    ])
    img = band.resize((w, h), Image.BILINEAR).convert("RGBA")

    # 一圈半透明米白细边框
    frame = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(frame).rectangle([56 * COVER_SS, 56 * COVER_SS,
                                     w - 57 * COVER_SS, h - 57 * COVER_SS],
                                    outline=COVER_CREAM + (66,), width=2 * COVER_SS)
    img = Image.alpha_composite(img, frame)

    draw = ImageDraw.Draw(img)
    cx = w / 2
    draw_tracked(draw, cx, 585 * COVER_SS, "微信读书",
                 pick_font(FONT_SERIF_BOLD, 172 * COVER_SS), 0.08, COVER_CREAM)
    draw_tracked(draw, cx, 786 * COVER_SS, "EPUB样板书",
                 pick_font(FONT_SERIF_BOLD, 122 * COVER_SS), 0.05, COVER_CREAM)
    # 书名与署名之间只放一道陶土红短线，不再加副标题和装饰线
    draw.rectangle([cx - 36 * COVER_SS, 920 * COVER_SS, cx + 36 * COVER_SS - 1, 928 * COVER_SS - 1],
                   fill=COVER_CLAY)
    draw_tracked(draw, cx, 1046 * COVER_SS, "大肥鱼",
                 pick_font(FONT_SERIF_REGULAR, 50 * COVER_SS), 0.22, COVER_CREAM + (219,))
    draw_tracked(draw, cx, 1368 * COVER_SS, "非官方示例 · 开源项目",
                 pick_font(FONT_SERIF_REGULAR, 27 * COVER_SS), 0.14, COVER_CREAM + (133,))

    img = img.convert("RGB").resize((1000, 1500), Image.LANCZOS)
    # 书架缩略图读的是 baseline JPEG：不存渐进式、不带 ICC
    path = out / "cover.jpg"
    img.save(path, "JPEG", quality=92, optimize=True, progressive=False)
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


def make_fig_tall(out: Path):
    """竖图示例：一屏就是一屏的上限。

    高图没有 CSS 杠杆可用——阅读器按图片像素尺寸排，写 max-height 也不保证生效，
    更没有 vh。所以「多高」必须在这一步定：画布 720×1080（2:3），缩到版心宽 360
    之后高 540，手机上就是大半屏。真要它矮，只能重排内容，不能靠样式压。
    """
    w, h = 720, 1080
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    base_y, plot_left, plot_right = 960, 90, 660
    grid = (217, 207, 189, 255)
    bar_fill = (240, 232, 215, 255)

    # 横向网格 + 刻度标注（0 / 20 / 40 / 60 / 80）
    f_axis = pick_font(FONT_LATIN, 30)
    for i in range(5):
        y = base_y - i * 210
        draw.line([(plot_left, y), (plot_right, y)], fill=grid, width=2 if i == 0 else 1)
        draw.text((plot_left - 18, y), str(i * 20), font=f_axis, fill=MUTED, anchor="rm")

    bars = [("2022", 300), ("2023", 420), ("2024", 540), ("2025", 650), ("2026", 780)]
    bw, gap = 82, 34
    x = plot_left + ((plot_right - plot_left) - (len(bars) * bw + (len(bars) - 1) * gap)) // 2
    f_year = pick_font(FONT_LATIN, 32)
    for year, val in bars:
        top = base_y - val
        draw.rectangle([x, top, x + bw - 1, base_y - 1], fill=bar_fill, outline=ACCENT + (255,), width=2)
        draw.text((x + bw // 2, base_y + 34), year, font=f_year, fill=MUTED, anchor="mm")
        x += bw + gap

    path = out / "fig-tall.png"
    img.save(path, "PNG", optimize=True)
    return path


def make_fig_wide(out: Path):
    """宽图示例：缩得最狠，字要按缩完的尺寸反推。

    画布 720×190，缩到版心宽 360 之后只剩一半，高 95。画布上 28px 的字落到屏幕是
    14px——正好是能读的下限。同一张图若按 1440 宽画，缩完只剩四分之一，字就糊了。
    """
    w, h = 720, 190
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    boxes = ["草稿", "校对", "打包", "上架"]
    bw, bh, gap = 130, 70, 60
    total = len(boxes) * bw + (len(boxes) - 1) * gap
    x = (w - total) // 2
    y0 = (h - bh) // 2
    f_box = pick_font(FONT_SERIF_BOLD, 30)

    for i, label in enumerate(boxes):
        draw.rectangle([x, y0, x + bw - 1, y0 + bh - 1],
                       fill=(240, 232, 215, 255), outline=ACCENT + (255,), width=2)
        draw.text((x + bw // 2, y0 + bh // 2), label, font=f_box, fill=INK, anchor="mm")
        if i < len(boxes) - 1:
            ax0, ax1 = x + bw + 12, x + bw + gap - 12
            cy = y0 + bh // 2
            draw.line([(ax0, cy), (ax1 - 6, cy)], fill=ACCENT + (255,), width=2)
            draw.line([(ax1 - 14, cy - 7), (ax1 - 6, cy), (ax1 - 14, cy + 7)],
                      fill=ACCENT + (255,), width=2)
        x += bw + gap

    path = out / "fig-wide.png"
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
        "fig-formula.png",
        "fig-tall.png",
        "fig-wide.png",
        "glyph-m1d.png",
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
        make_formula(out),
        make_fig_tall(out),
        make_fig_wide(out),
        make_glyph(out),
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
