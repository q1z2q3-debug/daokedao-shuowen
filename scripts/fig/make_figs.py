# -*- coding: utf-8 -*-
"""《说文》图一（纸本）与图二（义理 SVG）生成器。

用法：python3 scripts/fig/make_figs.py [课号 ...]     # 缺省画已定义的场景
产物：docs/assets/fig1/NNNa-tu1.jpg (1328×699)
      docs/assets/fig2/NNN.svg
"""
import os, sys, math, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F1 = os.path.join(ROOT, "docs/assets/fig1")
F2 = os.path.join(ROOT, "docs/assets/fig2")
SS = 3
W, H = 760, 400
KW = 0.95

PAPER = (245, 238, 222)
INK = (52, 48, 44)
FAINT = (118, 112, 102)
RED = (164, 92, 48)
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
KAI = "/usr/share/fonts/truetype/arphic/ukai.ttc"


def font(px, path=SERIF):
    return ImageFont.truetype(path, int(px * SS))


def skyline(im, n):
    """淡天色与远山、地纹：让纸面有层次，不空。"""
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(700 + n)
    top = (232, 228, 214)
    for i in range(0, int(150 * SS)):
        a = int(38 * (1 - i / (150.0 * SS)))
        d.line([(0, i), (W * SS, i)], fill=top + (a,))
    for i in range(int(320 * SS), H * SS):
        a = int(30 * ((i - 320 * SS) / (80.0 * SS)))
        d.line([(0, i), (W * SS, i)], fill=(226, 216, 196) + (min(a, 34),))
    # 远山两列（淡墨）
    for base, peak, amp, a in ((330, 250, 26, 26), (352, 292, 18, 40)):
        pts = []
        for x in range(-20, W + 30, 14):
            y = peak + amp * math.sin((x + rnd.randint(0, 12)) / 90.0) + rnd.randint(-5, 5)
            pts.append((x * SS, y * SS))
        d.line(pts, fill=(96, 92, 86) + (a,), width=int(1.6 * SS))
    # 四角淡赭老化
    for k in range(90):
        a = int(10 * (1 - k / 90.0))
        d.rectangle([k * SS, k * SS, W * SS - k * SS, H * SS - k * SS], outline=(196, 168, 132) + (a,))
    # 地纹
    for i in range(0, 46):
        y = (356 + rnd.randint(0, 34)) * SS
        d.line([(rnd.randint(0, 200) * SS, y), (rnd.randint(420, 760) * SS, y)], fill=FAINT + (32,), width=1)


def grass(im, x, y, n=5, a=90):
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(int(x) * 7 + int(y))
    for i in range(n):
        dx = rnd.randint(-14, 14)
        d.line([(x * SS, y * SS), ((x + dx) * SS, (y - rnd.randint(14, 30)) * SS)],
               fill=(88, 84, 78) + (a,), width=int(1.2 * SS))


def paper(n):
    img = Image.new("RGB", (W * SS, H * SS), PAPER)
    d = ImageDraw.Draw(img)
    rnd = random.Random(1000 + n)
    # 纸纹：极淡横纹与斜纹
    for i in range(0, H * SS, 18):
        d.line([(0, i), (W * SS, i + rnd.randint(-3, 3))], fill=(241, 233, 216), width=1)
    for _ in range(140):
        x, y = rnd.randint(0, W * SS), rnd.randint(0, H * SS)
        d.point((x, y), fill=(233, 225, 208))
    return img


def ink(d, pts, w=3.0, col=INK, alpha=255, jitter=0.0, head=True):
    """一笔墨线：折线密采样，笔压两端收锋中段饱满，端点圆头。"""
    raw = [(x * SS, y * SS) for x, y in pts]
    if jitter:
        raw = [(x + random.uniform(-jitter, jitter) * SS, y + random.uniform(-jitter, jitter) * SS) for x, y in raw]
    # 密采样
    dense = []
    for i in range(len(raw) - 1):
        ax, ay = raw[i]; bx, by = raw[i + 1]
        L = math.hypot(bx - ax, by - ay) or 1
        steps = max(2, int(L / (5 * SS)))
        for t in range(steps):
            dense.append((ax + (bx - ax) * t / steps, ay + (by - ay) * t / steps))
    dense.append(raw[-1])
    ww = w * SS * KW
    c = col + (alpha,) if len(col) == 3 else col

    wid = max(1, int(ww * 0.86))
    d.line(dense, fill=c, width=wid, joint="curve")
    # 收锋：两端各叠三枚递减圆
    if head:
        for q, sgn in ((dense[0], 1), (dense[-1], -1)):
            for k, f in enumerate((0.62, 0.42, 0.24)):
                r = ww * f
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=c)


def seal(img, n):
    d = ImageDraw.Draw(img, "RGBA")
    x, y = W * SS - 96 * SS, H * SS - 108 * SS
    s = 64 * SS
    d.rounded_rectangle([x, y, x + s, y + s], 6, fill=RED + (235,))
    f = font(26, KAI)
    d.text((x + s / 2, y + s / 2), "润泽", font=f, fill=(245, 238, 222), anchor="mm")


def caption(img, lines, x=96, y=46):
    """竖排题款：两列，右列先读（系列规矩）。"""
    d = ImageDraw.Draw(img, "RGBA")
    f = font(17)
    for i, t in enumerate(lines):
        cx = x - i * 30
        for j, ch in enumerate(t):
            d.text((cx * SS, (y + j * 25) * SS), ch, font=f, fill=INK + (205,), anchor="mt")


def refine(img):
    """洇墨：轻微模糊叠回，出宣纸味。"""
    blur = img.filter(ImageFilter.GaussianBlur(SS * 0.9))
    return Image.blend(img, blur, 0.16)


# ---------- 场景 ----------

def s001(im):
    d = ImageDraw.Draw(im, "RGBA")
    y = 186
    ink(d, [(66, y), (300, y - 2), (520, y + 1), (694, y)], w=7.0, jitter=0.6)
    for i, x in enumerate((180, 300, 420)):
        ink(d, [(x, y + 46 + i * 9), (x + 26, y + 47 + i * 9)], w=2.0, col=RED, alpha=120)
    caption(im, ["惟初太始", "道立於一"])


def s002(im):
    d = ImageDraw.Draw(im, "RGBA")
    gy = 268
    ink(d, [(70, gy), (300, gy + 1), (560, gy - 1), (700, gy)], w=4.2, jitter=0.5)
    ink(d, [(300, 176), (420, 175)], w=5.0, jitter=0.4)          # 短画
    # 矮丘
    arc = [((470 + i * 5) * SS, (gy - 34 * math.sin(math.pi * i / 24.0)) * SS) for i in range(25)]
    d.line(arc, fill=RED + (105,), width=int(1.8 * SS), joint="curve")
    for gx in (96, 640):
        grass(im, gx, gy - 6, 4, 70)
    caption(im, ["高也", "指事也"])


def s003(im):
    d = ImageDraw.Draw(im, "RGBA")
    ty = 96
    ink(d, [(120, ty), (380, ty - 1), (640, ty + 1)], w=5.0, jitter=0.5)
    for x, ln in ((250, 96), (380, 132), (505, 78)):
        ink(d, [(x, ty + 12), (x + 2, ty + ln)], w=3.6, jitter=0.4)
        d.ellipse([(x - 4) * SS, (ty + ln + 6) * SS, (x + 5) * SS, (ty + ln + 15) * SS],
                                         fill=RED + (150,))
    # 三足案
    ay = 300
    ink(d, [(250, ay), (520, ay)], w=5.0)
    for x in (270, 508):
        ink(d, [(x, ay), (x, ay + 62)], w=3.4)
    ink(d, [(390, ay), (390, ay + 66)], w=3.4)
    caption(im, ["天垂象", "示人也"])


def s004(im):
    d = ImageDraw.Draw(im, "RGBA")
    ys = (140, 200, 260)
    for y in ys:
        ink(d, [(150, y), (380, y - 1), (600, y + 1)], w=5.4, jitter=0.4)
    for y in ys:
        d.ellipse([612 * SS, (y - 4) * SS, 621 * SS, (y + 5) * SS], fill=RED + (160,))
    ink(d, [(80, 320), (80, 120)], w=1.8, col=FAINT, alpha=140)
    caption(im, ["天地人之道也"])


def s005(im):
    d = ImageDraw.Draw(im, "RGBA")
    ys = (128, 190, 252)
    for y in ys:
        ink(d, [(130, y), (400, y - 1), (620, y + 1)], w=5.2, jitter=0.4)
    ink(d, [(375, 100), (375, 292)], w=5.0, jitter=0.3)
    for y in ys:
        d.ellipse([370 * SS, (y - 4) * SS, 380 * SS, (y + 5) * SS], fill=RED + (170,))
    # 远山
    d.line([(60 * SS, 352 * SS), (170 * SS, 310 * SS), (260 * SS, 352 * SS)], fill=FAINT + (90,), width=int(1.6 * SS))
    d.line([(200 * SS, 352 * SS), (320 * SS, 300 * SS), (440 * SS, 352 * SS)], fill=FAINT + (90,), width=int(1.6 * SS))
    caption(im, ["三畫而連其中"])


def s006(im):
    d = ImageDraw.Draw(im, "RGBA")
    cx = (220, 400, 580)
    for x in cx:
        d.rounded_rectangle([(x - 56) * SS, 150 * SS, (x + 56) * SS, 300 * SS], 26 * SS,
                             outline=INK + (230,), width=int(2.4 * SS))
        d.rounded_rectangle([(x - 54) * SS, 152 * SS, (x + 54) * SS, 298 * SS], 24 * SS, fill=(196, 206, 198, 56))
    ink(d, [(120, 226), (300, 225), (500, 227), (660, 224)], w=3.2, jitter=0.3)
    caption(im, ["石之美", "有五德"])


SCENES = {1: s001, 2: s002, 3: s003, 4: s004, 5: s005, 6: s006}

# ---------- 图二：义理 SVG ----------

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 760 400" width="760" height="400">
<rect x="0" y="0" width="760" height="400" fill="#F7F4EE"/>
<rect x="26" y="22" width="708" height="356" fill="none" stroke="#DCD5C8" stroke-width="1.2"/>
<rect x="32" y="28" width="696" height="344" fill="none" stroke="#DCD5C8" stroke-width="0.6"/>
<text x="380" y="66" text-anchor="middle" font-family="Noto Serif SC,serif" font-size="22" fill="#25211D" letter-spacing="3">{key}　{py}</text>
<line x1="120" y1="82" x2="640" y2="82" stroke="#994433" stroke-width="0.8" opacity="0.5"/>
<text x="120" y="118" font-family="Noto Serif SC,serif" font-size="13" fill="#7C6D5C">所象</text>
<text x="380" y="118" text-anchor="middle" font-family="Noto Serif SC,serif" font-size="13" fill="#7C6D5C">所立之界</text>
<text x="640" y="118" text-anchor="end" font-family="Noto Serif SC,serif" font-size="13" fill="#7C6D5C">所统</text>
<text x="120" y="160" font-family="Noto Serif SC,serif" font-size="17" fill="#25211D">{xiang}</text>
<text x="380" y="152" text-anchor="middle" font-family="Noto Serif SC,serif" font-size="30" fill="#25211D" letter-spacing="4">{jie}</text>
<text x="640" y="160" text-anchor="end" font-family="Noto Serif SC,serif" font-size="17" fill="#25211D">{tong}</text>
<line x1="300" y1="188" x2="460" y2="188" stroke="#DCD5C8" stroke-width="1"/>
<circle cx="380" cy="188" r="4" fill="#994433"/>
<text x="380" y="232" text-anchor="middle" font-family="Noto Serif SC,serif" font-size="14" fill="#3B352F">{note}</text>
<line x1="90" y1="266" x2="670" y2="266" stroke="#DCD5C8" stroke-width="0.8"/>
<text x="380" y="300" text-anchor="middle" font-family="Noto Serif SC,serif" font-size="17" fill="#994433" letter-spacing="2">{concl}</text>
<text x="380" y="330" text-anchor="middle" font-family="Noto Serif SC,serif" font-size="12" fill="#7C6D5C">润泽说　道可道之说文解字　·　第〇〇{no}课</text>
<g transform="translate(628,276)"><rect x="0" y="0" width="44" height="44" fill="none" stroke="#994433" stroke-width="1.4"/><text x="22" y="30" text-anchor="middle" font-family="KaiTi,serif" font-size="20" fill="#994433">润</text></g>
</svg>
"""

FIG2 = {
    1: dict(key="一", py="yī", xiang="一道平画", jie="起",
            tong="元 · 天 · 丕 · 吏", note="不分类之底，故可为一切类之首",
            concl="道立于一，非一即道"),
    2: dict(key="丄", py="shàng", xiang="横上一点", jie="位",
            tong="帝 · 旁 · 下", note="位置不能独立，必有一处可依之底",
            concl="指事者，画物间之空"),
    3: dict(key="示", py="shì", xiang="上横三垂", jie="告",
            tong="神 · 祇 · 社 · 禮", note="意义自上垂下，人在下受之，不自作",
            concl="示者，非人所与，乃人所受"),
    4: dict(key="三", py="sān", xiang="三画等叠", jie="分",
            tong="（部小）天地人三层", note="三层不可判高下，故三画等长",
            concl="一分为三，三仍是那个一"),
    5: dict(key="王", py="wáng", xiang="三画连中", jie="通",
            tong="皇 · 𤣩", note="贯三画而过，非统辖而是贯通",
            concl="王之为王，不在居上，在能下通"),
    6: dict(key="玉", py="yù", xiang="三玉一线", jie="美而有度",
            tong="璧 · 琮 · 圭 · 璋", note="硬而不伤，润而守形，是玉与刀之别",
            concl="玉不以其贵，以其不忮"),
}


def build(n):
    img = paper(n)
    skyline(img, n)
    SCENES[n](img)
    seal(img, n)
    img = refine(img)
    img = img.resize((1328, 699), Image.LANCZOS)
    os.makedirs(F1, exist_ok=True)
    img.save(os.path.join(F1, "%03da-tu1.jpg" % n), quality=92, optimize=True)
    os.makedirs(F2, exist_ok=True)
    open(os.path.join(F2, "%03d.svg" % n), "w", encoding="utf-8").write(
        SVG.format(no="一二三四五六"[n - 1] if n <= 6 else str(n), **FIG2[n]))


if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1:]] or sorted(SCENES)
    for n in ns:
        build(n); print("built", n)
