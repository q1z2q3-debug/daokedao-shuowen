# -*- coding: utf-8 -*-
"""《说文》图一（纸本）与图二（义理 SVG）生成器。

用法：python3 scripts/fig/make_figs.py [课号 ...]     # 缺省画已定义的场景
产物：docs/assets/fig1/NNNa-tu1.jpg (1328×699)
      docs/assets/fig2/NNN.svg
"""
import math
import os, sys, math, io, random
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


def blade(d, x, ybase, h, lean, w=2.4, col=(52, 48, 44), alpha=215):
    """一片草叶：自根向上外弯，起笔粗、叶尖细。"""
    pts = []
    for i in range(9):
        t = i / 8.0
        pts.append((x + lean * (t ** 1.6), ybase - h * t))
    ink(d, pts, w=w, col=col, alpha=alpha, head=False)


def clump(d, x, ybase, n=None, h=None, lean_amp=1.0):
    rnd = random.Random(int(x * 13 + ybase))
    n = n or rnd.randint(4, 7)
    h = h or rnd.randint(42, 74)
    for i in range(n):
        blade(d, x + rnd.randint(-18, 18), ybase - rnd.randint(0, 4), h * rnd.uniform(0.5, 0.95),
              rnd.randint(-14, 14) * lean_amp, w=rnd.uniform(1.9, 2.6))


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


def s007(im):
    d = ImageDraw.Draw(im, "RGBA")
    for cx in (300, 460):
        d.rounded_rectangle([(cx-54)*SS, 140*SS, (cx+54)*SS, 300*SS], 22*SS, outline=INK+(232,), width=int(2.2*SS))
        d.rounded_rectangle([(cx-52)*SS, 142*SS, (cx+52)*SS, 298*SS], 20*SS, fill=(198,208,200,52))
        ink(d, [(cx, 132), (cx, 308)], w=3.0, jitter=0.3)
    ink(d, [(380, 150), (380, 292)], w=1.4, col=FAINT, alpha=150, head=False)
    caption(im, ["二玉相合", "為一玨"])


def s008(im):
    d = ImageDraw.Draw(im, "RGBA")
    ys = ((150, 640), (168, 540), (186, 440))
    for y, ln in ys:
        ink(d, [(120, y), (120 + ln, y - 4)], w=4.0, jitter=0.5)
        ink(d, [(120 + ln, y - 4), (120 + ln + 22, y - 16)], w=2.4, head=False)
    for i, x in enumerate((240, 520)):
        arc = [((x + 10 * math.sin(t / 12.0)) * SS, (352 - t * 3) * SS) for t in range(0, 46, 2)]
        d.line(arc, fill=RED + (70,), width=int(1.4 * SS), joint="curve")
    caption(im, ["雲气也", "象形"])


def s009(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(150, 150), (620, 148)], w=5.0, jitter=0.4)
    ink(d, [(390, 152), (390, 320)], w=4.6, jitter=0.3)
    ink(d, [(300, 262), (480, 261)], w=1.2, col=RED, alpha=110, head=False)
    caption(im, ["推十合一", "為士"])


def s010(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, -10), (380, H + 10)], w=4.4, jitter=0.2)
    for x in (352, 408):
        ink(d, [(x, 60), (x, 350)], w=1.2, col=RED, alpha=95, head=False)
    caption(im, ["上下通也"])


def s011(im):
    d = ImageDraw.Draw(im, "RGBA")
    gy = 286
    ink(d, [(380, gy), (380, 132)], w=3.6, jitter=0.3)
    blade(d, 378, 236, 54, -26, w=3.4)
    blade(d, 382, 214, 72, 30, w=3.2)
    clump(d, 300, gy, 3, 26)
    clump(d, 470, gy, 3, 30)
    for k in range(6):
        d.point(((380 + (k - 3) * 9) * SS, (gy + 4 + abs(k - 3) * 2) * SS), fill=RED + (150,))
    caption(im, ["艸木初生也"])


def s012(im):
    d = ImageDraw.Draw(im, "RGBA")
    gy = 284
    ink(d, [(60, gy), (620, gy)], w=2.2, col=FAINT, alpha=150, jitter=0.4)
    rnd = random.Random(12)
    for i in range(10):
        clump(d, 82 + i * 56 + rnd.randint(-10, 10), gy, h=rnd.randint(38, 78))
    caption(im, ["百芔也"])


def s013(im):
    d = ImageDraw.Draw(im, "RGBA")
    gy = 282
    for i in range(7):
        x0 = 120 + i * 60
        d.line([(x0 * SS, (gy - 6 - i % 3 * 6) * SS), ((x0 + 54) * SS, (gy - 12 - i % 3 * 5) * SS)],
               fill=(78, 74, 68) + (170,), width=int(2.6 * SS))
    for x in (170, 240, 320, 400, 470, 540):
        ink(d, [(x, gy - 2), (x + 3, gy - 34)], w=1.6, col=(96, 92, 84), alpha=200)
    for i in range(9):
        d.line([((430 + i * 13) * SS, 210 * SS), ((430 + i * 13) * SS, 300 * SS)], fill=RED + (60,), width=1)
    caption(im, ["陳艸復生也"])


def s014(im):
    d = ImageDraw.Draw(im, "RGBA")
    gy = 288
    for cx in (150, 280, 470, 610):
        clump(d, cx, gy, n=8, h=86, lean_amp=1.2)
    caption(im, ["眾艸也"])


def s015(im):
    d = ImageDraw.Draw(im, "RGBA")
    cx, cy = 380, 208
    ink(d, [(cx, cy - 64), (cx, cy + 64)], w=6.6, head=False)
    for k in (-1, 1):
        ink(d, [(cx + k * 26, cy - 26), (cx + k * 30, cy - 6)], w=3.4, head=True)
        ink(d, [(cx + k * 26, cy - 26), (cx + k * 30, cy - 6)], w=3.4, head=True)
    caption(im, ["物之微也"])


def bez(p0, p1, p2, n=14):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def s016(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((368, 172), (322, 232), (224, 296)), w=5.6, head=False)
    ink(d, bez((392, 172), (438, 232), (536, 296)), w=5.6, head=False)
    caption(im, ["別也"])



def s017(im):
    d = ImageDraw.Draw(im, "RGBA")
    cx, cy, rx, ry = 392, 246, 34, 26
    pts = [(cx + rx * math.cos(2 * math.pi * i / 26), cy + ry * math.sin(2 * math.pi * i / 26)) for i in range(27)]
    ink(d, pts, w=3.8, head=False)
    for ang, ln in ((-152, 54), (-118, 60), (-62, 60), (-28, 54)):
        a = math.radians(ang)
        bx, by = cx + rx * 0.9 * math.cos(a), cy + ry * 0.9 * math.sin(a)
        ex, ey = bx + ln * math.cos(a), by + ln * math.sin(a)
        ink(d, bez((bx, by), ((bx + ex) / 2 + 6 * math.cos(a + 1.6), (by + ey) / 2 + 6 * math.sin(a + 1.6)), (ex, ey)),
            w=2.6, head=False)
        ink(d, [(ex, ey), (ex + 10 * math.cos(a - 0.8), ey + 10 * math.sin(a - 0.8))], w=1.6, head=False)
    caption(im, ["象獸指爪", "分別也"])


def s018(im):
    d = ImageDraw.Draw(im, "RGBA")
    y = 214
    ink(d, [(120, y), (376, y)], w=7.2, head=False)
    ink(d, [(384, y), (640, y)], w=7.2, head=False)
    ink(d, [(380, y - 46), (380, y + 46)], w=1.6, alpha=120, jitter=0.4, head=False)
    for k in (-1, 1):
        ink(d, [(380 + k * 8, y - 30), (380 + k * 34, y - 22)], w=1.4, alpha=95, head=False)
        ink(d, [(380 + k * 8, y + 30), (380 + k * 34, y + 22)], w=1.4, alpha=95, head=False)
    caption(im, ["物中分也"])


def s019(im):
    d = ImageDraw.Draw(im, "RGBA")
    cx, top = 380, 138
    ink(d, bez((cx - 12, top + 26), (cx - 62, top + 4), (cx - 96, top + 34)), w=4.6, head=False)
    ink(d, bez((cx + 12, top + 26), (cx + 62, top + 4), (cx + 96, top + 34)), w=4.6, head=False)
    ink(d, [(cx - 26, top + 34), (cx - 22, top + 62)], w=3.0, head=False)
    ink(d, [(cx + 26, top + 34), (cx + 22, top + 62)], w=3.0, head=False)
    ink(d, [(cx - 22, top + 62), (cx + 22, top + 62)], w=3.4, head=False)
    ink(d, [(cx, top + 62), (cx, top + 178)], w=5.0, head=False)
    ink(d, [(cx, top + 128), (cx - 58, top + 180)], w=3.2, head=False)
    ink(d, [(cx, top + 128), (cx + 58, top + 180)], w=3.2, head=False)
    ink(d, bez((cx + 6, top + 126), (cx + 40, top + 146), (cx + 38, top + 184)), w=2.2, alpha=150, head=False)
    caption(im, ["大牲也"])


def s020(im):
    d = ImageDraw.Draw(im, "RGBA")
    cx = 380
    ink(d, bez((cx - 10, 132), (cx - 44, 116), (cx - 66, 138)), w=4.0, head=False)
    ink(d, bez((cx + 10, 132), (cx + 44, 116), (cx + 66, 138)), w=4.0, head=False)
    ink(d, [(cx - 26, 140), (cx + 26, 140)], w=3.0, head=False)
    ink(d, [(cx, 140), (cx, 168)], w=4.0, head=False)
    import random as _r
    rg = _r.Random(20)
    for i in range(26):
        x = cx - 88 + i * 7 + rg.randint(-2, 2)
        y0 = 164 + abs(x - cx) * 0.28
        h = 118 - abs(x - cx) * 0.55 + rg.randint(-16, 10)
        ink(d, bez((x, y0), (x + rg.randint(-6, 6), y0 + h * 0.55), (x + rg.randint(-10, 10), y0 + h)),
            w=1.5, alpha=rg.randint(140, 190), head=False)
    caption(im, ["牛名"])



def s021(im):
    d = ImageDraw.Draw(im, "RGBA")
    cx = 380
    ink(d, [(59, 200)] if False else [(cx - 116, 200), (cx + 116, 200)], w=5.4, head=False)
    ink(d, bez((cx - 36, 244), (cx - 66, 214), (cx - 84, 198)), w=4.2, head=False)
    ink(d, bez((cx + 36, 244), (cx + 66, 214), (cx + 84, 198)), w=4.2, head=False)
    ink(d, [(cx - 38, 244), (cx + 38, 244)], w=3.6, head=False)
    ink(d, [(cx - 34, 246), (cx - 30, 274)], w=2.8, head=False)
    ink(d, [(cx + 34, 246), (cx + 30, 274)], w=2.8, head=False)
    ink(d, [(cx - 30, 274), (cx + 30, 274)], w=2.8, head=False)
    ink(d, [(cx, 274), (cx, 296)], w=1.4, alpha=110, head=False)
    ink(d, [(cx - 30, 302), (cx + 30, 302), (cx + 30, 344), (cx - 30, 344), (cx - 30, 302)], w=3.0, head=False)
    caption(im, ["角箸橫木"])


def s022(im):
    d = ImageDraw.Draw(im, "RGBA")
    hw, hh, cy = 60, 46, 216
    L_, R_, T_, B_ = 380 - hw, 380 + hw, cy - hh, cy + hh
    g = 9
    ink(d, [(L_ + g, T_), (R_ - g, T_)], w=5.2, head=False)
    ink(d, [(R_, T_ + g), (R_, B_ - g)], w=5.2, head=False)
    ink(d, [(R_ - g, B_), (L_ + g, B_)], w=5.2, head=False)
    ink(d, [(L_, B_ - g), (L_, T_ + g)], w=5.2, head=False)
    caption(im, ["人所以", "言食也"])


def s023(im):
    d = ImageDraw.Draw(im, "RGBA")
    w, h, top = 66, 96, 178
    ink(d, [(380 - w, top), (380 - w, top + h), (380 + w, top + h), (380 + w, top)], w=5.2, head=False)
    ink(d, [(380 - w - 46, top - 2), (380 + w + 46, top - 2)], w=1.4, alpha=80, head=False)
    ink(d, [(380 - w + 20, top + h - 16), (380 + w - 20, top + h - 16)], w=1.2, alpha=70, head=False)
    caption(im, ["張口也"])


def s024(im):
    d = ImageDraw.Draw(im, "RGBA")
    for k in (-1, 1):
        cx = 380 + k * 38
        ink(d, [(cx - 30, 186), (cx + 30, 186), (cx + 30, 250), (cx - 30, 250), (cx - 30, 186)], w=4.2, head=False)
        for i in range(3):
            ink(d, bez((cx - 12 + i * 12, 178), (cx - 14 + i * 12, 162), (cx - 22 + i * 12, 148)), w=1.4, alpha=95, head=False)
    caption(im, ["驚呼也"])



def s025(im):
    d = ImageDraw.Draw(im, "RGBA")
    for k in (-1, 1):
        cx = 380 + k * 40
        ink(d, [(cx - 28, 200), (cx + 28, 200), (cx + 28, 258), (cx - 28, 258), (cx - 28, 200)], w=4.0, head=False)
        for i in range(3):
            ink(d, bez((cx - 10 + i * 10, 196), (cx - 12 + i * 10, 172), (cx - 18 + i * 10, 146)),
                w=1.4, alpha=110 - i * 12, head=False)
    caption(im, ["哀聲也"])


def s026(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((456, 168), (410, 214), (378, 258)), w=5.2, head=False)
    ink(d, [(378, 258), (318, 250)], w=3.2, head=False)
    ink(d, [(378, 258), (420, 296)], w=3.2, head=False)
    ink(d, [(430, 186), (470, 214)], w=2.4, alpha=160, head=False)
    ink(d, [(318, 292), (446, 292)], w=4.0, head=False)
    for i, x in enumerate((330, 380, 432)):
        ln = 32 if i == 1 else 26
        dx = 8 if i == 0 else (-8 if i == 2 else 0)
        ink(d, [(x, 290), (x + dx, 290 - ln)], w=2.6, head=False)
    caption(im, ["趨也"])


def s027(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(306, 300), (454, 300)], w=5.0, head=False)
    for i, x in enumerate((320, 372, 424)):
        ln = 52 if i == 1 else 44
        ink(d, [(x, 296), (x + (12 if i == 0 else (-12 if i == 2 else 0)), 300 - ln)], w=3.4, head=False)
        ink(d, [(x + (12 if i == 0 else (-12 if i == 2 else 0)), 300 - ln),
                (x + (22 if i == 0 else (-22 if i == 2 else 0)), 300 - ln - 10)], w=1.8, head=False)
    ink(d, [(280, 312), (480, 312)], w=1.3, alpha=80, head=False)
    caption(im, ["下基也"])


def s028(im):
    d = ImageDraw.Draw(im, "RGBA")
    for k in (-1, 1):
        cx = 380 + k * 52
        ink(d, [(cx - 30, 292), (cx + 30, 292)], w=4.2, head=False)
        for i, dx in enumerate((-18, 0, 18)):
            tx = cx + dx + (k * 10 if dx != 0 else 0)
            ink(d, [(cx + dx, 290), (tx, 244 - (10 if i == 1 else 0))], w=3.2, head=False)
            ink(d, [(tx, 244 - (10 if i == 1 else 0)), (tx + k * 8, 234 - (10 if i == 1 else 0))], w=1.6, head=False)
        ink(d, [(cx - 40, 306), (cx + 40, 306)], w=1.3, alpha=80, head=False)
    caption(im, ["足剌癶"])



def foot(d, cx, base, up=True, h=44, w=3.4):
    """一足形：掌一横，上（或下）三趾。"""
    sgn = -1 if up else 1
    ink(d, [(cx - 21, base), (cx + 21, base)], w=3.6, head=False)
    for i, dx in enumerate((-13, 0, 13)):
        ln = h + (4 if i == 1 else 0)
        tip = cx + dx + (7 * (1 if dx < 0 else (-1 if dx > 0 else 0)))
        ink(d, [(cx + dx, base + sgn * 2), (tip, base + sgn * ln)], w=w, head=False)


def s029(im):
    d = ImageDraw.Draw(im, "RGBA")
    foot(d, 306, 246, up=False, h=38)
    foot(d, 378, 230, up=True, h=42)
    foot(d, 452, 214, up=False, h=38)
    for cx in (306, 452):
        ink(d, [(cx - 34, 258), (cx + 34, 258)], w=1.2, alpha=80, head=False)
    caption(im, ["行也"])


def s030(im):
    d = ImageDraw.Draw(im, "RGBA")
    foot(d, 350, 296, up=True, h=44)
    ink(d, [(282, 300), (420, 300)], w=1.3, alpha=85, head=False)
    ink(d, [(470, 208), (470, 296)], w=3.4, head=False)
    ink(d, [(470, 208), (452, 232)], w=2.6, head=False)
    ink(d, [(470, 208), (488, 236)], w=1.8, alpha=150, head=False)
    caption(im, ["止也"])


def s031(im):
    d = ImageDraw.Draw(im, "RGBA")
    foot(d, 380, 306, up=True, h=68)
    ink(d, [(320, 202), (440, 202)], w=4.4, head=False)
    ink(d, [(300, 314), (460, 314)], w=1.3, alpha=80, head=False)
    caption(im, ["一以止"])


def s032(im):
    d = ImageDraw.Draw(im, "RGBA")
    cx, cy, r = 380, 210, 54
    pts = [(cx + r * math.cos(2 * math.pi * i / 40), cy + r * 0.86 * math.sin(2 * math.pi * i / 40)) for i in range(41)]
    ink(d, pts, w=4.6, head=False)
    ink(d, [(cx, cy - 48), (cx, cy + 48)], w=4.2, head=False)
    ink(d, [(cx, cy + 48), (cx, cy + 112)], w=4.2, head=False)
    ink(d, [(cx - 22, cy + 112), (cx + 22, cy + 112)], w=3.4, head=False)
    for dx in (-12, 0, 12):
        ink(d, [(cx + dx, 320), (cx + dx + (6 if dx < 0 else (-6 if dx > 0 else 0)), 306)], w=2.2, alpha=140, head=False)
    caption(im, ["直也"])



def s033(im):
    d = ImageDraw.Draw(im, "RGBA")
    for bx in (238, 452):
        foot(d, bx, 252, up=True, h=30, w=2.4)
        foot(d, bx + 46, 284, up=False, h=30, w=2.4)
    for bx in (330, 546):
        ink(d, [(bx, 262), (bx + 10, 262)], w=1.2, alpha=70, head=False)
    caption(im, ["乍行乍止"])


def s034(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((352, 174), (371, 200), (354, 232)), w=4.2, head=False)
    ink(d, bez((354, 232), (337, 264), (358, 296)), w=4.2, head=False)
    foot(d, 430, 300, up=True, h=26, w=2.2)
    caption(im, ["小步也"])


def s035(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((196, 172), (380, 208), (566, 300)), w=4.6, head=False)
    ink(d, [(150, 292), (612, 316)], w=1.2, alpha=65, head=False)
    ink(d, [(196, 172), (216, 186)], w=2.4, alpha=170, head=False)
    caption(im, ["長行也"])


def s036(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((200, 182), (372, 216), (548, 292)), w=4.2, head=False)
    foot(d, 380, 290, up=True, h=34, w=3.0)
    ink(d, [(186, 296), (596, 306)], w=1.2, alpha=60, head=False)
    caption(im, ["安步而緩"])



def s037(im):
    d = ImageDraw.Draw(im, "RGBA")
    for a, sgn in (((214, 380), 1), ((214, 380), -1)):
        pass
    ink(d, [(380, 130), (380, 292)], w=5.6, head=False)
    ink(d, [(246, 214), (514, 214)], w=5.6, head=False)
    for x0, y0, x1, y1 in ((380, 130, 380, 96), (380, 292, 380, 326), (246, 214, 212, 214), (514, 214, 548, 214)):
        ink(d, [(x0, y0), (x1, y1)], w=1.6, alpha=100, head=False)
    caption(im, ["人之步趨"])


def s038(im):
    d = ImageDraw.Draw(im, "RGBA")
    hw, hh, cy = 70, 52, 216
    ink(d, [(380 - hw, cy - hh), (380 + hw, cy - hh)], w=4.0, head=False)
    ink(d, [(380 + hw, cy - hh), (380 + hw, cy + hh)], w=4.0, head=False)
    ink(d, [(380 + hw, cy + hh), (380 - hw, cy + hh)], w=4.0, head=False)
    ink(d, [(380 - hw, cy + hh), (380 - hw, cy - hh)], w=4.0, head=False)
    for row, y in ((0, cy - 24), (1, cy + 24)):
        for i in range(-4, 5):
            x = 380 + i * 14
            ink(d, [(x, y), (x, y + (18 if row == 0 else -18))], w=2.2, head=False)
    ink(d, [(380 - hw + 8, cy), (380 + hw - 8, cy)], w=1.2, alpha=90, head=False)
    caption(im, ["口齗骨也"])


def s039(im):
    d = ImageDraw.Draw(im, "RGBA")
    for row, y in ((0, 178), (1, 276)):
        for i in range(-2, 3):
            x = 380 + i * 30 + (15 if row else 0)
            ink(d, [(x, y), (x, y + (34 if row == 0 else -34))], w=4.0, head=False)
    ink(d, [(300, 226), (460, 226)], w=1.2, alpha=70, head=False)
    caption(im, ["上下相錯"])


def s040(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(352, 178), (408, 178), (408, 226), (352, 226), (352, 178)], w=3.6, head=False)
    ink(d, [(380, 226), (380, 250)], w=3.0, head=False)
    foot(d, 380, 300, up=True, h=46, w=3.4)
    ink(d, [(300, 316), (460, 322)], w=1.3, alpha=75, head=False)
    caption(im, ["人之足也", "在下"])



def s041(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((368, 156), (330, 196), (352, 232)), w=4.2, head=False)
    ink(d, bez((392, 156), (444, 198), (416, 234)), w=4.2, head=False)
    ink(d, [(352, 232), (368, 232)], w=3.0, head=False)
    ink(d, [(350, 246), (416, 246)], w=3.4, head=False)
    for dx in (-14, 0, 14):
        ink(d, [(380 + dx, 246), (380 + dx + (6 if dx < 0 else (-6 if dx > 0 else 0)), 292)], w=3.0, head=False)
    ink(d, [(320, 306), (444, 306)], w=1.3, alpha=80, head=False)
    caption(im, ["上象腓腸", "下从止"])


def s042(im):
    d = ImageDraw.Draw(im, "RGBA")
    for cx, cy in ((380, 176), (334, 236), (426, 236)):
        ink(d, [(cx - 26, cy - 22), (cx + 26, cy - 22), (cx + 26, cy + 22), (cx - 26, cy + 22), (cx - 26, cy - 22)],
            w=3.6, head=False)
    caption(im, ["眾庶也"])


def s043(im):
    d = ImageDraw.Draw(im, "RGBA")
    base, top = 290, 158
    for i in range(5):
        x = 300 + i * 40
        h = 84 + i * 14
        ink(d, [(x, base), (x, base - h)], w=3.0, head=False)
        ink(d, [(x + 10, base), (x + 10, base - h + 6)], w=3.0, head=False)
        ink(d, [(x - 1, base - h - 4), (x + 11, base - h - 4)], w=2.0, alpha=190, head=False)
        ink(d, [(x - 3, base - h + 16), (x + 2, base - h + 16)], w=1.4, alpha=110, head=False)
    ink(d, [(288, 300), (520, 300)], w=4.0, head=False)
    caption(im, ["以和眾聲"])


def s044(im):
    d = ImageDraw.Draw(im, "RGBA")
    xs = [318, 348, 378, 408, 438]
    for i, x in enumerate(xs):
        top = 160 if i % 2 == 0 else 174
        ink(d, [(x, top), (x, 300)], w=3.2, head=False)
    ink(d, [(300, 200), (456, 200)], w=3.4, head=False)
    ink(d, [(300, 272), (456, 272)], w=3.4, head=False)
    ink(d, [(292, 200), (302, 200)], w=1.8, alpha=130, head=False)
    ink(d, [(454, 272), (464, 272)], w=1.8, alpha=130, head=False)
    caption(im, ["中有二編"])



def s045(im):
    d = ImageDraw.Draw(im, "RGBA")
    for j, cy in enumerate((168, 232)):
        for i, cx in enumerate((346, 414)):
            ink(d, [(cx - 26, cy - 24), (cx + 26, cy - 24), (cx + 26, cy + 24), (cx - 26, cy + 24), (cx - 26, cy - 24)],
                w=3.4, head=False)
    ink(d, [(300, 286), (460, 286)], w=1.2, alpha=75, head=False)
    caption(im, ["眾口也"])


def s046(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(318, 236), (442, 236), (442, 296), (318, 296), (318, 236)], w=3.6, head=False)
    ink(d, [(380, 226), (380, 296)], w=4.4, head=False)
    ink(d, [(380, 244), (406, 260)], w=2.4, head=False)
    ink(d, [(380, 276), (352, 292)], w=2.4, head=False)
    ink(d, [(380, 226), (392, 212)], w=1.8, alpha=140, head=False)
    caption(im, ["所以言也", "別味也"])


def s047(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(300, 202), (460, 202)], w=4.6, head=False)
    ink(d, [(380, 300), (380, 150)], w=5.2, head=False)
    ink(d, [(380, 150), (364, 168)], w=2.6, head=False)
    ink(d, [(380, 150), (396, 168)], w=1.8, alpha=150, head=False)
    ink(d, [(316, 286), (444, 292)], w=1.2, alpha=70, head=False)
    caption(im, ["犯也"])


def s048(im):
    d = ImageDraw.Draw(im, "RGBA")
    hw, hh, cy = 66, 50, 246
    ink(d, [(380 - hw, cy + hh), (380 + hw, cy + hh)], w=4.0, head=False)
    ink(d, [(380 + hw, cy + hh), (380 + hw, cy - hh)], w=4.0, head=False)
    ink(d, [(380 + hw, cy - hh), (380 - hw, cy - hh)], w=4.0, head=False)
    ink(d, [(380 - hw, cy - hh), (380 - hw, cy + hh)], w=4.0, head=False)
    for i in range(4):
        y = cy - hh + 12 + i * 12
        ink(d, bez((380 - hw + 10, y), (380, y + 8), (380 + hw - 10, y)), w=1.8, alpha=160 - i * 22, head=False)
    caption(im, ["口上阿也"])



def s049(im):
    d = ImageDraw.Draw(im, "RGBA")
    hw, hh, cy = 54, 40, 152
    ink(d, [(380 - hw, cy - hh), (380 + hw, cy - hh)], w=4.0, head=False)
    ink(d, [(380 + hw, cy - hh), (380 + hw, cy + hh)], w=4.0, head=False)
    ink(d, [(380 + hw, cy + hh), (380 - hw, cy + hh)], w=4.0, head=False)
    ink(d, [(380 - hw, cy + hh), (380 - hw, cy - hh)], w=4.0, head=False)
    ink(d, [(380, cy + hh), (380, 236)], w=3.4, head=False)
    ink(d, bez((380, 236), (372, 274), (338, 292)), w=3.4, head=False)
    ink(d, bez((380, 236), (388, 274), (422, 292)), w=1.8, alpha=110, head=False)
    caption(im, ["語已詞也"])


def s050(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380 - 62, 168), (380 + 62, 168), (380 + 62, 292), (380 - 62, 292), (380 - 62, 168)], w=4.2, head=False)
    ink(d, [(380 - 30, 214), (380 + 30, 214), (380 + 30, 268), (380 - 30, 268), (380 - 30, 214)], w=2.6, head=False)
    caption(im, ["言之訥也"])


def s051(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380 - 52, 168), (380 + 52, 168), (380 + 52, 246), (380 - 52, 246), (380 - 52, 168)], w=4.0, head=False)
    ink(d, bez((436, 196), (512, 244), (452, 322)), w=4.2, head=False)
    ink(d, bez((524, 200), (444, 248), (500, 320)), w=3.4, alpha=190, head=False)
    caption(im, ["曲也"])


def s052(im):
    d = ImageDraw.Draw(im, "RGBA")
    A, lam, cy = 22.0, 104.0, 240.0
    for phase in (0.0, math.pi):
        pts = []
        for i in range(241):
            x = 300 + i * 0.62
            t = (x - 300) * 2 * math.pi / lam + phase
            pts.append((x, cy + A * math.sin(t)))
        ink(d, pts, w=4.0, head=False)
    caption(im, ["相糾繚也"])



def s053(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(304, 142), (456, 142)], w=4.2, head=False)
    ink(d, [(380, 104), (380, 226)], w=4.2, head=False)
    ink(d, [(324, 228), (436, 228), (436, 292), (324, 292), (324, 228)], w=4.0, head=False)
    caption(im, ["十口相識"])


def s054(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(300, 194), (460, 194)], w=4.4, head=False)
    ink(d, [(380, 124), (380, 266)], w=4.4, head=False)
    for (x, y) in ((292, 194), (468, 194), (380, 116), (380, 274)):
        ink(d, [(x - 6, y - 6), (x + 6, y + 6)], w=1.6, alpha=110, head=False)
        ink(d, [(x - 6, y + 6), (x + 6, y - 6)], w=1.6, alpha=110, head=False)
    ink(d, [(372, 186), (388, 186), (388, 202), (372, 202), (372, 186)], w=1.4, alpha=120, head=False)
    caption(im, ["四方中央"])


def s055(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(300, 178), (462, 178)], w=4.4, head=False)
    for x in (324, 380, 436):
        ink(d, [(x, 104), (x, 284)], w=4.4, head=False)
    caption(im, ["三十并也"])


def s056(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 口
    ink(d, [(330, 236), (430, 236), (430, 292), (330, 292), (330, 236)], w=4.2, head=False)
    # 口上三横，上短下长，如楷书「言」之形；中竖贯之
    ink(d, [(352, 168), (408, 168)], w=3.4, head=False)
    ink(d, [(344, 192), (416, 192)], w=3.6, head=False)
    ink(d, [(336, 216), (424, 216)], w=3.8, head=False)
    ink(d, [(380, 168), (380, 236)], w=3.4, head=False)
    # 声之远：三道极淡弧
    for i in range(3):
        x = 452 + i * 20
        ink(d, bez((x, 196), (x + 14, 236), (x + 4, 274)), w=1.2, alpha=64, head=False)
    caption(im, ["直言曰言"])



def _yan(d, cx, cy, sc=1.0):
    """简「言」形：口加三横一竖，供誩、音等课共用。"""
    w_, h_ = 26 * sc, 22 * sc
    ink(d, [(cx - w_, cy + h_), (cx + w_, cy + h_), (cx + w_, cy + h_ * 2.1),
            (cx - w_, cy + h_ * 2.1), (cx - w_, cy + h_)], w=3.0 * sc, head=False)
    ink(d, [(cx, cy + h_), (cx, cy - h_)], w=2.8 * sc, head=False)
    for i, hw in enumerate((16, 22, 30)):
        ink(d, [(cx - hw * sc, (cy + h_ - (i + 1) * 16 * sc)),
                (cx + hw * sc, (cy + h_ - (i + 1) * 16 * sc))], w=2.6 * sc, head=False)


def s057(im):
    d = ImageDraw.Draw(im, "RGBA")
    _yan(d, 342, 214, 0.92)
    _yan(d, 418, 214, 0.92)
    caption(im, ["競言也"])


def s058(im):
    d = ImageDraw.Draw(im, "RGBA")
    _yan(d, 380, 208, 1.25)
    ink(d, [(358, 251), (402, 251)], w=2.4, alpha=200, head=False)
    caption(im, ["聲也"])


def s059(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 上：古文「上」之二横（短），与下之干相属
    ink(d, [(356, 112), (404, 112)], w=3.0, head=False)
    ink(d, [(348, 140), (412, 140)], w=3.2, head=False)
    # 下：干——一横在上，一竖贯之，一横在下
    ink(d, [(312, 182), (448, 182)], w=4.2, head=False)
    ink(d, [(380, 182), (380, 284)], w=4.2, head=False)
    ink(d, [(328, 226), (432, 226)], w=3.6, head=False)
    caption(im, ["辠也"])


def s060(im):
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(6060)
    for cx in (300, 336, 372, 408, 444, 476):
        for j in range(4):
            hh = rnd.randint(56, 88)
            blade(d, cx + rnd.randint(-9, 9), 286 - rnd.randint(0, 3), hh,
                  rnd.randint(-11, 11), w=rnd.uniform(2.6, 3.2))
    ink(d, [(276, 288), (500, 288)], w=1.3, alpha=55, head=False)
    caption(im, ["叢生艸也"])



def _hand(d, x, y, s=1.0, flip=1, spread=9.0):
    """一手之形：腕在下，掌弧向上，三指自掌端张开。flip=1 右掌，-1 左掌。"""
    P = (x + flip * 8 * s, y - 54 * s)
    ink(d, bez((x, y), (x + flip * 14 * s, y - 30 * s), P), w=3.4 * s, head=False)
    for i in range(3):
        bx = P[0] + flip * (i - 1) * 7 * s
        tip = (P[0] + flip * (i - 1) * spread * s + flip * 4 * s, y - 96 * s)
        ink(d, bez((bx, P[1] + 2 * s), ((bx + tip[0]) / 2 + flip * 2 * s, (P[1] + tip[1]) / 2), tip),
            w=2.6 * s, head=True)


def _hand_down(d, x, y, s=1.0, flip=1, spread=9.0):
    """一手下按：腕短，掌向下，三指下垂。"""
    P = (x + flip * 5 * s, y + 42 * s)
    ink(d, bez((x, y), (x + flip * 2 * s, y + 22 * s), P), w=3.0 * s, head=False)
    for i in range(3):
        bx = P[0] + flip * (i - 1) * spread * s
        tip = (P[0] + flip * (i - 1) * spread * s + flip * 3 * s, y + 78 * s)
        ink(d, bez((bx, P[1] + 2 * s), ((bx + tip[0]) / 2 + flip * 2 * s, (P[1] + tip[1]) / 2), tip),
            w=2.4 * s, head=True)


def s061(im):
    d = ImageDraw.Draw(im, "RGBA")
    rnd = random.Random(610)
    for i, x in enumerate((302, 334, 366, 398, 430, 458)):
        blade(d, x, 196, rnd.randint(54, 84), rnd.randint(-10, 10), w=2.8)
    _hand(d, 330, 344, 1.5, 1)
    _hand(d, 430, 344, 1.5, -1)
    caption(im, ["瀆菐也"])


def s062(im):
    d = ImageDraw.Draw(im, "RGBA")
    _hand(d, 330, 336, 1.72, 1)
    _hand(d, 430, 336, 1.72, -1)
    caption(im, ["竦手也"])


def s063(im):
    d = ImageDraw.Draw(im, "RGBA")
    _hand(d, 348, 336, 1.72, -1)
    _hand(d, 412, 336, 1.72, 1)
    caption(im, ["引也"])


def s064(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(320, 172), (440, 172)], w=4.0, head=False)
    ink(d, [(350, 128), (350, 172)], w=3.6, head=False)
    ink(d, [(410, 128), (410, 172)], w=3.6, head=False)
    _hand(d, 336, 344, 1.5, 1)
    _hand(d, 424, 344, 1.5, -1)
    caption(im, ["同也"])



def s065(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 上：畀之所予（一方物），下：两手分而授之
    ink(d, [(344, 150), (416, 150), (416, 216), (344, 216), (344, 150)], w=3.6, head=False)
    ink(d, [(380, 122), (380, 150)], w=2.6, alpha=140, head=False)
    _hand(d, 318, 362, 1.42, 1, spread=5)
    _hand(d, 442, 362, 1.42, -1, spread=5)
    caption(im, ["分也"])


def s066(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 一物在上，四手共举
    ink(d, [(326, 196), (434, 196)], w=4.2, head=False)
    ink(d, [(326, 196), (326, 222)], w=2.8, alpha=150, head=False)
    ink(d, [(434, 196), (434, 222)], w=2.8, alpha=150, head=False)
    _hand(d, 348, 342, 1.30, 1, spread=6)
    _hand(d, 412, 342, 1.30, -1, spread=6)
    _hand(d, 306, 366, 1.10, 1, spread=5)
    _hand(d, 454, 366, 1.10, -1, spread=5)
    caption(im, ["共舉也"])


def s067(im):
    d = ImageDraw.Draw(im, "RGBA")
    _hand(d, 330, 340, 1.6, 1, spread=16)
    _hand(d, 430, 340, 1.6, -1, spread=16)
    caption(im, ["叉手也"])


def s068(im):
    d = ImageDraw.Draw(im, "RGBA")
    _hand(d, 344, 262, 1.0, 1, spread=12)
    _hand(d, 416, 262, 1.0, -1, spread=12)
    # 下：辰——一横覆之，一撇斜下，中竖与一短横
    ink(d, [(318, 278), (442, 278)], w=3.8, head=False)
    ink(d, [(328, 278), (302, 314)], w=3.0, alpha=170, head=False)
    ink(d, [(380, 284), (380, 340)], w=3.2, head=False)
    ink(d, [(348, 312), (412, 312)], w=2.4, alpha=170, head=False)
    caption(im, ["早昧爽也"])



def s069(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 灶：口沿一横，两壁下收，下开灶门
    ink(d, [(336, 226), (424, 226)], w=4.2, head=False)
    ink(d, [(338, 226), (330, 278), (356, 292)], w=3.2, head=False)
    ink(d, [(422, 226), (430, 278), (404, 292)], w=3.2, head=False)
    ink(d, [(356, 292), (404, 292)], w=3.0, alpha=180, head=False)
    # 火：自灶门出
    for i, x in enumerate((366, 380, 396)):
        ink(d, bez((x, 330), (x - 7, 300), (x + 5, 276)), w=2.0, alpha=150, head=True)
    # 手：自上按下，治食
    _hand(d, 348, 200, 0.86, 1, spread=5)
    _hand(d, 412, 200, 0.86, -1, spread=5)
    # 侧：薪木
    ink(d, bez((462, 316), (492, 268), (486, 222)), w=2.6, alpha=140, head=False)
    ink(d, [(476, 288), (500, 274)], w=1.8, alpha=110, head=False)
    ink(d, [(470, 258), (498, 240)], w=1.8, alpha=110, head=False)
    caption(im, ["炊爨也"])


def s070(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 革：兽皮张而毛去——外框如张皮，上出毛三束已断
    ink(d, [(322, 206), (342, 172), (418, 172), (438, 206)], w=3.0, head=False)
    ink(d, [(322, 206), (336, 292)], w=3.2, head=False)
    ink(d, [(438, 206), (424, 292)], w=3.2, head=False)
    ink(d, [(336, 292), (424, 292)], w=3.2, head=False)
    ink(d, [(350, 246), (410, 246)], w=3.0, head=False)
    for i, x in enumerate((352, 380, 408)):
        ink(d, bez((x, 172), (x - 2, 150), (x - 10, 138)), w=1.8, alpha=120, head=True)
    caption(im, ["治去其毛"])


def s071(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 鬲：口沿、鼓腹、三足
    ink(d, [(322, 168), (438, 168)], w=4.0, head=False)
    ink(d, bez((324, 168), (306, 226), (348, 268)), w=3.4, head=False)
    ink(d, bez((436, 168), (454, 226), (412, 268)), w=3.4, head=False)
    ink(d, [(348, 268), (412, 268)], w=2.8, alpha=170, head=False)
    ink(d, [(346, 268), (336, 306), (326, 306)], w=2.6, head=False)
    ink(d, [(380, 268), (380, 308)], w=2.6, head=False)
    ink(d, [(414, 268), (424, 306), (434, 306)], w=2.6, head=False)
    caption(im, ["鼎屬也"])


def s072(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 214), (424, 214)], w=3.8, head=False)
    ink(d, bez((338, 214), (322, 258), (356, 288)), w=3.2, head=False)
    ink(d, bez((422, 214), (438, 258), (404, 288)), w=3.2, head=False)
    ink(d, [(356, 288), (404, 288)], w=2.6, alpha=170, head=False)
    ink(d, [(358, 288), (350, 318)], w=2.4, head=False)
    ink(d, [(380, 288), (380, 320)], w=2.4, head=False)
    ink(d, [(402, 288), (410, 318)], w=2.4, head=False)
    _hand(d, 350, 210, 0.95, 1, spread=5)
    _hand(d, 410, 210, 0.95, -1, spread=5)
    caption(im, ["㽁也"])



def s073(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 覆手：腕在上，掌向下，三指下覆
    ink(d, bez((380, 150), (380, 164), (380, 178)), w=3.0, head=False)
    ink(d, bez((342, 182), (380, 196), (418, 182)), w=3.4, head=False)
    for bx, lean in ((356, -4), (380, 0), (404, 4)):
        ink(d, bez((bx, 192), (bx + lean, 216), (bx + lean * 2, 242)), w=3.0, head=True)
    caption(im, ["覆手曰爪"])


def s074(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 一手持物：横木在手，四指包之
    ink(d, [(322, 246), (438, 246)], w=4.2, head=False)
    ink(d, bez((352, 214), (330, 246), (356, 276)), w=3.2, head=False)
    for i, x in enumerate((366, 382, 398, 414)):
        ink(d, bez((x, 214), (x + 3, 246), (x - 2, 272)), w=2.4, head=True)
    caption(im, ["持也"])


def s075(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 两士相对，兵杖在后
    for sx, ox in ((1, 0), (-1, 0)):
        px = 380 + sx * 58
        ink(d, [(px, 176), (px, 300)], w=3.2, head=False)
        ink(d, [(px - 16, 214), (px + 16, 214)], w=2.4, alpha=150, head=False)
    ink(d, bez((322, 300), (356, 220), (430, 176)), w=3.0, alpha=180, head=False)
    ink(d, bez((438, 300), (404, 220), (330, 176)), w=3.0, alpha=180, head=False)
    caption(im, ["兩士相對"])


def s076(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 又：一手三指——三指上出，掌弧承之，腕下引
    for x, lean in ((352, -6), (380, 0), (408, 6)):
        ink(d, bez((x, 232), (x + lean, 196), (x + lean * 2, 168)), w=3.0, head=True)
    ink(d, bez((340, 236), (380, 252), (420, 236)), w=3.4, head=False)
    ink(d, bez((380, 252), (378, 272), (372, 292)), w=3.0, head=False)
    caption(im, ["手也"])



def _hand3(d, cx, cy, dx, s=1.0):
    """三指简手：指上出，掌弧承之，腕下引。dx=1 右，-1 左。"""
    for off, lean in ((-16, -5), (0, 0), (16, 5)):
        ink(d, bez((cx + off * s, cy - 0 * s), (cx + off * s + lean * s, cy - 22 * s),
                   (cx + off * s + lean * 2 * s, cy - 46 * s)), w=2.8 * s, head=True)
    ink(d, bez((cx - 22 * s, cy + 2 * s), (cx, cy + 12 * s), (cx + 22 * s, cy + 2 * s)), w=3.2 * s, head=False)
    ink(d, bez((cx, cy + 10 * s), (cx + dx * 3 * s, cy + 26 * s), (cx + dx * 5 * s, cy + 40 * s)), w=2.8 * s, head=False)


def s077(im):
    d = ImageDraw.Draw(im, "RGBA")
    _hand3(d, 380, 236, -1, 1.35)
    caption(im, ["左手也"])


def s078(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 一手持「中」：一竖贯方
    ink(d, [(380, 176), (380, 312)], w=3.4, head=False)
    ink(d, [(344, 176), (416, 176), (416, 214), (344, 214), (344, 176)], w=2.8, head=False)
    _hand3(d, 380, 300, 1, 1.02)
    caption(im, ["記事者也"])


def s079(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 手持半竹：斜出一枝，节在其间
    ink(d, bez((380, 300), (410, 232), (448, 182)), w=3.0, head=False)
    ink(d, [(408, 238), (422, 230)], w=1.8, alpha=140, head=False)
    ink(d, [(428, 210), (442, 202)], w=1.8, alpha=140, head=False)
    _hand3(d, 380, 300, 1, 1.02)
    caption(im, ["去竹之枝"])


def s080(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 手持巾：一方巾自手垂下
    ink(d, [(376, 196), (436, 196), (430, 262), (384, 268), (376, 196)], w=2.8, head=False)
    ink(d, bez((388, 210), (396, 238), (390, 266)), w=1.6, alpha=120, head=False)
    _hand3(d, 350, 292, 1, 1.02)
    caption(im, ["手之疌巧也"])


def s081(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 152), (380, 266)], w=3.2, head=False)
    ink(d, [(371, 176), (389, 176)], w=2.2, head=False)
    for dx in (-6, 0, 6):
        ink(d, [(380 + dx, 176), (380 + dx * 1.5, 158)], w=1.8, alpha=190, head=False)
    ink(d, [(296, 200), (350, 192)], w=2.2, alpha=150, head=False)
    _hand3(d, 380, 264, 1, 1.0)
    caption(im, ["所以書也"])


def s082(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(310, 176), (438, 176), (438, 272), (310, 272), (310, 176)], w=2.8, head=False)
    ink(d, [(374, 176), (374, 272)], w=2.2, alpha=200, head=False)
    ink(d, [(310, 224), (438, 224)], w=2.2, alpha=200, head=False)
    ink(d, [(470, 180), (470, 254)], w=3.0, head=False)
    ink(d, [(470, 180), (458, 172)], w=2.2, head=False)
    _hand3(d, 470, 268, 1, 1.0)
    caption(im, ["界也"])


def s083(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((470, 196), (418, 214), (356, 246)), w=3.2, head=False)
    ink(d, bez((470, 196), (452, 190), (438, 194)), w=2.0, alpha=160, head=False)
    _hand3(d, 346, 262, 1, 1.0)
    caption(im, ["及也"])


def s084(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(374, 238), (412, 238), (410, 280), (376, 282), (374, 238)], w=2.8, head=False)
    ink(d, [(376, 260), (410, 260)], w=2.0, alpha=200, head=False)
    ink(d, bez((392, 200), (396, 184), (400, 170)), w=3.0, head=False)
    ink(d, bez((350, 218), (392, 202), (434, 218)), w=3.4, head=False)
    for fx, tx in ((358, 354), (392, 392), (426, 430)):
        ink(d, bez((fx, 216), ((fx + tx) / 2, 232), (tx, 246)), w=2.4, head=True)
    caption(im, ["堅也"])


def s085(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(372, 180), (412, 178), (410, 250), (374, 252), (372, 180)], w=2.8, head=False)
    ink(d, [(374, 212), (410, 212)], w=2.0, alpha=200, head=False)
    ink(d, [(392, 252), (392, 278)], w=2.6, head=False)
    caption(im, ["牽也"])


def s086(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(376, 148), (376, 258)], w=3.4, head=False)
    for y in (176, 200, 224):
        ink(d, [(368, y), (384, y)], w=1.8, alpha=170, head=False)
    _hand3(d, 376, 272, 1, 0.92)
    caption(im, ["以杸殊人"])


def s087(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((452, 166), (416, 212), (388, 250)), w=3.4, head=False)
    ink(d, [(336, 266), (424, 266)], w=2.8, head=False)
    ink(d, [(388, 250), (392, 264)], w=2.2, alpha=150, head=False)
    caption(im, ["戮也"])


def s088(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((392, 214), (360, 250), (322, 292)), w=3.0, head=False)
    ink(d, bez((398, 214), (430, 250), (468, 292)), w=3.0, head=False)
    ink(d, bez((356, 250), (376, 262), (396, 250)), w=1.8, alpha=140, head=False)
    caption(im, ["短羽飛𠘧𠘧"])


def s089(im):
    d = ImageDraw.Draw(im, "RGBA")
    _hand3(d, 392, 232, 1, 1.05)
    ink(d, [(330, 286), (452, 286)], w=2.6, alpha=210, head=False)
    caption(im, ["十分也"])


def s090(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(392, 188), (462, 196), (454, 268), (386, 262), (392, 188)], w=2.8, head=False)
    ink(d, bez((404, 206), (418, 232), (410, 258)), w=1.8, alpha=150, head=False)
    _hand3(d, 360, 274, 1, 0.95)
    caption(im, ["剝取獸革"])


def s091(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(388, 190), (462, 200), (456, 268), (386, 260), (388, 190)], w=2.8, head=False)
    ink(d, bez((402, 206), (416, 232), (408, 258)), w=1.8, alpha=150, head=False)
    ink(d, bez((456, 214), (440, 240), (446, 262)), w=1.8, alpha=150, head=False)
    _hand3(d, 348, 264, 1, 0.95)
    _hand3(d, 476, 268, -1, 0.95)
    caption(im, ["柔韋也"])


def s092(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(372, 208), (372, 258)], w=3.4, head=False)
    ink(d, [(372, 208), (388, 196)], w=2.6, head=False)
    _hand3(d, 372, 272, 1, 0.92)
    caption(im, ["小擊也"])


def s093(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(368, 186), (432, 186)], w=2.8, head=False)
    ink(d, [(400, 186), (400, 150)], w=2.6, head=False)
    ink(d, [(356, 240), (444, 240)], w=2.8, head=False)
    ink(d, bez((400, 240), (392, 268), (396, 284)), w=2.6, head=False)
    ink(d, [(384, 262), (414, 262)], w=2.0, alpha=190, head=False)
    caption(im, ["上所施下所效"])


def s094(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(378, 186), (378, 288)], w=3.2, head=False)
    ink(d, [(378, 186), (376, 172)], w=2.2, alpha=160, head=False)
    ink(d, [(348, 238), (420, 238)], w=2.6, head=False)
    caption(im, ["灼剝龜也"])


def s095(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(342, 190), (418, 190), (418, 268), (342, 268), (342, 190)], w=2.8, head=False)
    ink(d, [(380, 156), (380, 288)], w=3.0, head=False)
    caption(im, ["可施行也"])


def s096(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(346, 196), (414, 284)], w=3.2, head=False)
    ink(d, [(414, 196), (346, 284)], w=3.2, head=False)
    caption(im, ["交也"])


def s097(im):
    d = ImageDraw.Draw(im, "RGBA")
    for dy in (0, 56):
        ink(d, [(350, 176 + dy), (410, 240 + dy)], w=3.0, head=False)
        ink(d, [(410, 176 + dy), (350, 240 + dy)], w=3.0, head=False)
    caption(im, ["二爻也"])


def eye(d, cx, cy, w=64, h=30, pupils=(0,), r=5, ww=2.8, double=False):
    x0, x1, y0, y1 = cx - w // 2, cx + w // 2, cy - h // 2, cy + h // 2
    ink(d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)], w=ww, head=False)
    import math
    for px in pupils:
        for rr in ((r, r // 2) if double else (r,)):
            pts = [(cx + px + rr * math.cos(a), cy + rr * math.sin(a))
                   for a in [i * math.pi / 6 for i in range(13)]]
            ink(d, pts, w=1.8, head=False)


def s098(im):
    d = ImageDraw.Draw(im, "RGBA")
    eye(d, 380, 244, 74, 32, pupils=(-7, 7))
    ink(d, [(420, 168), (356, 190)], w=3.0, head=False)
    caption(im, ["舉目使人"])


def s099(im):
    d = ImageDraw.Draw(im, "RGBA")
    eye(d, 380, 238, 88, 42, pupils=(-11, 11), r=9, double=True)
    caption(im, ["人眼"])


def s100(im):
    d = ImageDraw.Draw(im, "RGBA")
    eye(d, 320, 238, 64, 30, pupils=(-8,))
    eye(d, 440, 238, 64, 30, pupils=(8,))
    caption(im, ["左右視也"])


def s101(im):
    d = ImageDraw.Draw(im, "RGBA")
    eye(d, 380, 262, 80, 34, pupils=(-9, 9))
    for x0, x1 in ((332, 428),):
        ink(d, bez((x0, 232), (380, 208), (x1, 232)), w=3.0, head=False)
        ink(d, bez((x0 + 14, 214), (380, 192), (x1 - 14, 214)), w=2.4, alpha=190, head=False)
    for i, y in enumerate((176, 160)):
        ink(d, [(346 + i * 8, y), (414 - i * 8, y)], w=1.8, alpha=150, head=False)
    caption(im, ["目上毛也"])


def s102(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 186), (420, 186), (420, 258), (380, 284), (340, 258), (340, 186)], w=2.8, head=False)
    ink(d, [(380, 186), (380, 264)], w=2.2, alpha=200, head=False)
    ink(d, [(356, 170), (404, 170)], w=2.6, head=False)
    caption(im, ["所以扞身蔽目"])


def s103(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 176), (380, 250)], w=2.8, head=False)
    ink(d, [(364, 212), (396, 212)], w=2.2, head=False)
    ink(d, bez((364, 250), (380, 270), (396, 250)), w=2.6, head=False)
    caption(im, ["鼻也"])


def s104(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 188), (380, 250)], w=2.6, head=False)
    ink(d, [(368, 218), (392, 218)], w=2.0, head=False)
    ink(d, bez((350, 264), (380, 284), (410, 264)), w=2.6, head=False)
    caption(im, ["此亦自字也"])


def s105(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(368, 178), (368, 250)], w=2.8, head=False)
    ink(d, [(352, 212), (384, 212)], w=2.2, head=False)
    ink(d, bez((352, 250), (368, 270), (384, 250)), w=2.6, head=False)
    for i in range(2):
        ink(d, bez((404 + i * 16, 200 + i * 22), (424 + i * 16, 214 + i * 22), (404 + i * 16, 226 + i * 22)),
            w=2.0, alpha=170 - i * 40, head=False)
    caption(im, ["引氣自畀"])


def s106(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x in (318, 402):
        ink(d, [(x, 208), (x + 60, 208), (x + 60, 268), (x, 268), (x, 208)], w=2.6, head=False)
        ink(d, [(x + 12, 238), (x + 48, 238)], w=1.8, alpha=190, head=False)
    caption(im, ["二百也"])


def s107(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((380, 226), (352, 188), (326, 156)), w=2.8, head=False)
    ink(d, bez((380, 226), (408, 188), (434, 156)), w=2.8, head=False)
    ink(d, [(348, 248), (412, 248), (412, 292), (348, 292), (348, 248)], w=2.4, head=False)
    ink(d, [(360, 270), (400, 270)], w=1.8, alpha=180, head=False)
    caption(im, ["數飛也"])


def s108(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 292), (380, 210)], w=2.4, head=False)
    for sgn in (-1, 1):
        ink(d, bez((380, 232), (380 + sgn * 34, 206), (380 + sgn * 62, 172)), w=2.8, head=False)
        ink(d, bez((380, 258), (380 + sgn * 32, 236), (380 + sgn * 58, 206)), w=2.6, head=False)
    for sgn in (-1, 1):
        ink(d, [(380 + sgn * 44, 190), (380 + sgn * 48, 178)], w=1.6, alpha=140, head=False)
    caption(im, ["鳥長毛也"])


def ell(d, cx, cy, rx, ry, w=2.6, n=16, alpha=255):
    import math
    pts = [(cx + rx * math.cos(a), cy + ry * math.sin(a))
           for a in [i * 2 * math.pi / n for i in range(n + 1)]]
    ink(d, pts, w=w, alpha=alpha, head=False)


def bird(d, cx, cy, sc=1.0):
    ell(d, cx, cy, 34 * sc, 21 * sc, w=2.6 * sc)
    ell(d, cx + 34 * sc, cy - 18 * sc, 11 * sc, 11 * sc, w=2.4 * sc, n=12)
    ink(d, [(cx + 44 * sc, cy - 22 * sc), (cx + 58 * sc, cy - 18 * sc), (cx + 44 * sc, cy - 13 * sc)],
        w=2.0 * sc, head=False)
    ink(d, [(cx - 30 * sc, cy - 6 * sc), (cx - 52 * sc, cy - 12 * sc)], w=2.2 * sc, head=False)
    ink(d, [(cx - 28 * sc, cy + 6 * sc), (cx - 50 * sc, cy + 16 * sc)], w=2.2 * sc, head=False)
    ink(d, [(cx + 8 * sc, cy + 20 * sc), (cx + 6 * sc, cy + 36 * sc)], w=2.0 * sc, head=False)
    ink(d, [(cx - 8 * sc, cy + 18 * sc), (cx - 12 * sc, cy + 34 * sc)], w=2.0 * sc, head=False)


def s109(im):
    d = ImageDraw.Draw(im, "RGBA")
    bird(d, 396, 216, 1.55)
    caption(im, ["短尾總名"])


def s110(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(316, 262), (452, 262)], w=2.6, head=False)
    ink(d, [(316, 262), (300, 226)], w=2.4, head=False)
    ink(d, [(452, 262), (468, 226)], w=2.4, head=False)
    bird(d, 384, 172, 1.0)
    caption(im, ["自奮奞"])


def s111(im):
    d = ImageDraw.Draw(im, "RGBA")
    bird(d, 396, 224, 1.5)
    ink(d, [(424, 176), (410, 152)], w=2.4, head=False)
    ink(d, [(444, 180), (462, 158)], w=2.4, head=False)
    caption(im, ["有毛角"])


def s112(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((392, 282), (352, 238), (312, 190)), w=3.0, head=False)
    ink(d, bez((396, 282), (436, 238), (476, 190)), w=3.0, head=False)
    caption(im, ["羊角也"])


def s113(im):
    d = ImageDraw.Draw(im, "RGBA")
    eye(d, 380, 246, 78, 34, pupils=(-8, 8))
    ink(d, bez((344, 214), (380, 198), (416, 214)), w=2.6, head=False)
    caption(im, ["目少精也"])


def s114(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((380, 216), (340, 188), (314, 150)), w=2.8, head=False)
    ink(d, bez((380, 216), (420, 188), (446, 150)), w=2.8, head=False)
    ink(d, [(356, 216), (404, 216), (396, 272), (364, 272), (356, 216)], w=2.4, head=False)
    ink(d, [(368, 236), (392, 236)], w=2.0, head=False)
    ink(d, [(366, 272), (364, 290)], w=2.0, head=False)
    ink(d, [(394, 272), (396, 290)], w=2.0, head=False)
    ink(d, bez((354, 244), (336, 254), (326, 270)), w=2.0, head=False)
    caption(im, ["祥也"])


def s115(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i, cx in enumerate((312, 380, 448)):
        h = 250 - i * 14
        ink(d, bez((cx, h + 46), (cx - 26, h + 6), (cx - 46, h - 30)), w=2.6, head=False)
        ink(d, bez((cx, h + 46), (cx + 26, h + 6), (cx + 46, h - 30)), w=2.6, head=False)
    caption(im, ["羊臭也"])


def s116(im):
    d = ImageDraw.Draw(im, "RGBA")
    bird(d, 396, 194, 1.24)
    eye(d, 380, 274, 76, 30, pupils=(-7, 7))
    caption(im, ["鷹隼之視"])


def s117(im):
    d = ImageDraw.Draw(im, "RGBA")
    bird(d, 330, 236, 1.0)
    bird(d, 448, 246, 1.0)
    caption(im, ["雙鳥也"])


def s118(im):
    d = ImageDraw.Draw(im, "RGBA")
    bird(d, 306, 228, 0.86)
    bird(d, 390, 252, 0.9)
    bird(d, 470, 226, 0.86)
    caption(im, ["羣鳥也"])


def s119(im):
    d = ImageDraw.Draw(im, "RGBA")
    bird(d, 384, 214, 1.4)
    ell(d, 384 + 34 * 1.4, 214 - 18 * 1.4, 5, 5, w=1.8, n=10)
    ink(d, [(384 - 40, 214), (384 - 74, 224), (384 - 92, 244)], w=2.4, alpha=200, head=False)
    caption(im, ["長尾禽總名"])


def s120(im):
    d = ImageDraw.Draw(im, "RGBA")
    bird(d, 384, 216, 1.4)
    caption(im, ["孝鳥也"])


def s121(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(322, 200), (438, 200)], w=2.6, head=False)
    ink(d, [(322, 200), (338, 258), (404, 258), (438, 200)], w=2.6, head=False)
    ink(d, [(438, 200), (458, 214)], w=2.2, head=False)
    ink(d, [(356, 258), (352, 282)], w=2.2, head=False)
    ink(d, [(404, 258), (408, 282)], w=2.2, head=False)
    caption(im, ["箕屬"])


def s122(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 182), (340, 274)], w=3.0, head=False)
    ink(d, [(306, 226), (458, 226)], w=3.0, head=False)
    ink(d, [(362, 262), (416, 190)], w=2.4, alpha=200, head=False)
    caption(im, ["交積材也"])


def s123(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((392, 180), (338, 244), (396, 288)), w=3.0, head=False)
    caption(im, ["小也"])


def s124(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((352, 184), (314, 240), (354, 286)), w=2.6, head=False)
    ink(d, bez((416, 184), (378, 240), (418, 286)), w=2.6, head=False)
    caption(im, ["微也"])


def s125(im):
    d = ImageDraw.Draw(im, "RGBA")
    for cx in (330, 380, 430):
        ink(d, bez((cx, 286), (cx - 22, 244), (cx - 34, 200)), w=2.4, alpha=200, head=False)
    ink(d, bez((380, 286), (392, 262), (380, 236)), w=2.0, head=False)
    caption(im, ["小謹也"])


def s126(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(338, 190), (422, 190)], w=2.8, head=False)
    ink(d, bez((416, 196), (452, 240), (398, 284)), w=3.0, head=False)
    caption(im, ["幽遠也"])


def s127(im):
    d = ImageDraw.Draw(im, "RGBA")
    _hand3(d, 330, 268, 1, 0.92)
    _hand3(d, 434, 268, -1, 0.92)
    ink(d, [(374, 228), (398, 228)], w=2.2, head=False)
    caption(im, ["推予也"])


def s128(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(344, 214), (406, 214), (406, 262), (344, 262), (344, 214)], w=2.6, head=False)
    ink(d, [(452, 176), (424, 250)], w=2.8, head=False)
    caption(im, ["逐也"])


def s129(im):
    d = ImageDraw.Draw(im, "RGBA")
    _hand_down(d, 380, 168, 0.95, 1, spread=10)
    _hand3(d, 380, 276, 1, 0.92)
    ink(d, [(358, 232), (402, 232)], w=2.2, head=False)
    caption(im, ["上下相付"])


def s130(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 196), (336, 272), (392, 272)], w=2.8, head=False)
    ink(d, [(336, 196), (392, 196), (392, 226)], w=2.2, alpha=190, head=False)
    _hand3(d, 410, 272, -1, 0.9)
    caption(im, ["殘穿也"])


def s131(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(356, 192), (356, 268), (420, 268)], w=3.0, head=False)
    ink(d, [(356, 192), (400, 192)], w=2.4, alpha=200, head=False)
    caption(im, ["列骨之殘"])


def s132(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(332, 196), (332, 274)], w=2.8, head=False)
    ink(d, [(332, 196), (386, 196)], w=2.2, alpha=200, head=False)
    ink(d, bez((432, 188), (420, 236), (424, 280)), w=2.8, head=False)
    ink(d, [(416, 286), (444, 286)], w=2.2, head=False)
    caption(im, ["人所離也"])


def s133(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((336, 214), (380, 190), (424, 214)), w=2.8, head=False)
    for i, x in enumerate((352, 376, 400, 420)):
        ink(d, [(x, 214), (x - 6 + i * 4, 278)], w=2.2, alpha=200, head=False)
    caption(im, ["剔肉置骨"])


def s134(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 196), (420, 196), (420, 272), (340, 272), (340, 196)], w=2.6, head=False)
    ink(d, [(356, 224), (404, 224)], w=2.0, alpha=190, head=False)
    ink(d, [(356, 248), (404, 248)], w=2.0, alpha=170, head=False)
    caption(im, ["肉之覈也"])


def s135(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(338, 202), (426, 202), (420, 270), (344, 270), (338, 202)], w=2.6, head=False)
    ink(d, [(352, 216), (376, 256)], w=1.8, alpha=170, head=False)
    ink(d, [(384, 214), (404, 252)], w=1.8, alpha=170, head=False)
    caption(im, ["胾肉"])


def s136(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 200), (424, 206), (418, 268), (342, 262), (336, 200)], w=2.6, head=False)
    ink(d, [(352, 262), (398, 212)], w=2.6, head=False)
    ink(d, [(368, 264), (412, 216)], w=2.2, alpha=190, head=False)
    ink(d, [(440, 214), (452, 214)], w=1.8, alpha=160, head=False)
    ink(d, [(440, 244), (452, 244)], w=1.8, alpha=160, head=False)
    caption(im, ["肉之力也"])


def s137(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((298, 268), (378, 246), (456, 264)), w=2.6, head=False)
    ink(d, bez((298, 268), (380, 300), (456, 264)), w=2.4, head=False)
    ink(d, [(298, 268), (268, 276)], w=3.2, head=False)
    ink(d, [(268, 264), (258, 290)], w=2.6, head=False)
    caption(im, ["兵也"])


def s138(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((298, 268), (378, 246), (456, 264)), w=2.4, head=False)
    ink(d, bez((298, 268), (380, 302), (456, 264)), w=4.4, head=False)
    ink(d, [(298, 268), (268, 276)], w=3.2, head=False)
    ink(d, [(268, 264), (258, 290)], w=2.6, head=False)
    caption(im, ["刀堅也"])


def s139(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i, x in enumerate((330, 360, 392)):
        ink(d, bez((x, 276), (x + 12, 234), (x + 20 + i * 3, 196)), w=2.2, alpha=190, head=False)
    ink(d, bez((440, 176), (426, 216), (412, 252)), w=2.8, head=False)
    caption(im, ["刻也"])


def s140(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i, x in enumerate((326, 352, 380, 408, 434)):
        ink(d, bez((x, 282), (x + 10 + i * 3, 238), (x + 16 + i * 5, 192 - i * 4)), w=2.2, alpha=200 - i * 12, head=False)
    caption(im, ["艸蔡也"])


def s141(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(352, 194), (380, 194), (382, 268)], w=2.8, head=False)
    ink(d, [(382, 268), (418, 268)], w=2.6, head=False)
    ink(d, [(418, 268), (424, 286)], w=2.2, head=False)
    ink(d, [(360, 214), (360, 240)], w=1.8, alpha=170, head=False)
    caption(im, ["手耕曲木"])


def s142(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((356, 286), (390, 236), (420, 178)), w=3.0, head=False)
    for i in range(3):
        ink(d, [(374 - i * 2, 258 - i * 22), (400 - i * 4, 244 - i * 22)], w=1.8, alpha=170 - i * 20, head=False)
    caption(im, ["獸角也"])


def s143(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x0 in (352, 408):
        ink(d, [(x0, 220), (x0, 286)], w=2.8, head=False)
        for k in (246, 272):
            ink(d, [(x0 - 6, k), (x0 + 6, k)], w=2.0, alpha=190, head=False)
        ink(d, bez((x0 + 4, 262), (x0 + 16, 264), (x0 + 20, 278)), w=2.2, head=False)
        ink(d, bez((x0 + 4, 240), (x0 + 16, 242), (x0 + 20, 256)), w=2.2, head=False)
    caption(im, ["冬生艸也"])


def s144(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(318, 200), (436, 200)], w=2.6, head=False)
    ink(d, [(318, 200), (334, 258), (420, 258), (436, 200)], w=2.6, head=False)
    ink(d, [(350, 258), (346, 282)], w=2.2, head=False)
    ink(d, [(404, 258), (408, 282)], w=2.2, head=False)
    ink(d, [(436, 200), (456, 214)], w=2.2, head=False)
    caption(im, ["簸也"])


def s145(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 216), (446, 216)], w=3.0, head=False)
    ink(d, [(348, 216), (340, 280)], w=2.4, head=False)
    ink(d, [(428, 216), (436, 280)], w=2.4, head=False)
    caption(im, ["下基也"])


def s146(im):
    d = ImageDraw.Draw(im, "RGBA")
    _hand3(d, 356, 262, 1, 0.95)
    ink(d, [(430, 216), (474, 216)], w=2.4, head=False)
    ink(d, [(452, 216), (452, 262)], w=2.4, head=False)
    ink(d, [(430, 262), (474, 262)], w=2.4, head=False)
    caption(im, ["手相左助"])


def s147(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(338, 202), (424, 202)], w=2.8, head=False)
    ink(d, [(338, 262), (424, 262)], w=2.8, head=False)
    ink(d, [(380, 202), (380, 262)], w=2.6, head=False)
    caption(im, ["巧飾也"])


def s148(im):
    d = ImageDraw.Draw(im, "RGBA")
    for dy in (0, 58):
        for dx in (0, 62):
            x, y = 322 + dx, 178 + dy
            ink(d, [(x, y), (x + 46, y)], w=2.0, head=False)
            ink(d, [(x + 23, y), (x + 23, y + 38)], w=1.8, head=False)
            ink(d, [(x, y + 38), (x + 46, y + 38)], w=2.0, head=False)
    caption(im, ["極巧視之"])


def _qi(d, x, y, n=3, dy=0, sc=1.0, alpha=170):
    for i in range(n):
        ink(d, bez((x, y + i * 16 * sc), (x + 12 * sc, y + 8 * sc + i * 16 * sc), (x + 22 * sc, y + i * 16 * sc)), w=1.7, alpha=alpha - i * 18, head=False)


def s149(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 192), (380, 266)], w=2.8, head=False)
    ink(d, [(366, 268), (394, 268)], w=2.4, head=False)
    ink(d, bez((370, 200), (340, 194), (328, 252)), w=2.6, head=False)
    ink(d, bez((390, 200), (420, 194), (432, 252)), w=2.6, head=False)
    ink(d, bez((328, 252), (334, 266), (346, 264)), w=2.0, alpha=160, head=False)
    ink(d, bez((432, 252), (426, 266), (414, 264)), w=2.0, alpha=160, head=False)
    caption(im, ["以舞降神"])


def s150(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 208), (330, 268), (430, 268), (430, 208), (330, 208)], w=2.8, head=False)
    ink(d, [(346, 238), (414, 238)], w=2.4, head=False)
    caption(im, ["从口含一"])


def s151(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 192), (336, 236), (416, 236), (416, 192), (336, 192)], w=2.6, head=False)
    ink(d, [(350, 214), (402, 214)], w=2.2, head=False)
    ink(d, [(372, 250), (372, 292)], w=2.6, head=False)
    ink(d, [(372, 250), (356, 262)], w=2.2, head=False)
    caption(im, ["美也"])


def s152(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 224), (336, 276), (424, 276), (424, 224), (336, 224)], w=2.8, head=False)
    ink(d, [(368, 190), (392, 190)], w=2.6, head=False)
    _qi(d, 366, 200, 2, sc=0.8, alpha=150)
    caption(im, ["詞也"])


def s153(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((366, 178), (344, 224), (378, 254)), w=3.0, head=False)
    ink(d, [(378, 254), (410, 288)], w=2.8, head=False)
    ink(d, bez((378, 254), (400, 236), (412, 240)), w=2.2, alpha=170, head=False)
    caption(im, ["曳詞之難"])


def s154(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 206), (436, 206)], w=2.8, head=False)
    ink(d, bez((348, 274), (380, 240), (416, 250)), w=2.8, head=False)
    ink(d, bez((348, 274), (338, 258), (344, 248)), w=2.0, alpha=160, head=False)
    caption(im, ["气欲舒出"])


def s155(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 208), (330, 278), (426, 278), (426, 208), (330, 208)], w=2.8, head=False)
    ink(d, [(348, 228), (408, 228)], w=2.2, head=False)
    ink(d, bez((352, 262), (382, 240), (406, 250)), w=2.2, head=False)
    caption(im, ["肯也"])


def s156(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(338, 198), (432, 198)], w=2.6, head=False)
    ink(d, bez((356, 232), (382, 214), (404, 224)), w=2.2, head=False)
    ink(d, [(378, 246), (356, 292)], w=2.4, head=False)
    ink(d, [(392, 246), (414, 292)], w=2.4, head=False)
    caption(im, ["語所稽也"])


def s157(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 190), (336, 240), (424, 240), (424, 190), (336, 190)], w=2.8, head=False)
    ink(d, [(344, 252), (416, 252)], w=2.6, head=False)
    _qi(d, 356, 264, 2, sc=0.7, alpha=140)
    caption(im, ["痛聲也"])


def s158(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((330, 232), (388, 224), (436, 254)), w=3.0, head=False)
    ink(d, bez((360, 258), (392, 266), (420, 262)), w=1.8, alpha=150, head=False)
    caption(im, ["象气之舒"])


def s159(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 186), (424, 186)], w=2.6, head=False)
    ink(d, [(382, 196), (382, 226)], w=2.4, head=False)
    ink(d, [(366, 196), (366, 214)], w=1.8, alpha=160, head=False)
    ink(d, [(398, 196), (398, 214)], w=1.8, alpha=160, head=False)
    ink(d, [(346, 230), (346, 258), (418, 258), (418, 230)], w=2.4, head=False)
    ink(d, [(344, 274), (344, 310), (424, 310), (424, 274)], w=2.8, head=False)
    caption(im, ["樂也"])


def s160(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 186), (434, 186)], w=2.6, head=False)
    ink(d, [(382, 186), (382, 218)], w=2.6, head=False)
    ink(d, [(364, 186), (364, 206)], w=1.8, alpha=160, head=False)
    ink(d, [(400, 186), (400, 206)], w=1.8, alpha=160, head=False)
    ink(d, [(346, 222), (346, 256), (418, 256), (418, 222)], w=2.4, head=False)
    ink(d, [(360, 256), (350, 300)], w=2.2, head=False)
    ink(d, [(404, 256), (414, 300)], w=2.2, head=False)
    caption(im, ["陳樂立而上見"])


def s161(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 196), (412, 196)], w=2.4, head=False)
    ink(d, [(376, 196), (376, 222)], w=2.4, head=False)
    ink(d, [(348, 226), (348, 264), (408, 264), (408, 226)], w=2.4, head=False)
    ink(d, [(362, 264), (354, 306)], w=2.2, head=False)
    ink(d, [(394, 264), (402, 306)], w=2.2, head=False)
    ink(d, [(452, 176), (418, 240)], w=2.6, head=False)
    ink(d, bez((454, 178), (438, 162), (418, 168)), w=2.2, head=False)
    ink(d, [(438, 168), (430, 182)], w=1.8, head=False)
    ink(d, [(446, 182), (438, 196)], w=1.8, head=False)
    caption(im, ["郭也"])


def s162(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(366, 244), (366, 292), (414, 292), (414, 244)], w=2.4, head=False)
    ink(d, [(356, 244), (424, 244)], w=2.6, head=False)
    ink(d, [(356, 202), (356, 232), (424, 232)], w=2.2, alpha=190, head=False)
    ink(d, [(376, 202), (404, 202)], w=1.8, alpha=150, head=False)
    caption(im, ["還師振旅樂"])


def s163(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 210), (436, 210)], w=2.8, head=False)
    ink(d, [(330, 210), (340, 240), (426, 240), (436, 210)], w=2.4, head=False)
    ink(d, [(382, 240), (382, 274)], w=2.4, head=False)
    ink(d, [(356, 288), (408, 288)], w=2.4, head=False)
    ink(d, [(356, 288), (352, 302)], w=2.0, head=False)
    ink(d, [(408, 288), (412, 302)], w=2.0, head=False)
    caption(im, ["古食肉器"])


def s164(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(332, 226), (434, 226)], w=2.6, head=False)
    ink(d, [(332, 226), (342, 254), (424, 254), (434, 226)], w=2.2, head=False)
    ink(d, [(382, 254), (382, 284)], w=2.2, head=False)
    ink(d, [(358, 296), (406, 296)], w=2.2, head=False)
    ink(d, [(372, 196), (372, 172), (394, 172), (394, 196)], w=2.4, head=False)
    caption(im, ["行禮之器"])


def s165(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 234), (436, 234)], w=2.6, head=False)
    ink(d, [(330, 234), (340, 262), (426, 262), (436, 234)], w=2.2, head=False)
    for i, y in enumerate((212, 196, 180)):
        ink(d, [(352 - i * 4, y), (414 + i * 4, y)], w=2.0, alpha=200 - i * 20, head=False)
    ink(d, [(382, 262), (382, 292)], w=2.2, head=False)
    ink(d, [(358, 302), (406, 302)], w=2.2, head=False)
    caption(im, ["豆之豐滿"])


def s166(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 224), (432, 224)], w=2.6, head=False)
    ink(d, [(336, 224), (344, 258), (424, 258), (432, 224)], w=2.2, head=False)
    ink(d, [(382, 258), (382, 288)], w=2.2, head=False)
    ink(d, [(360, 300), (404, 300)], w=2.2, head=False)
    ink(d, bez((360, 210), (382, 194), (406, 210)), w=2.2, alpha=190, head=False)
    ink(d, [(352, 206), (412, 206)], w=1.8, alpha=170, head=False)
    caption(im, ["古陶器"])


def s167(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(348, 200), (424, 200)], w=2.6, head=False)
    ink(d, bez((350, 206), (376, 240), (392, 288)), w=2.6, head=False)
    ink(d, bez((424, 206), (400, 242), (386, 288)), w=2.6, head=False)
    caption(im, ["虎文也"])


def s168(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(346, 190), (402, 190)], w=2.2, head=False)
    ink(d, bez((346, 196), (368, 238), (378, 292)), w=2.6, head=False)
    ink(d, bez((404, 196), (392, 240), (382, 292)), w=2.2, head=False)
    ink(d, [(382, 292), (368, 322)], w=2.2, head=False)
    ink(d, [(392, 292), (406, 322)], w=2.2, head=False)
    ink(d, bez((410, 230), (440, 250), (446, 292)), w=2.2, alpha=180, head=False)
    caption(im, ["山獸之君"])


def s169(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x0, f in ((318, 1), (386, -1)):
        ink(d, [(x0, 196), (x0 + 56 * f, 196)], w=2.1, head=False)
        ink(d, bez((x0, 202), (x0 + 22 * f, 234), (x0 + 30 * f, 282)), w=2.3, head=False)
        ink(d, [(x0 + 22 * f, 282), (x0 + 14 * f, 310)], w=2.0, head=False)
        ink(d, [(x0 + 34 * f, 282), (x0 + 42 * f, 310)], w=2.0, head=False)
    caption(im, ["虎怒也"])


def s170(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 232), (344, 232), (344, 280), (420, 280), (420, 232), (434, 232)], w=2.6, head=False)
    caption(im, ["飯食之用器"])


def s171(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(346, 214), (346, 236)], w=2.2, head=False)
    ink(d, [(424, 214), (424, 236)], w=2.2, head=False)
    ink(d, [(346, 236), (368, 292), (400, 292), (424, 236)], w=2.6, head=False)
    ink(d, [(362, 296), (404, 296)], w=2.2, head=False)
    caption(im, ["飯器也"])


def s172(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(366, 176), (410, 176)], w=2.4, head=False)
    ink(d, [(388, 176), (388, 216)], w=2.4, head=False)
    ink(d, [(388, 216), (376, 236)], w=2.0, head=False)
    ink(d, [(388, 216), (400, 236)], w=2.0, head=False)
    ink(d, [(348, 274), (348, 300), (428, 300), (428, 274)], w=2.6, head=False)
    caption(im, ["人相違也"])


def s173(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 228), (344, 228), (344, 276), (420, 276), (420, 228), (434, 228)], w=2.6, head=False)
    ink(d, [(380, 258), (396, 258)], w=3.0, head=False)
    caption(im, ["祭所薦牲血"])


def s174(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(372, 226), (390, 244)], w=4.2, head=False)
    caption(im, ["有所絕止"])


def s175(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x in (344, 416):
        ink(d, [(x, 214), (x, 288)], w=2.4, head=False)
    for y in (214, 288):
        ink(d, [(344, y), (416, y)], w=2.4, head=False)
    ink(d, [(376, 240), (392, 240)], w=3.0, head=False)
    caption(im, ["巴越之赤石"])


def s176(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 178), (380, 224)], w=2.4, head=False)
    ink(d, [(368, 194), (356, 216)], w=2.0, head=False)
    ink(d, [(392, 194), (404, 216)], w=2.0, head=False)
    ink(d, [(364, 224), (396, 224)], w=2.2, head=False)
    for x in (356, 414):
        ink(d, [(x, 246), (x, 306)], w=2.2, head=False)
    for y in (246, 306):
        ink(d, [(356, y), (414, y)], w=2.2, head=False)
    ink(d, [(380, 268), (394, 268)], w=2.6, head=False)
    caption(im, ["東方色"])


def s177(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x in (338, 380, 424):
        ink(d, [(x, 208), (x, 300)], w=2.6, head=False)
    for y in (208, 250, 300):
        ink(d, [(338, y), (424, y)], w=2.6, head=False)
    ink(d, [(372, 242), (388, 242)], w=2.2, head=False)
    caption(im, ["八家一井"])


def s178(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 224), (340, 286), (424, 286), (424, 224), (340, 224)], w=2.4, head=False)
    for y in (244, 262):
        ink(d, [(356, y), (404, y)], w=2.0, alpha=190, head=False)
    ink(d, [(438, 236), (446, 292)], w=2.2, head=False)
    ink(d, [(438, 236), (428, 244)], w=1.8, head=False)
    caption(im, ["穀之馨香"])


def s179(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(342, 232), (342, 288), (420, 288), (420, 232)], w=2.4, head=False)
    ink(d, [(354, 232), (408, 232)], w=2.2, head=False)
    for i, x in enumerate((364, 382, 400)):
        ink(d, [(x, 254 + i % 2 * 12), (x + 8, 254 + i % 2 * 12)], w=2.0, alpha=180, head=False)
    ink(d, [(434, 240), (442, 296)], w=2.2, head=False)
    for i in range(2):
        ink(d, bez((352 - i * 6, 224 - i * 16), (368 - i * 4, 214 - i * 16), (382 - i * 2, 222 - i * 16)), w=1.5, alpha=130, head=False)
    caption(im, ["以降神"])


def s180(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((382, 204), (356, 226), (342, 230)), w=2.4, head=False)
    ink(d, bez((382, 204), (408, 226), (422, 230)), w=2.4, head=False)
    ink(d, [(336, 234), (428, 234)], w=2.4, head=False)
    ink(d, [(348, 242), (356, 290), (408, 290), (416, 242)], w=2.2, head=False)
    for y in (258, 274):
        ink(d, [(368, y), (396, y)], w=1.8, alpha=180, head=False)
    ink(d, [(380, 296), (380, 306)], w=2.0, head=False)
    ink(d, [(366, 308), (394, 308)], w=2.0, head=False)
    caption(im, ["一米也"])


def s181(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 196), (342, 256)], w=2.6, head=False)
    ink(d, [(382, 196), (422, 256)], w=2.6, head=False)
    ink(d, [(336, 262), (428, 262)], w=2.6, head=False)
    caption(im, ["三合也"])


def s182(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 184), (346, 226)], w=2.2, head=False)
    ink(d, [(380, 184), (414, 226)], w=2.2, head=False)
    ink(d, [(338, 230), (422, 230)], w=2.2, head=False)
    ink(d, [(350, 240), (350, 262), (410, 262), (410, 240)], w=2.2, head=False)
    ink(d, [(352, 270), (352, 292), (408, 292), (408, 270)], w=2.2, head=False)
    caption(im, ["合也"])


def s183(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((382, 186), (340, 218), (326, 222)), w=2.4, head=False)
    ink(d, bez((382, 186), (424, 218), (438, 222)), w=2.4, head=False)
    ink(d, [(320, 228), (444, 228)], w=2.4, head=False)
    ink(d, [(342, 238), (342, 300), (422, 300), (422, 238)], w=2.4, head=False)
    for y in (258, 278):
        ink(d, [(364, y), (400, y)], w=2.0, alpha=190, head=False)
    caption(im, ["穀藏也"])


def s184(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(400, 190), (358, 294)], w=3.0, head=False)
    ink(d, [(400, 190), (424, 282)], w=2.6, head=False)
    caption(im, ["內也"])


def s185(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((366, 206), (382, 194), (398, 206)), w=2.2, head=False)
    ink(d, [(354, 212), (410, 212)], w=2.4, head=False)
    ink(d, bez((354, 214), (338, 250), (350, 288)), w=2.4, head=False)
    ink(d, bez((410, 214), (426, 250), (414, 288)), w=2.4, head=False)
    ink(d, [(352, 290), (412, 290)], w=2.2, head=False)
    for y in (244, 268):
        ink(d, [(358, y), (406, y)], w=1.6, alpha=160, head=False)
    caption(im, ["瓦器"])


def s186(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 296), (430, 196)], w=2.6, head=False)
    ink(d, [(430, 196), (446, 210)], w=2.4, head=False)
    ink(d, [(330, 296), (318, 286)], w=2.2, head=False)
    ink(d, [(344, 288), (328, 300)], w=1.8, alpha=180, head=False)
    ink(d, [(336, 290), (326, 280)], w=1.8, alpha=180, head=False)
    caption(im, ["弓弩矢也"])


def s187(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(326, 232), (438, 232)], w=2.2, head=False)
    ink(d, [(326, 232), (340, 246), (424, 246), (438, 232)], w=1.8, alpha=180, head=False)
    ink(d, [(340, 250), (340, 306), (424, 306), (424, 250)], w=2.4, head=False)
    ink(d, [(362, 270), (362, 292), (402, 292), (402, 270)], w=1.8, alpha=170, head=False)
    ink(d, [(330, 300), (434, 300)], w=2.4, head=False)
    ink(d, [(330, 306), (322, 320)], w=2.0, head=False)
    ink(d, [(434, 306), (442, 320)], w=2.0, head=False)
    caption(im, ["崇也"])


def s188(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 226), (434, 226)], w=2.6, head=False)
    ink(d, [(330, 226), (330, 302)], w=2.6, head=False)
    ink(d, [(434, 226), (434, 302)], w=2.6, head=False)
    caption(im, ["象遠界也"])


def s189(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(320, 236), (444, 236), (444, 306), (320, 306), (320, 236)], w=2.4, head=False)
    ink(d, [(348, 264), (416, 264), (416, 306)], w=2.0, head=False)
    ink(d, [(348, 264), (348, 306)], w=2.0, head=False)
    for x in (344, 416):
        ink(d, [(x, 232), (x, 214)], w=1.8, head=False)
        ink(d, [(x - 10, 212), (x + 12, 212)], w=2.0, head=False)
    caption(im, ["民所度居"])


def s190(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(328, 314), (446, 314)], w=2.6, head=False)
    ink(d, bez((356, 312), (374, 292), (388, 286)), w=2.2, head=False)
    ink(d, bez((418, 312), (400, 292), (386, 286)), w=2.2, head=False)
    ink(d, [(352, 288), (352, 252), (416, 252), (416, 288)], w=2.4, head=False)
    ink(d, [(352, 288), (416, 288)], w=2.2, head=False)
    ink(d, [(344, 246), (428, 246)], w=2.4, head=False)
    ink(d, [(382, 246), (382, 224)], w=2.6, head=False)
    caption(im, ["人所為絕高丘"])


def s191(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 216), (428, 216)], w=2.2, head=False)
    ink(d, [(346, 222), (346, 250), (416, 250), (416, 222)], w=2.2, head=False)
    ink(d, [(352, 262), (352, 296), (412, 296), (412, 262), (352, 262)], w=2.4, head=False)
    ink(d, [(368, 280), (396, 280)], w=2.0, alpha=185, head=False)
    caption(im, ["獻也"])


def s192(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(352, 214), (352, 248), (412, 248), (412, 214), (352, 214)], w=2.4, head=False)
    ink(d, [(368, 232), (396, 232)], w=2.0, alpha=185, head=False)
    ink(d, [(346, 258), (346, 286), (416, 286), (416, 258)], w=2.2, head=False)
    ink(d, [(336, 292), (428, 292)], w=2.2, head=False)
    caption(im, ["厚也"])


def s193(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 206), (428, 206)], w=2.2, head=False)
    ink(d, [(346, 212), (346, 238), (416, 238), (416, 212)], w=2.2, head=False)
    for i, y in enumerate((250, 266, 282, 298)):
        ink(d, [(352 - i * 3, y), (412 + i * 3, y)], w=2.0, alpha=200 - i * 22, head=False)
    caption(im, ["滿也"])


def s194(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((382, 190), (346, 216), (334, 220)), w=2.2, head=False)
    ink(d, bez((382, 190), (418, 216), (430, 220)), w=2.2, head=False)
    ink(d, [(330, 226), (434, 226)], w=2.2, head=False)
    ink(d, [(342, 232), (342, 294), (422, 294), (422, 232)], w=2.2, head=False)
    ink(d, [(366, 250), (366, 274), (398, 274), (398, 250)], w=1.8, alpha=180, head=False)
    ink(d, [(382, 300), (382, 312)], w=2.0, head=False)
    caption(im, ["穀所振入"])


def s195(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 168), (382, 216)], w=2.2, head=False)
    ink(d, [(382, 176), (360, 196)], w=1.8, alpha=190, head=False)
    ink(d, [(382, 176), (404, 196)], w=1.8, alpha=190, head=False)
    ink(d, [(358, 172), (354, 184)], w=1.6, alpha=170, head=False)
    ink(d, [(406, 172), (410, 184)], w=1.6, alpha=170, head=False)
    ink(d, [(334, 230), (430, 230)], w=2.2, head=False)
    ink(d, [(342, 236), (342, 300), (422, 300), (422, 236)], w=2.2, head=False)
    ink(d, [(366, 256), (366, 280), (398, 280), (398, 256)], w=1.6, alpha=170, head=False)
    caption(im, ["愛瀒也"])


def s196(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 200), (382, 300)], w=2.6, head=False)
    ink(d, [(382, 214), (356, 236)], w=2.2, head=False)
    ink(d, [(382, 214), (408, 236)], w=2.2, head=False)
    ink(d, [(354, 234), (348, 248)], w=1.7, alpha=180, head=False)
    ink(d, [(410, 234), (416, 248)], w=1.7, alpha=180, head=False)
    ink(d, [(366, 300), (382, 314)], w=1.8, head=False)
    ink(d, [(398, 300), (382, 314)], w=1.8, head=False)
    caption(im, ["周所受瑞麥"])


def s197(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 176), (382, 262)], w=2.4, head=False)
    ink(d, [(382, 190), (358, 210)], w=2.0, head=False)
    ink(d, [(382, 190), (406, 210)], w=2.0, head=False)
    ink(d, [(356, 208), (350, 220)], w=1.6, alpha=180, head=False)
    ink(d, [(408, 208), (414, 220)], w=1.6, alpha=180, head=False)
    ink(d, [(382, 264), (362, 306)], w=2.2, head=False)
    ink(d, [(382, 264), (402, 306)], w=2.2, head=False)
    caption(im, ["芒穀"])


def s198(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 206), (360, 300)], w=2.8, head=False)
    ink(d, [(396, 206), (412, 296)], w=2.8, head=False)
    ink(d, [(360, 300), (372, 300)], w=1.8, alpha=170, head=False)
    ink(d, [(412, 296), (402, 300)], w=1.8, alpha=170, head=False)
    caption(im, ["行遲曳夊夊"])


def s199(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 204), (348, 300)], w=2.8, head=False)
    ink(d, [(382, 204), (418, 300)], w=2.8, head=False)
    ink(d, [(348, 300), (338, 296)], w=1.8, alpha=170, head=False)
    ink(d, [(418, 300), (428, 296)], w=1.8, alpha=170, head=False)
    caption(im, ["對臥也"])


def _wood(d, x, y, sc=1.0, alpha=200):
    ink(d, [(x, y), (x, y + 84 * sc)], w=2.6 * sc, head=False)
    ink(d, [(x, y + 24 * sc), (x - 22 * sc, y + 52 * sc)], w=2.0 * sc, alpha=alpha, head=False)
    ink(d, [(x, y + 22 * sc), (x + 22 * sc, y + 50 * sc)], w=2.0 * sc, alpha=alpha, head=False)
    ink(d, [(x, y + 84 * sc), (x - 12 * sc, y + 100 * sc)], w=1.7 * sc, alpha=alpha - 30, head=False)
    ink(d, [(x, y + 84 * sc), (x + 12 * sc, y + 100 * sc)], w=1.7 * sc, alpha=alpha - 30, head=False)


def s200(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((330, 288), (386, 302), (440, 266)), w=2.6, head=False)
    ink(d, bez((360, 292), (358, 274), (370, 268)), w=1.6, alpha=160, head=False)
    ink(d, bez((396, 278), (392, 260), (404, 254)), w=1.6, alpha=160, head=False)
    ink(d, [(440, 266), (440, 238)], w=2.2, head=False)
    for i, (dx, dy) in enumerate(((0, -14), (12, -6), (-12, -6), (0, -22))):
        ink(d, [(430 + dx * 0.4, 238), (432 + dx, 238 + dy * 0.6)], w=1.8, alpha=180, head=False)
    ink(d, [(330, 288), (324, 300)], w=1.6, alpha=160, head=False)
    caption(im, ["蔓地連華"])


def s201(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 382, 256, 62, 52, w=2.6)
    ink(d, [(366, 236), (356, 282)], w=2.4, head=False)
    ink(d, [(400, 236), (412, 282)], w=2.4, head=False)
    caption(im, ["相背也"])


def s202(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 186), (380, 306)], w=2.4, head=False)
    for i, y in enumerate((214, 246, 278)):
        ink(d, bez((352, y), (380, y + 12), (408, y)), w=2.2, alpha=200 - i * 20, head=False)
    ink(d, [(352, 214), (342, 236)], w=1.8, alpha=170, head=False)
    caption(im, ["韋束之次弟"])


def s203(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 210), (352, 300)], w=2.6, head=False)
    ink(d, [(382, 210), (404, 296)], w=2.6, head=False)
    ink(d, [(352, 300), (330, 268)], w=2.0, alpha=180, head=False)
    caption(im, ["從後至"])


def s204(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 210), (362, 300)], w=2.6, head=False)
    ink(d, [(384, 210), (406, 296)], w=2.6, head=False)
    ink(d, [(420, 268), (444, 268)], w=2.2, head=False)
    caption(im, ["以後灸之"])


def s205(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(328, 264), (446, 264)], w=2.8, head=False)
    ink(d, [(380, 262), (356, 196)], w=2.6, head=False)
    ink(d, [(396, 262), (422, 196)], w=2.6, head=False)
    caption(im, ["磔也"])


def s206(im):
    d = ImageDraw.Draw(im, "RGBA")
    _wood(d, 382, 196, 1.0, 210)
    caption(im, ["冒地而生"])


def s207(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 196), (382, 300)], w=2.6, head=False)
    ink(d, [(382, 222), (356, 250)], w=2.0, head=False)
    ink(d, [(382, 220), (408, 248)], w=2.0, head=False)
    ell(d, 382, 232, 26, 26, w=2.2)
    caption(im, ["動也"])


def s208(im):
    d = ImageDraw.Draw(im, "RGBA")
    _wood(d, 340, 200, 0.85, 190)
    _wood(d, 424, 200, 0.85, 190)
    caption(im, ["平土有叢木"])


def s209(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 262), (434, 262)], w=2.6, head=False)
    ink(d, [(382, 296), (382, 208)], w=2.8, head=False)
    ink(d, [(382, 208), (366, 194)], w=1.8, alpha=180, head=False)
    caption(im, ["艸木之初"])


def s210(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 150), (382, 286)], w=2.8, head=False)
    for y in (216, 184, 152):
        ink(d, [(382, y), (354, y + 22)], w=2.0, alpha=195, head=False)
        ink(d, [(382, y), (410, y + 22)], w=2.0, alpha=195, head=False)
    ink(d, [(382, 286), (370, 300)], w=1.7, alpha=160, head=False)
    ink(d, [(382, 286), (394, 300)], w=1.7, alpha=160, head=False)
    ink(d, bez((344, 138), (382, 122), (420, 138)), w=1.8, alpha=150, head=False)
    caption(im, ["日所登"])


def s211(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 290), (434, 290)], w=2.6, head=False)
    ink(d, [(382, 290), (404, 216)], w=2.8, head=False)
    ink(d, [(392, 246), (418, 240)], w=1.9, alpha=180, head=False)
    ink(d, [(398, 228), (416, 214)], w=1.9, alpha=170, head=False)
    caption(im, ["出也"])


def s212(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 216), (434, 216)], w=2.6, head=False)
    ink(d, [(382, 216), (360, 290)], w=2.8, head=False)
    ink(d, [(372, 256), (346, 262)], w=1.9, alpha=180, head=False)
    ink(d, [(366, 274), (348, 288)], w=1.9, alpha=170, head=False)
    caption(im, ["周也"])


def s213(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(322, 306), (442, 306)], w=2.6, head=False)
    ink(d, [(354, 302), (354, 274), (410, 274), (410, 302)], w=2.2, head=False)
    ink(d, [(362, 272), (362, 240), (402, 240), (402, 272)], w=2.2, head=False)
    ink(d, [(382, 238), (382, 216)], w=2.2, head=False)
    caption(im, ["進也"])


def s214(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(360, 186), (360, 300)], w=2.6, head=False)
    ink(d, [(360, 186), (340, 210)], w=1.9, alpha=190, head=False)
    ink(d, [(360, 186), (380, 210)], w=1.9, alpha=190, head=False)
    ink(d, [(360, 234), (404, 200)], w=2.4, head=False)
    ink(d, [(404, 200), (416, 208)], w=1.8, alpha=170, head=False)
    ink(d, [(360, 300), (348, 312)], w=1.7, alpha=160, head=False)
    ink(d, [(360, 300), (372, 312)], w=1.7, alpha=160, head=False)
    caption(im, ["木別生條"])


def s215(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(332, 262), (434, 262)], w=2.6, head=False)
    ink(d, [(382, 262), (382, 206)], w=2.8, head=False)
    ink(d, [(382, 222), (364, 204)], w=1.9, alpha=185, head=False)
    ink(d, [(382, 222), (400, 204)], w=1.9, alpha=185, head=False)
    ink(d, [(364, 200), (400, 200)], w=1.8, alpha=170, head=False)
    ink(d, [(382, 262), (382, 300)], w=1.8, alpha=160, head=False)
    caption(im, ["進也"])


def s216(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((410, 194), (392, 210), (370, 232)), w=2.4, head=False)
    ink(d, bez((370, 232), (378, 248), (392, 244)), w=1.8, alpha=170, head=False)
    ink(d, [(344, 262), (424, 262)], w=2.4, head=False)
    ink(d, [(382, 262), (382, 292)], w=2.2, head=False)
    ink(d, [(382, 292), (366, 312)], w=1.8, alpha=170, head=False)
    ink(d, [(382, 292), (398, 312)], w=1.8, alpha=170, head=False)
    caption(im, ["艸葉也"])


def s217(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(342, 214), (424, 210)], w=2.6, head=False)
    for i, x in enumerate((404, 424, 444)):
        ink(d, bez((x, 216), (x + 4, 244), (x + 10 - i * 3, 268 + i * 6)), w=2.0, alpha=195 - i * 22, head=False)
    ink(d, [(342, 214), (330, 240)], w=2.0, alpha=180, head=False)
    caption(im, ["艸木華葉𠂹"])


def s218(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(342, 262), (424, 258)], w=2.6, head=False)
    for i, x in enumerate((406, 426, 444)):
        ink(d, bez((x, 258), (x + 2, 230), (x + 8 - i * 3, 206 - i * 6)), w=2.0, alpha=195 - i * 22, head=False)
    ink(d, [(342, 262), (330, 240)], w=2.0, alpha=180, head=False)
    caption(im, ["艸木華葉𠌶"])


def s219(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 296), (382, 250)], w=2.4, head=False)
    ink(d, [(382, 276), (356, 264)], w=1.9, alpha=180, head=False)
    ink(d, [(382, 276), (408, 264)], w=1.9, alpha=180, head=False)
    for i, (dx, dy) in enumerate(((-22, 0), (0, -16), (22, 0), (10, 8), (-10, 8))):
        ink(d, bez((382 + dx * 0.4, 250), (382 + dx * 0.8, 250 + dy * 0.6), (382 + dx, 250 + dy)), w=1.9, alpha=190, head=False)
    caption(im, ["榮也"])


def s220(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 296), (382, 216)], w=2.8, head=False)
    ink(d, bez((382, 216), (376, 202), (356, 204)), w=2.6, head=False)
    ink(d, [(356, 204), (348, 216)], w=1.9, alpha=180, head=False)
    caption(im, ["木之曲頭"])


def s221(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(360, 288), (360, 210)], w=2.4, head=False)
    ink(d, bez((360, 210), (356, 198), (338, 200)), w=2.2, head=False)
    ink(d, [(392, 210), (416, 288)], w=2.2, head=False)
    ink(d, [(392, 210), (378, 226)], w=1.7, alpha=170, head=False)
    ink(d, [(362, 264), (374, 264), (374, 276), (362, 276), (362, 264)], w=1.5, alpha=150, head=False)
    caption(im, ["留止也"])


def s222(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(326, 274), (438, 270)], w=2.6, head=False)
    for x in (356, 386, 416):
        ink(d, bez((x, 268), (x - 14, 246), (x, 236)), w=1.9, alpha=190, head=False)
        ink(d, bez((x, 268), (x + 14, 246), (x, 236)), w=1.9, alpha=190, head=False)
        ink(d, [(x, 268), (x, 256)], w=1.5, alpha=160, head=False)
    caption(im, ["鳥在木上曰巢"])


def s223(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 190), (382, 292)], w=2.8, head=False)
    ink(d, [(382, 236), (404, 236)], w=2.2, head=False)
    for i, (y, r) in enumerate(((252, 3.2), (272, 2.6), (288, 2.0))):
        ink(d, [(406, y), (406 + r * 2, y)], w=r * 2, alpha=200 - i * 20, head=False)
    caption(im, ["木汁"])


def s224(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 196), (382, 292)], w=2.6, head=False)
    ell(d, 382, 244, 46, 62, w=2.4)
    caption(im, ["縛也"])


def s225(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((340, 216), (382, 234), (424, 216)), w=2.4, head=False)
    ink(d, bez((340, 216), (382, 258), (424, 216)), w=2.4, head=False)
    ink(d, bez((340, 290), (382, 272), (424, 290)), w=2.4, head=False)
    ink(d, [(332, 214), (348, 214)], w=2.2, head=False)
    ink(d, [(416, 214), (432, 214)], w=2.2, head=False)
    ink(d, [(332, 292), (348, 292)], w=2.2, head=False)
    ink(d, [(416, 292), (432, 292)], w=2.2, head=False)
    caption(im, ["橐也"])


def s226(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 382, 250, 66, 58, w=2.8)
    caption(im, ["回也"])


def s227(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(352, 240), (352, 296), (412, 296), (412, 240), (352, 240)], w=2.2, head=False)
    ink(d, [(364, 258), (400, 258)], w=1.8, alpha=185, head=False)
    ink(d, [(352, 296), (342, 312)], w=1.8, alpha=170, head=False)
    ink(d, [(412, 296), (422, 312)], w=1.8, alpha=170, head=False)
    ink(d, [(366, 200), (366, 226), (398, 226), (398, 200), (366, 200)], w=2.0, head=False)
    caption(im, ["物數也"])


def s228(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((382, 208), (346, 236), (346, 282)), w=2.2, head=False)
    ink(d, bez((382, 208), (418, 236), (418, 282)), w=2.2, head=False)
    ink(d, [(346, 282), (418, 282)], w=2.4, head=False)
    ink(d, [(362, 236), (402, 236)], w=1.8, alpha=185, head=False)
    ink(d, [(366, 256), (398, 256)], w=1.8, alpha=185, head=False)
    ink(d, [(352, 284), (344, 306)], w=1.9, head=False)
    ink(d, [(412, 284), (420, 306)], w=1.9, head=False)
    caption(im, ["海介蟲也"])


def s229(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 382, 226, 46, 36, w=2.4)
    ink(d, [(370, 268), (370, 286), (396, 286)], w=2.2, head=False)
    ink(d, [(360, 288), (404, 288)], w=2.2, head=False)
    ink(d, [(354, 264), (368, 276)], w=1.8, alpha=170, head=False)
    caption(im, ["國也"])


def s230(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x in (330, 414):
        ink(d, [(x, 208), (x + 44, 208), (x + 44, 256), (x, 256), (x, 208)], w=2.2, head=False)
        ink(d, [(x + 14, 266), (x + 14, 282), (x + 32, 282)], w=1.8, alpha=170, head=False)
    caption(im, ["鄰道也"])


def s231(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 382, 250, 60, 58, w=2.8)
    ink(d, [(352, 250), (412, 250)], w=2.2, head=False)
    caption(im, ["實也"])


def s232(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(326, 292), (438, 292)], w=2.8, head=False)
    ell(d, 382, 244, 44, 42, w=2.6)
    ink(d, [(360, 244), (404, 244)], w=2.0, head=False)
    caption(im, ["明也"])


def s233(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(326, 300), (438, 300)], w=2.6, head=False)
    ell(d, 382, 258, 38, 36, w=2.4)
    ink(d, [(360, 258), (404, 258)], w=1.8, head=False)
    for i in range(3):
        ink(d, [(354 - i * 8, 238 - i * 12), (368 - i * 6, 226 - i * 12)], w=1.8, alpha=170 - i * 25, head=False)
        ink(d, [(410 + i * 8, 238 - i * 12), (396 + i * 6, 226 - i * 12)], w=1.8, alpha=170 - i * 25, head=False)
    ink(d, [(382, 216), (382, 190)], w=1.8, alpha=160, head=False)
    caption(im, ["日始出光倝倝"])


def _yue(d, cx, cy, r=44, w=2.6, alpha=200, flip=1):
    ink(d, bez((cx, cy - r), (cx - flip * r * 0.95, cy), (cx, cy + r)), w=w, alpha=alpha, head=False)
    ink(d, bez((cx, cy - r), (cx - flip * r * 0.42, cy), (cx, cy + r)), w=w * 0.8, alpha=alpha - 30, head=False)


def s234(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(356, 180), (356, 300)], w=2.8, head=False)
    ink(d, [(356, 182), (392, 182)], w=2.2, head=False)
    for i, x in enumerate((372, 384, 394)):
        ink(d, bez((x, 184), (x + 14, 226 + i * 10), (x + 6, 272 + i * 8)), w=2.0, alpha=195 - i * 20, head=False)
    caption(im, ["旌旗之遊"])


def s235(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((322, 206), (382, 178), (442, 206)), w=2.6, head=False)
    ell(d, 382, 236, 26, 26, w=2.4)
    ink(d, [(360, 236), (404, 236)], w=1.6, alpha=180, head=False)
    ink(d, [(354, 270), (410, 270)], w=1.9, alpha=180, head=False)
    ink(d, [(378, 286), (386, 286)], w=1.5, alpha=165, head=False)
    ink(d, [(370, 276), (352, 304)], w=1.7, alpha=160, head=False)
    ink(d, [(394, 276), (412, 304)], w=1.7, alpha=160, head=False)
    caption(im, ["幽也"])


def s236(im):
    d = ImageDraw.Draw(im, "RGBA")
    for cy in (196, 246, 296):
        ell(d, 382, cy, 24, 22, w=2.2)
        ink(d, [(368, cy), (396, cy)], w=1.6, alpha=185, head=False)
    caption(im, ["精光也"])


def s237(im):
    d = ImageDraw.Draw(im, "RGBA")
    _yue(d, 396, 250, 52, 2.8, 210, 1)
    ink(d, [(376, 236), (396, 236)], w=1.7, alpha=180, head=False)
    ink(d, [(378, 264), (398, 264)], w=1.7, alpha=170, head=False)
    caption(im, ["闕也"])


def s238(im):
    d = ImageDraw.Draw(im, "RGBA")
    _yue(d, 396, 214, 34, 2.6, 205, 1)
    ink(d, bez((362, 268), (396, 282), (430, 268)), w=2.4, head=False)
    ink(d, [(362, 268), (358, 244)], w=1.6, alpha=168, head=False)
    ink(d, [(430, 268), (434, 244)], w=1.6, alpha=168, head=False)
    ink(d, [(396, 280), (396, 322)], w=1.9, alpha=178, head=False)
    caption(im, ["不宜有也"])


def s239(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(306, 210), (306, 286), (374, 286), (374, 210), (306, 210)], w=2.4, head=False)
    ink(d, [(306, 248), (374, 248)], w=1.8, alpha=180, head=False)
    ink(d, [(340, 210), (340, 286)], w=1.8, alpha=180, head=False)
    _yue(d, 440, 248, 38, 2.6, 205, 1)
    caption(im, ["照也"])


def s240(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 208), (330, 294), (434, 294), (434, 208), (330, 208)], w=2.4, head=False)
    ink(d, [(330, 236), (434, 236)], w=1.8, alpha=180, head=False)
    ink(d, [(330, 266), (434, 266)], w=1.8, alpha=180, head=False)
    ink(d, [(358, 208), (358, 294)], w=1.8, alpha=180, head=False)
    ink(d, [(406, 208), (406, 294)], w=1.8, alpha=180, head=False)
    caption(im, ["窗牖麗廔"])


def s241(im):
    d = ImageDraw.Draw(im, "RGBA")
    _yue(d, 368, 250, 52, 2.8, 215, 1)
    ink(d, bez((340, 206), (330, 232), (338, 258)), w=1.8, alpha=150, head=False)
    caption(im, ["莫也"])


def s242(im):
    d = ImageDraw.Draw(im, "RGBA")
    _yue(d, 372, 214, 36, 2.4, 205, 1)
    _yue(d, 372, 288, 36, 2.4, 205, 1)
    caption(im, ["重也"])


def s243(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 224), (340, 288), (416, 288), (416, 224), (340, 224)], w=2.2, head=False)
    ink(d, [(354, 246), (402, 246)], w=1.7, alpha=185, head=False)
    ink(d, [(354, 268), (402, 268)], w=1.7, alpha=185, head=False)
    ink(d, [(320, 256), (436, 256)], w=2.6, head=False)
    caption(im, ["穿物持之"])


def s244(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((358, 200), (334, 242), (358, 282)), w=2.4, head=False)
    ink(d, bez((406, 200), (430, 242), (406, 282)), w=2.4, head=False)
    ink(d, [(358, 200), (382, 190), (406, 200)], w=2.2, head=False)
    ink(d, [(382, 210), (382, 272)], w=1.8, alpha=170, head=False)
    caption(im, ["華未發"])


def s245(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((356, 204), (322, 244), (356, 288)), w=2.4, head=False)
    ink(d, bez((408, 204), (442, 244), (408, 288)), w=2.4, head=False)
    ink(d, [(356, 204), (382, 194), (408, 204)], w=2.2, head=False)
    ink(d, [(382, 216), (382, 250)], w=1.7, alpha=165, head=False)
    ink(d, bez((374, 264), (382, 272), (390, 264)), w=1.6, alpha=140, head=False)
    caption(im, ["艸木含苞"])


def s246(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 208), (434, 204)], w=2.5, head=False)
    for x, dx in ((352, -6), (382, 0), (412, 6)):
        ink(d, [(x, 206), (x + dx, 236)], w=1.8, alpha=185, head=False)
        ell(d, x + dx, 252, 14, 16, w=2.0, alpha=190)
    caption(im, ["實下垂"])


def s247(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x in (346, 382, 418):
        ink(d, [(x, 306), (x, 226)], w=2.3, head=False)
        ink(d, [(x, 288), (x - 12, 300)], w=1.7, alpha=172, head=False)
        ink(d, [(x, 288), (x + 12, 300)], w=1.7, alpha=172, head=False)
        ink(d, bez((x, 226), (x - 14, 208), (x - 30, 214)), w=2.0, alpha=195, head=False)
    ink(d, [(312, 196), (452, 196)], w=1.5, alpha=145, head=False)
    caption(im, ["禾麥吐穗上平"])


def s248(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 200), (382, 300)], w=2.6, head=False)
    ink(d, [(382, 214), (404, 194)], w=2.2, head=False)
    ink(d, [(382, 246), (358, 226)], w=2.2, head=False)
    ink(d, [(382, 300), (370, 314)], w=1.7, alpha=165, head=False)
    ink(d, [(382, 300), (394, 314)], w=1.7, alpha=165, head=False)
    caption(im, ["木芒也"])


def s249(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(360, 190), (360, 306)], w=2.6, head=False)
    ink(d, [(360, 214), (410, 214)], w=2.0, alpha=190, head=False)
    ink(d, [(360, 236), (392, 236)], w=1.8, alpha=175, head=False)
    ink(d, [(360, 306), (348, 318)], w=1.7, alpha=160, head=False)
    ink(d, [(360, 306), (372, 318)], w=1.7, alpha=160, head=False)
    caption(im, ["判木也"])


def s250(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(344, 232), (420, 232)], w=2.4, head=False)
    ink(d, [(346, 232), (342, 190)], w=2.2, head=False)
    ink(d, [(342, 190), (356, 186)], w=2.2, head=False)
    ink(d, [(418, 232), (422, 190)], w=2.2, head=False)
    ink(d, [(422, 190), (408, 186)], w=2.2, head=False)
    ink(d, bez((346, 234), (332, 266), (354, 290)), w=2.2, head=False)
    ink(d, bez((418, 234), (432, 266), (410, 290)), w=2.2, head=False)
    ink(d, [(350, 258), (414, 258)], w=1.6, alpha=180, head=False)
    ink(d, [(354, 290), (344, 322)], w=2.3, head=False)
    ink(d, [(384, 290), (384, 322)], w=2.3, head=False)
    ink(d, [(410, 290), (420, 322)], w=2.3, head=False)
    caption(im, ["三足兩耳"])


def s251(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(318, 178), (442, 178)], w=2.4, head=False)
    ink(d, [(318, 178), (330, 206)], w=2.0, alpha=185, head=False)
    ink(d, [(442, 178), (430, 206)], w=2.0, alpha=185, head=False)
    ink(d, [(380, 196), (380, 316)], w=2.8, head=False)
    for y in (230, 262, 292):
        ink(d, [(362, y), (398, y)], w=1.7, alpha=180, head=False)
    caption(im, ["肩也"])


def s252(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 176), (380, 318)], w=2.8, head=False)
    for i, y in enumerate((208, 238, 268, 296)):
        ink(d, [(352 + (i % 2) * 6, y), (406, y)], w=1.8 - (i % 2) * 0.3, alpha=190 - i * 12, head=False)
    caption(im, ["刻木錄錄"])


def s253(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 316), (380, 160)], w=2.8, head=False)
    ink(d, bez((380, 250), (344, 262), (322, 286)), w=2.0, alpha=185, head=False)
    ink(d, bez((380, 236), (416, 248), (438, 272)), w=2.0, alpha=185, head=False)
    for i, dy in enumerate((-8, 0, 8)):
        ink(d, bez((380 + dy, 162), (374 + dy, 196), (366 + dy, 226)), w=2.0, alpha=200 - i * 20, head=False)
    ink(d, [(380, 316), (364, 336)], w=1.7, alpha=160, head=False)
    ink(d, [(380, 316), (396, 336)], w=1.7, alpha=160, head=False)
    caption(im, ["嘉穀也"])


def s254(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x in (336, 424):
        ink(d, [(x, 306), (x, 176)], w=2.4, head=False)
        ink(d, bez((x, 252), (x - 26, 264), (x - 42, 284)), w=1.8, alpha=180, head=False)
        ink(d, bez((x, 240), (x + 26, 252), (x + 42, 272)), w=1.8, alpha=180, head=False)
        for dy in (-8, 0, 8):
            ink(d, bez((x + dy, 178), (x + dy - 4, 206), (x + dy - 10, 232)), w=1.8, alpha=195, head=False)
        ink(d, [(x, 306), (x - 12, 324)], w=1.5, alpha=158, head=False)
        ink(d, [(x, 306), (x + 12, 324)], w=1.5, alpha=158, head=False)
    caption(im, ["稀疏適"])


def s255(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 306), (380, 168)], w=2.6, head=False)
    ink(d, bez((380, 244), (348, 256), (330, 276)), w=1.9, alpha=182, head=False)
    ink(d, bez((380, 232), (412, 244), (430, 264)), w=1.9, alpha=182, head=False)
    for i, x in enumerate((356, 380, 404)):
        ink(d, bez((x, 170), (x - 6 + i * 6, 200), (x - 14 + i * 14, 218)), w=1.9, alpha=195 - i * 15, head=False)
    for x in (364, 380, 396):
        ink(d, [(x - 4, 292), (x + 4, 292)], w=1.5, alpha=150, head=False)
    caption(im, ["禾屬而黏"])


def s256(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i, x in enumerate((358, 380, 402)):
        ink(d, bez((x, 168), (x - 6 + i * 6, 196), (x - 12 + i * 12, 214)), w=1.9, alpha=195 - i * 15, head=False)
    ink(d, [(380, 168), (380, 224)], w=2.0, alpha=185, head=False)
    ink(d, [(346, 232), (346, 292), (414, 292), (414, 232), (346, 232)], w=2.2, head=False)
    ink(d, [(352, 262), (408, 262)], w=2.3, head=False)
    ink(d, [(380, 190), (380, 228)], w=1.9, alpha=180, head=False)
    caption(im, ["芳也"])


def s257(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(342, 246), (418, 246)], w=2.4, head=False)
    ink(d, [(380, 208), (380, 288)], w=2.4, head=False)
    for dx, dy in ((-24, -24), (24, -24), (-24, 24), (24, 24)):
        ink(d, bez((380 + dx, 246 + dy), (380 + dx * 0.72, 246 + dy * 0.72), (380 + dx * 0.5, 246 + dy * 0.5)), w=2.0, alpha=190, head=False)
    caption(im, ["粟實也"])


def s258(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(326, 244), (386, 244)], w=2.2, head=False)
    ink(d, [(356, 214), (356, 276)], w=2.2, head=False)
    for dx, dy in ((-14, -14), (14, -14), (-14, 14), (14, 14)):
        ink(d, bez((356 + dx, 244 + dy), (356 + dx * 0.7, 244 + dy * 0.7), (356 + dx * 0.45, 244 + dy * 0.45)), w=1.8, alpha=182, head=False)
    ink(d, [(432, 186), (432, 268)], w=2.4, head=False)
    ink(d, [(418, 268), (446, 268)], w=2.2, head=False)
    caption(im, ["一斛舂為八斗"])


def s259(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((344, 214), (330, 266), (356, 302)), w=2.3, head=False)
    ink(d, bez((416, 214), (430, 266), (404, 302)), w=2.3, head=False)
    ink(d, [(344, 214), (416, 214)], w=1.8, alpha=175, head=False)
    ell(d, 380, 258, 8, 8, w=1.8, alpha=180)
    caption(im, ["舂也"])


def s260(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(320, 268), (442, 268)], w=2.4, head=False)
    ink(d, [(348, 268), (348, 226), (412, 226), (412, 268)], w=2.2, head=False)
    ink(d, [(364, 246), (396, 258)], w=1.7, alpha=175, head=False)
    ink(d, [(396, 246), (364, 258)], w=1.7, alpha=175, head=False)
    caption(im, ["象地穿"])


def s261(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 182), (380, 250)], w=2.4, head=False)
    ink(d, bez((380, 250), (350, 296), (334, 318)), w=2.1, alpha=190, head=False)
    ink(d, bez((380, 250), (410, 296), (426, 318)), w=2.1, alpha=190, head=False)
    ink(d, [(334, 318), (324, 296)], w=1.6, alpha=165, head=False)
    ink(d, [(426, 318), (436, 296)], w=1.6, alpha=165, head=False)
    caption(im, ["分枲莖皮"])


def s262(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x, sgn in ((352, -1), (408, 1)):
        ink(d, [(x, 306), (x, 180)], w=1.9, alpha=195, head=False)
        ink(d, bez((x, 246), (x + sgn * 20, 258), (x + sgn * 32, 278)), w=1.5, alpha=170, head=False)
        ink(d, bez((x, 232), (x + sgn * 20, 244), (x + sgn * 32, 262)), w=1.5, alpha=170, head=False)
        ink(d, [(x, 306), (x - 10, 322)], w=1.4, alpha=155, head=False)
        ink(d, [(x, 306), (x + 10, 322)], w=1.4, alpha=155, head=False)
    caption(im, ["微纖為功"])


def s263(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(320, 190), (442, 190)], w=2.4, head=False)
    ink(d, [(322, 192), (306, 216)], w=2.0, alpha=180, head=False)
    ink(d, [(396, 172), (404, 190)], w=1.8, alpha=175, head=False)
    for x, sgn in ((356, -1), (406, 1)):
        ink(d, [(x, 306), (x, 216)], w=1.9, alpha=190, head=False)
        ink(d, bez((x, 262), (x + sgn * 16, 274), (x + sgn * 26, 292)), w=1.5, alpha=168, head=False)
        ink(d, bez((x, 250), (x + sgn * 16, 262), (x + sgn * 26, 280)), w=1.5, alpha=168, head=False)
    caption(im, ["在屋下"])


def s264(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((322, 240), (380, 268), (438, 240)), w=2.3, head=False)
    ink(d, bez((322, 240), (380, 214), (438, 240)), w=2.3, head=False)
    for x in (360, 400):
        ell(d, x, 241, 11, 10, w=1.8, alpha=185)
    ink(d, [(322, 240), (306, 214)], w=1.6, alpha=160, head=False)
    caption(im, ["豆也"])


def s265(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 262), (424, 262)], w=2.2, head=False)
    ink(d, bez((372, 266), (360, 300), (346, 330)), w=1.8, alpha=172, head=False)
    ink(d, bez((388, 266), (400, 300), (414, 330)), w=1.8, alpha=172, head=False)
    ink(d, bez((362, 258), (346, 226), (330, 198)), w=2.1, alpha=198, head=False)
    ink(d, bez((398, 258), (414, 226), (430, 198)), w=2.1, alpha=198, head=False)
    ink(d, [(346, 330), (338, 312)], w=1.5, alpha=160, head=False)
    ink(d, [(414, 330), (422, 312)], w=1.5, alpha=160, head=False)
    caption(im, ["初生之題"])


def s266(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(320, 300), (440, 300)], w=2.3, head=False)
    for bx in (346, 380, 414):
        for dx in (-9, 0, 9):
            ink(d, bez((bx + dx, 298), (bx + dx * 1.2, 246), (bx + dx * 1.5, 196)), w=1.7, alpha=190, head=False)
    caption(im, ["一種而久"])


def s267(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((318, 194), (368, 210), (414, 196)), w=2.2, head=False)
    ink(d, [(414, 196), (418, 214)], w=1.6, alpha=170, head=False)
    ink(d, bez((418, 216), (386, 250), (392, 300)), w=2.3, head=False)
    ink(d, bez((420, 216), (452, 254), (444, 300)), w=2.3, head=False)
    ink(d, bez((392, 300), (418, 316), (444, 300)), w=2.1, alpha=195, head=False)
    for x, dy in ((404, 250), (418, 246), (432, 250)):
        ink(d, bez((x, dy), (x - 2, dy + 24), (x, dy + 46)), w=1.5, alpha=158, head=False)
    caption(im, ["㼌也"])


def s268(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((300, 214), (344, 226), (380, 206)), w=2.2, head=False)
    ink(d, bez((380, 208), (394, 226), (392, 246)), w=2.0, alpha=185, head=False)
    ell(d, 392, 222, 15, 19, w=2.0, alpha=192)
    ink(d, [(383, 244), (401, 244)], w=1.6, alpha=175, head=False)
    ink(d, bez((380, 244), (356, 272), (352, 306)), w=2.4, head=False)
    ink(d, bez((404, 244), (428, 272), (432, 306)), w=2.4, head=False)
    ink(d, bez((352, 302), (388, 336), (432, 302)), w=2.3, alpha=198, head=False)
    for x in (378, 392, 406):
        ink(d, bez((x, 272), (x - 3, 300), (x, 322)), w=1.2, alpha=145, head=False)
    caption(im, ["匏也"])


def s269(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 176), (386, 192)], w=2.2, head=False)
    ink(d, [(320, 208), (446, 208)], w=2.6, head=False)
    ink(d, bez((321, 212), (308, 258), (298, 296)), w=2.2, head=False)
    ink(d, bez((445, 212), (458, 258), (468, 296)), w=2.2, head=False)
    ink(d, [(298, 296), (308, 286)], w=1.7, alpha=170, head=False)
    ink(d, [(468, 296), (458, 286)], w=1.7, alpha=170, head=False)
    caption(im, ["交覆深屋"])


def s270(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 168), (386, 184)], w=2.2, head=False)
    ink(d, [(322, 200), (444, 200)], w=2.4, head=False)
    ink(d, bez((323, 204), (312, 244), (304, 276)), w=2.1, head=False)
    ink(d, bez((443, 204), (454, 244), (462, 276)), w=2.1, head=False)
    ink(d, [(340, 224), (340, 316), (390, 316), (390, 224), (340, 224)], w=2.0, head=False)
    ink(d, [(396, 224), (396, 316), (446, 316), (446, 224), (396, 224)], w=2.0, head=False)
    caption(im, ["室也"])


def s271(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(356, 196), (356, 262), (416, 262), (416, 196), (356, 196)], w=2.3, head=False)
    ink(d, [(356, 262), (356, 330), (416, 330), (416, 262)], w=2.3, head=False)
    ink(d, [(368, 228), (404, 228)], w=1.5, alpha=160, head=False)
    ink(d, [(368, 296), (404, 296)], w=1.5, alpha=160, head=False)
    ink(d, [(386, 266), (386, 286)], w=1.6, alpha=175, head=False)
    caption(im, ["脊骨也"])


def s272(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 168), (386, 184)], w=2.2, head=False)
    ink(d, [(324, 200), (442, 200)], w=2.4, head=False)
    ink(d, bez((325, 204), (314, 244), (306, 278)), w=2.1, head=False)
    ink(d, bez((441, 204), (452, 244), (460, 278)), w=2.1, head=False)
    ink(d, bez((383, 216), (368, 268), (358, 314)), w=2.2, alpha=196, head=False)
    ink(d, bez((383, 216), (398, 268), (408, 314)), w=2.2, alpha=196, head=False)
    caption(im, ["土室也"])


def s273(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 174), (386, 190)], w=2.2, head=False)
    ink(d, [(318, 206), (446, 206)], w=2.4, head=False)
    ink(d, bez((318, 210), (332, 250), (342, 280)), w=2.1, head=False)
    ink(d, bez((446, 210), (432, 250), (422, 280)), w=2.1, head=False)
    ink(d, [(340, 306), (446, 306)], w=2.2, head=False)
    ink(d, bez((410, 306), (394, 302), (384, 296)), w=2.1, alpha=195, head=False)
    ink(d, bez((384, 296), (376, 292), (370, 288)), w=1.9, alpha=185, head=False)
    ell(d, 366, 284, 9, 9, w=1.8, alpha=185)
    caption(im, ["寐而有覺"])


def s274(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(324, 286), (446, 286)], w=2.3, head=False)
    ink(d, bez((346, 286), (382, 236), (416, 196)), w=2.3, alpha=198, head=False)
    ink(d, [(428, 218), (434, 206)], w=2.0, alpha=185, head=False)
    caption(im, ["倚也"])


def s275(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(326, 226), (444, 226)], w=2.6, head=False)
    ink(d, [(326, 226), (326, 262)], w=2.4, head=False)
    ink(d, [(444, 226), (444, 262)], w=2.4, head=False)
    caption(im, ["覆也"])


def s276(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 210), (440, 210)], w=2.5, head=False)
    ink(d, [(330, 210), (330, 300)], w=2.3, head=False)
    ink(d, [(440, 210), (440, 300)], w=2.3, head=False)
    ink(d, [(352, 252), (418, 252)], w=2.0, alpha=180, head=False)
    caption(im, ["重覆也"])


def s277(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(334, 206), (436, 206)], w=2.5, head=False)
    ink(d, [(334, 206), (334, 300)], w=2.3, head=False)
    ink(d, [(436, 206), (436, 300)], w=2.3, head=False)
    for y in (240, 268):
        ink(d, [(354, y), (416, y)], w=1.8, alpha=178, head=False)
    caption(im, ["頭衣"])


def s278(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 202), (440, 202)], w=2.4, head=False)
    ink(d, [(330, 202), (330, 268)], w=2.2, head=False)
    ink(d, [(440, 202), (440, 268)], w=2.2, head=False)
    for x in (372, 400):
        ell(d, x, 292, 8, 8, w=1.7, alpha=185)
        ink(d, bez((x, 302), (x + 1, 318), (x, 330)), w=1.8, alpha=185, head=False)
        ink(d, bez((x, 330), (x - 6, 344), (x - 8, 352)), w=1.6, alpha=165, head=False)
        ink(d, bez((x, 330), (x + 6, 344), (x + 8, 352)), w=1.6, alpha=165, head=False)
    caption(im, ["再也"])


def s279(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 198), (438, 198)], w=2.4, head=False)
    ink(d, [(330, 198), (330, 246)], w=2.1, head=False)
    ink(d, [(438, 198), (438, 246)], w=2.1, head=False)
    ink(d, [(334, 286), (434, 286)], w=1.4, alpha=160, head=False)
    for k in range(4):
        x = 338 + k * 32
        ink(d, [(x, 248), (x + 26, 320)], w=1.6, alpha=180, head=False)
        ink(d, [(x + 26, 248), (x, 320)], w=1.6, alpha=180, head=False)
    caption(im, ["結繩以漁"])


def s280(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 190), (424, 190)], w=2.4, head=False)
    ink(d, [(340, 190), (340, 216)], w=2.2, head=False)
    ink(d, [(424, 190), (424, 216)], w=2.2, head=False)
    ink(d, [(340, 300), (424, 300)], w=2.4, head=False)
    ink(d, [(340, 300), (340, 274)], w=2.2, head=False)
    ink(d, [(424, 300), (424, 274)], w=2.2, head=False)
    caption(im, ["上下覆之"])


def s281(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(334, 202), (438, 202)], w=2.5, head=False)
    ink(d, [(334, 202), (334, 292)], w=2.3, head=False)
    ink(d, [(438, 202), (438, 292)], w=2.3, head=False)
    ink(d, [(386, 206), (386, 330)], w=2.2, alpha=195, head=False)
    caption(im, ["佩也"])


def s282(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 204), (440, 204)], w=2.4, head=False)
    ink(d, bez((352, 208), (342, 266), (338, 318)), w=2.1, alpha=190, head=False)
    ink(d, bez((418, 208), (428, 266), (432, 318)), w=2.1, alpha=190, head=False)
    ink(d, [(338, 318), (432, 318)], w=2.0, alpha=185, head=False)
    caption(im, ["蔽前而已"])


def s283(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(382, 142), (392, 166)], w=2.2, head=False)
    ink(d, [(356, 172), (356, 216), (414, 216), (414, 172), (356, 172)], w=2.1, head=False)
    ink(d, [(364, 194), (406, 194)], w=1.6, alpha=172, head=False)
    ink(d, [(352, 236), (352, 322), (416, 322), (416, 236), (352, 236)], w=2.2, head=False)
    ink(d, [(384, 240), (384, 318)], w=1.9, alpha=188, head=False)
    caption(im, ["繒也"])


def s284(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((356, 168), (382, 194), (404, 206)), w=2.3, alpha=196, head=False)
    ink(d, [(352, 234), (418, 234)], w=2.4, head=False)
    ink(d, [(340, 280), (430, 280)], w=2.4, head=False)
    caption(im, ["西方色"])


def _pl(d, x, y, sc=1.0, face=1):
    """简笔人：一撇一捺，face=-1 则左右相反。"""
    ink(d, [(x + 8 * sc * face, y - 92 * sc), (x - 26 * sc * face, y + 10 * sc)], w=2.4, head=False)
    ink(d, [(x + 6 * sc * face, y - 58 * sc), (x + 32 * sc * face, y + 10 * sc)], w=2.2, alpha=196, head=False)


def _human(d, x, y, sc=1.0, face=1):
    ell(d, x, y - 32 * sc, 8.5 * sc, 9.5 * sc, w=1.6, alpha=188)
    ink(d, [(x, y - 22 * sc), (x, y + 10 * sc)], w=1.9, head=False)
    ink(d, [(x, y - 14 * sc), (x + 12 * sc * face, y - 2 * sc)], w=1.6, alpha=178, head=False)
    ink(d, [(x, y - 14 * sc), (x - 12 * sc * face, y - 2 * sc)], w=1.6, alpha=178, head=False)
    ink(d, [(x, y + 10 * sc), (x + 8 * sc * face, y + 26 * sc)], w=1.6, alpha=176, head=False)
    ink(d, [(x, y + 10 * sc), (x - 8 * sc * face, y + 26 * sc)], w=1.6, alpha=176, head=False)


def s285(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(348, 198), (412, 198)], w=2.3, head=False)
    ink(d, bez((348, 200), (338, 262), (334, 320)), w=2.2, head=False)
    ink(d, bez((412, 200), (422, 262), (426, 320)), w=2.2, head=False)
    ink(d, [(334, 320), (426, 320)], w=2.2, alpha=190, head=False)
    for i, y in enumerate((236, 272)):
        ink(d, bez((378, y), (374, y + 40), (380, y + 62)), w=2.0, alpha=170 + i * 10, head=False)
    ink(d, [(334, 258), (348, 258)], w=1.5, alpha=150, head=False)
    ink(d, [(412, 286), (426, 286)], w=1.5, alpha=150, head=False)
    caption(im, ["敗衣也"])


def s286(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(316, 296), (450, 296), (450, 340), (316, 340), (316, 296)], w=2.0, alpha=190, head=False)
    for x in (348, 384, 420):
        ink(d, [(x - 6, 304), (x - 16, 334)], w=1.8, alpha=180, head=False)
        ink(d, [(x - 6, 304), (x + 6, 334)], w=1.8, alpha=174, head=False)
    ink(d, bez((420, 250), (410, 222), (398, 196)), w=2.4, alpha=196, head=False)
    ink(d, [(398, 196), (412, 186), (410, 200)], w=1.6, alpha=186, head=False)
    ink(d, bez((398, 198), (416, 264), (430, 292)), w=1.6, alpha=176, head=False)
    caption(im, ["箴縷所紩"])


def s287(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(404, 200), (352, 306)], w=2.6, head=False)
    ink(d, [(392, 250), (438, 330)], w=2.3, alpha=196, head=False)
    caption(im, ["象臂脛之形"])


def s288(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 300), (436, 194)], w=2.6, head=False)
    ink(d, [(396, 250), (350, 170)], w=2.3, alpha=196, head=False)
    ell(d, 346, 160, 7, 8, w=1.6, alpha=180)
    caption(im, ["變也"])


def s289(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x, f in ((346, 1), (412, -1)):
        ink(d, [(x + 8 * f, 206), (x - 24 * f, 308)], w=2.4, head=False)
        ink(d, [(x + 6 * f, 250), (x + 28 * f, 308)], w=2.1, alpha=194, head=False)
    caption(im, ["相與比敘"])


def s290(im):
    d = ImageDraw.Draw(im, "RGBA")
    _human(d, 356, 316, 0.86, 1)
    _human(d, 404, 312, 0.86, 1)
    caption(im, ["相聽也"])


def s291(im):
    d = ImageDraw.Draw(im, "RGBA")
    _human(d, 372, 316, 0.86, 1)
    _human(d, 396, 316, 0.86, -1)
    caption(im, ["密也"])


def s292(im):
    d = ImageDraw.Draw(im, "RGBA")
    _human(d, 372, 316, 0.86, -1)
    _human(d, 396, 316, 0.86, 1)
    caption(im, ["乖也"])


def s293(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(322, 316), (438, 316)], w=1.6, alpha=150, head=False)
    ink(d, bez((322, 316), (348, 244), (378, 262)), w=2.3, head=False)
    ink(d, bez((438, 316), (412, 244), (382, 262)), w=2.3, head=False)
    ink(d, bez((378, 262), (380, 274), (382, 262)), w=1.4, alpha=140, head=False)
    caption(im, ["土之高也"])


def s294(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x in (348, 380, 412):
        _human(d, x, 316, 0.78, 1)
    caption(im, ["眾立也"])


def s295(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 320), (434, 320)], w=1.8, alpha=150, head=False)
    ink(d, bez((382, 320), (380, 256), (382, 196)), w=2.4, head=False)
    ink(d, [(382, 196), (394, 210)], w=1.6, alpha=165, head=False)
    caption(im, ["挺生"])


def s296(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(344, 190), (420, 190)], w=2.2, head=False)
    ink(d, [(344, 330), (420, 330)], w=2.2, head=False)
    ink(d, [(354, 216), (410, 216), (410, 260), (354, 260), (354, 216)], w=1.9, alpha=185, head=False)
    ink(d, [(354, 274), (410, 274), (410, 310), (354, 310), (354, 274)], w=1.9, alpha=185, head=False)
    caption(im, ["厚也"])


def s297(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(314, 324), (452, 324)], w=2.0, head=False)
    ink(d, bez((322, 324), (360, 268), (408, 268)), w=2.4, alpha=196, head=False)
    ink(d, bez((408, 268), (424, 278), (434, 292)), w=2.1, alpha=184, head=False)
    ell(d, 440, 304, 12, 11, w=1.7, alpha=184)
    ink(d, [(440, 314), (440, 324)], w=1.5, alpha=160, head=False)
    ink(d, [(380, 268), (380, 290)], w=1.5, alpha=152, head=False)
    ink(d, [(360, 292), (352, 324)], w=1.6, alpha=170, head=False)
    ink(d, [(398, 272), (420, 300)], w=1.6, alpha=168, head=False)
    caption(im, ["取其伏也"])


def s298(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(354, 208), (414, 208)], w=2.0, head=False)
    ink(d, [(354, 208), (354, 288), (414, 288), (414, 208)], w=2.0, head=False)
    ink(d, [(356, 250), (412, 250)], w=1.5, alpha=160, head=False)
    ink(d, [(366, 288), (366, 322)], w=1.6, alpha=165, head=False)
    ink(d, [(402, 288), (402, 322)], w=1.6, alpha=165, head=False)
    ink(d, [(354, 208), (342, 192)], w=1.6, alpha=170, head=False)
    caption(im, ["躳也"])


def s299(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(352, 208), (412, 208)], w=2.0, head=False)
    ink(d, [(352, 208), (352, 288), (412, 288), (412, 208)], w=2.0, head=False)
    ink(d, [(354, 250), (410, 250)], w=1.5, alpha=160, head=False)
    ink(d, [(412, 208), (424, 192)], w=1.6, alpha=170, head=False)
    ink(d, [(362, 288), (356, 320)], w=1.6, alpha=165, head=False)
    ink(d, [(398, 288), (406, 322)], w=1.6, alpha=165, head=False)
    caption(im, ["從反身"])


def s300(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(356, 194), (408, 194)], w=2.2, head=False)
    ink(d, bez((356, 196), (338, 262), (334, 306)), w=2.1, head=False)
    ink(d, bez((408, 196), (426, 262), (430, 306)), w=2.1, head=False)
    ink(d, [(334, 306), (430, 306)], w=2.1, alpha=188, head=False)
    ink(d, [(382, 200), (382, 306)], w=1.5, alpha=160, head=False)
    for x in (366, 400):
        _human(d, x, 306, 0.68, 1)
    caption(im, ["依也"])


def s301(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(356, 196), (408, 196)], w=2.2, head=False)
    ink(d, bez((356, 198), (338, 262), (334, 312)), w=2.1, head=False)
    ink(d, bez((408, 198), (426, 262), (430, 312)), w=2.1, head=False)
    ink(d, [(334, 312), (430, 312)], w=2.1, alpha=188, head=False)
    for i in range(6):
        for j in range(4):
            x = 348 + i * 14
            y = 214 + j * 26
            ln = 8 + (i + j) % 3 * 4
            ink(d, [(x, y), (x + (i % 2) * 2 - 1, y + ln)], w=1.2, alpha=148, head=False)
    caption(im, ["皮衣也"])


def s302(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 386, 174, 12, 13, w=1.7, alpha=186)
    ink(d, bez((386, 188), (396, 240), (392, 300)), w=2.3, alpha=196, head=False)
    ink(d, [(392, 300), (390, 332)], w=1.8, alpha=176, head=False)
    ink(d, [(392, 300), (408, 330)], w=1.8, alpha=176, head=False)
    ink(d, bez((386, 210), (366, 232), (348, 246)), w=1.9, alpha=180, head=False)
    ink(d, bez((390, 214), (404, 250), (412, 284)), w=1.8, alpha=174, head=False)
    ink(d, [(336, 240), (340, 332)], w=1.9, alpha=182, head=False)
    ink(d, [(330, 332), (438, 332)], w=1.6, alpha=145, head=False)
    for x in (378, 388):
        ink(d, [(x, 192), (x - 2, 212)], w=1.1, alpha=146, head=False)
    caption(im, ["須髮變白"])


def s303(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(3):
        y = 250 + i * 24
        ink(d, bez((316 + i * 22, y + 40), (368 + i * 22, y + 8), (404 + i * 22, y - 12)), w=2.2, alpha=188, head=False)
        ink(d, bez((404 + i * 22, y - 12), (416 + i * 22, y - 20), (410 + i * 22, y - 32)), w=2.0, alpha=180, head=False)
    caption(im, ["眉髮之屬"])


def s304(im):
    d = ImageDraw.Draw(im, "RGBA")
    for j in range(3):
        for i in range(3):
            x = 342 + j * 26
            y = 220 + i * 22
            ink(d, bez((x, y), (x + 30, y - 14), (x + 52, y - 26)), w=1.9, alpha=180, head=False)
            ink(d, bez((x + 52, y - 26), (x + 60, y - 34), (x + 55, y - 39)), w=1.6, alpha=172, head=False)
    caption(im, ["獸細毛"])


def s305(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(320, 310), (446, 310)], w=2.1, head=False)
    ink(d, bez((336, 310), (368, 272), (410, 266)), w=2.2, head=False)
    ell(d, 420, 268, 11, 9, w=1.6, alpha=182)
    ink(d, bez((348, 310), (356, 290), (372, 282)), w=1.7, alpha=168, head=False)
    caption(im, ["陳也"])


def s306(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(316, 262), (438, 262)], w=2.2, head=False)
    ink(d, [(316, 262), (316, 300), (444, 300), (444, 262)], w=1.8, alpha=188, head=False)
    for i, x in enumerate((340, 366, 394, 424)):
        ink(d, [(x, 262), (x, 300)], w=1.5, alpha=165 - i * 4, head=False)
    caption(im, ["十寸也"])


def s307(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(318, 248), (400, 248)], w=2.1, head=False)
    ink(d, [(318, 248), (304, 308)], w=2.0, alpha=182, head=False)
    for i in range(5):
        y0 = 252 + i * 8
        ink(d, bez((400, y0), (418, y0 + 26), (428, y0 + 44)), w=1.7, alpha=170 + i, head=False)
    caption(im, ["到毛在尸後"])


def s308(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((324, 318), (382, 326), (438, 318)), w=2.3, head=False)
    ink(d, [(324, 318), (320, 292)], w=1.9, alpha=184, head=False)
    ink(d, bez((438, 318), (446, 306), (442, 296)), w=2.0, alpha=184, head=False)
    ink(d, bez((320, 292), (372, 282), (430, 292)), w=2.0, alpha=186, head=False)
    ink(d, [(384, 292), (384, 288), (384, 318)], w=1.5, alpha=160, head=False)
    caption(im, ["足所依"])


def s309(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((316, 312), (382, 322), (450, 312)), w=2.4, head=False)
    ink(d, bez((316, 312), (312, 284), (300, 272)), w=2.2, head=False)
    ink(d, bez((450, 312), (454, 284), (466, 272)), w=2.2, head=False)
    ink(d, [(352, 314), (352, 292)], w=1.5, alpha=158, head=False)
    ink(d, [(412, 315), (412, 292)], w=1.5, alpha=158, head=False)
    ink(d, bez((340, 296), (382, 302), (424, 296)), w=1.4, alpha=150, head=False)
    caption(im, ["刳木為舟"])


def s310(im):
    d = ImageDraw.Draw(im, "RGBA")
    for dy in (0, 44):
        ink(d, bez((322, 274 + dy), (382, 282 + dy), (442, 274 + dy)), w=2.1, alpha=190, head=False)
        ink(d, bez((322, 274 + dy), (318, 254 + dy), (308, 244 + dy)), w=1.9, alpha=182, head=False)
        ink(d, bez((442, 274 + dy), (446, 254 + dy), (456, 244 + dy)), w=1.9, alpha=182, head=False)
    ink(d, [(340, 274), (340, 318)], w=1.4, alpha=156, head=False)
    ink(d, [(400, 274), (400, 318)], w=1.4, alpha=156, head=False)
    caption(im, ["併船也"])


def s311(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((386, 202), (356, 258), (340, 314)), w=2.5, head=False)
    ink(d, [(402, 206), (402, 314)], w=2.3, head=False)
    ink(d, bez((402, 206), (408, 196), (416, 204)), w=2.1, alpha=190, head=False)
    caption(im, ["在人下故詰屈"])


def s312(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(348, 196), (348, 240), (404, 240), (404, 196), (348, 196)], w=2.0, head=False)
    ink(d, bez((366, 250), (352, 300), (350, 330)), w=2.2, head=False)
    ink(d, [(396, 330), (396, 252)], w=2.1, head=False)
    ink(d, bez((396, 254), (408, 244), (418, 254)), w=1.8, alpha=186, head=False)
    caption(im, ["長也"])


def s313(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 372, 262, 20, 16, w=1.9, alpha=186)
    ink(d, [(372, 278), (372, 318)], w=1.8, alpha=176, head=False)
    ink(d, bez((338, 246), (386, 216), (432, 196)), w=2.3, alpha=194, head=False)
    ink(d, [(432, 196), (440, 190)], w=1.7, alpha=180, head=False)
    caption(im, ["首笄也"])


def s314(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 196), (330, 246), (414, 246), (414, 196), (330, 196)], w=2.0, head=False)
    ink(d, [(336, 220), (408, 220)], w=1.6, alpha=162, head=False)
    ink(d, bez((348, 258), (334, 306), (332, 334)), w=2.1, head=False)
    ink(d, [(390, 334), (390, 260)], w=2.0, head=False)
    caption(im, ["頌儀也"])


def s315(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 208), (330, 300), (376, 300)], w=2.0, alpha=188, head=False)
    ink(d, [(330, 208), (376, 208)], w=1.9, alpha=188, head=False)
    ink(d, [(434, 208), (434, 300), (388, 300)], w=2.0, alpha=188, head=False)
    ink(d, [(434, 208), (388, 208)], w=1.9, alpha=188, head=False)
    ink(d, bez((378, 216), (362, 264), (360, 300)), w=2.1, alpha=180, head=False)
    ink(d, [(398, 300), (398, 216)], w=2.0, alpha=180, head=False)
    ink(d, bez((398, 218), (410, 208), (418, 218)), w=1.7, alpha=170, head=False)
    caption(im, ["廱蔽"])


def s316(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((366, 194), (354, 232), (352, 262)), w=2.1, head=False)
    ink(d, [(390, 262), (390, 198)], w=2.0, head=False)
    ink(d, bez((390, 200), (400, 194), (408, 202)), w=1.7, alpha=184, head=False)
    ink(d, [(348, 296), (420, 296)], w=2.0, alpha=182, head=False)
    ink(d, bez((382, 272), (378, 300), (352, 320)), w=1.9, alpha=172, head=False)
    ink(d, bez((384, 272), (410, 300), (430, 318)), w=1.9, alpha=172, head=False)
    caption(im, ["前進也"])


def s317(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((356, 264), (344, 302), (342, 332)), w=2.1, head=False)
    ink(d, [(388, 332), (388, 266)], w=2.0, head=False)
    ink(d, [(388, 266), (388, 184)], w=2.1, head=False)
    ink(d, bez((388, 186), (394, 206), (400, 224)), w=1.9, alpha=182, head=False)
    ink(d, bez((380, 190), (372, 210), (366, 226)), w=1.9, alpha=182, head=False)
    caption(im, ["無髮也"])


def s318(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((360, 236), (348, 290), (346, 330)), w=2.2, head=False)
    ink(d, [(396, 330), (396, 240)], w=2.1, head=False)
    ink(d, [(340, 190), (340, 232), (416, 232), (416, 190), (340, 190)], w=2.0, head=False)
    ink(d, [(346, 210), (410, 210)], w=1.6, alpha=164, head=False)
    caption(im, ["視也"])


def s319(im):
    d = ImageDraw.Draw(im, "RGBA")
    for dx in (-34, 34):
        ink(d, [(382 + dx - 28, 244), (382 + dx - 28, 296), (382 + dx + 28, 296), (382 + dx + 28, 244), (382 + dx - 28, 244)], w=2.0, head=False)
        ink(d, [(382 + dx - 18, 270), (382 + dx + 18, 270)], w=1.6, alpha=168, head=False)
    caption(im, ["竝視也"])


def s320(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((366, 322), (352, 274), (350, 240)), w=2.2, head=False)
    ink(d, [(398, 322), (398, 242)], w=2.1, head=False)
    ink(d, bez((350, 240), (374, 226), (398, 242)), w=2.1, alpha=190, head=False)
    ink(d, bez((372, 222), (362, 200), (352, 186)), w=1.7, alpha=176, head=False)
    ink(d, bez((380, 220), (386, 200), (392, 184)), w=1.7, alpha=176, head=False)
    caption(im, ["張口氣悟"])


def s321(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(266, 264), (266, 308), (310, 308), (310, 264)], w=1.9, alpha=186, head=False)
    ink(d, bez((266, 264), (288, 254), (310, 264)), w=1.7, alpha=176, head=False)
    ink(d, bez((316, 282), (332, 268), (348, 256)), w=1.6, alpha=164, head=False)
    ink(d, bez((372, 322), (362, 282), (366, 248)), w=2.1, head=False)
    ink(d, [(414, 322), (414, 248)], w=2.0, head=False)
    ink(d, bez((366, 248), (390, 236), (414, 248)), w=2.0, alpha=190, head=False)
    caption(im, ["歠也"])


def s322(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((334, 232), (382, 254), (434, 232)), w=2.2, alpha=190, head=False)
    ink(d, bez((382, 252), (382, 288), (382, 316)), w=1.8, alpha=174, head=False)
    ell(d, 382, 324, 4, 5, w=1.5, alpha=170)
    caption(im, ["慕欲口液"])


def s323(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((366, 176), (352, 214), (350, 248)), w=2.1, alpha=192, head=False)
    ink(d, [(398, 174), (398, 246)], w=2.0, alpha=192, head=False)
    ink(d, bez((350, 248), (374, 262), (398, 246)), w=2.0, alpha=186, head=False)
    ink(d, bez((374, 264), (366, 294), (362, 318)), w=1.8, alpha=172, head=False)
    ink(d, bez((384, 264), (392, 294), (400, 318)), w=1.8, alpha=172, head=False)
    caption(im, ["從反欠"])


def s324(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 206), (416, 206)], w=2.1, head=False)
    ink(d, [(340, 206), (340, 258), (416, 258), (416, 206)], w=2.0, alpha=190, head=False)
    ink(d, [(348, 234), (408, 234)], w=1.5, alpha=160, head=False)
    ink(d, bez((360, 266), (348, 306), (346, 330)), w=2.1, head=False)
    ink(d, [(392, 330), (392, 266)], w=2.0, head=False)
    caption(im, ["頭也"])


def s325(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 204), (424, 204)], w=2.2, head=False)
    ink(d, [(336, 204), (336, 318), (424, 318), (424, 204)], w=2.1, alpha=192, head=False)
    caption(im, ["頭也"])


def s326(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(344, 200), (408, 200)], w=2.0, head=False)
    ink(d, [(344, 200), (344, 268), (408, 268), (408, 200)], w=1.8, alpha=180, head=False)
    ink(d, [(322, 226), (322, 306), (430, 306), (430, 226), (322, 226)], w=2.0, head=False)
    ink(d, [(332, 262), (420, 262)], w=1.5, alpha=162, head=False)
    caption(im, ["顏前也"])


def s327(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(342, 250), (414, 250), (414, 292), (342, 292), (342, 250)], w=2.0, head=False)
    ink(d, [(348, 268), (408, 268)], w=1.6, alpha=168, head=False)
    ink(d, [(316, 214), (440, 214)], w=2.4, head=False)
    ink(d, [(316, 214), (316, 246)], w=2.2, alpha=186, head=False)
    ink(d, [(440, 214), (440, 246)], w=2.2, alpha=186, head=False)
    caption(im, ["不見也"])


def s328(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(346, 226), (414, 226)], w=2.1, head=False)
    ink(d, [(346, 226), (346, 318), (414, 318), (414, 226)], w=2.0, alpha=192, head=False)
    for dx in (-30, 0, 30):
        ink(d, bez((380 + dx, 222), (386 + dx + 6, 196), (380 + dx + 14, 174)), w=1.8, alpha=176, head=False)
    caption(im, ["巛象髪"])


def s329(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(346, 210), (414, 210)], w=2.1, head=False)
    ink(d, [(346, 210), (346, 300), (414, 300), (414, 210)], w=2.0, alpha=192, head=False)
    for dx in (-26, 0, 26):
        ink(d, bez((380 + dx, 302), (376 + dx, 322), (380 + dx, 340)), w=1.8, alpha=176, head=False)
    caption(im, ["到首也"])


def s330(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(356, 208), (404, 208)], w=2.1, head=False)
    ink(d, [(356, 208), (356, 300), (404, 300), (404, 208)], w=2.0, alpha=190, head=False)
    for dx, s in ((-1, 0), (1, 0)):
        for i in range(3):
            y = 232 + i * 22
            x = 356 if dx < 0 else 404
            ink(d, bez((x, y), (x + dx * 22, y + 8), (x + dx * 32, y - 2)), w=1.6, alpha=170, head=False)
    caption(im, ["面毛也"])


def s331(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(3):
        y = 232 + i * 30
        ink(d, bez((338, y + 38), (386, y + 6), (436, y - 18)), w=2.1, alpha=180 + i * 4, head=False)
    caption(im, ["毛飾畫文"])


def s332(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(3):
        y = 234 + i * 28
        ink(d, bez((318, y + 34), (350, y + 10), (382, y - 8)), w=1.9, alpha=174, head=False)
    ink(d, [(400, 306), (446, 206)], w=2.1, alpha=190, head=False)
    ink(d, [(446, 306), (400, 206)], w=2.1, alpha=190, head=False)
    caption(im, ["㦽也"])


def s333(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(350, 300), (412, 210)], w=2.3, head=False)
    ink(d, [(412, 300), (350, 210)], w=2.3, head=False)
    caption(im, ["錯畫"])


def s334(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(322, 272), (444, 272)], w=2.3, head=False)
    ink(d, [(322, 272), (310, 302)], w=1.8, alpha=176, head=False)
    for i in range(3):
        y = 262 + i * 16
        ink(d, bez((398, y), (426, y - 6), (456, y - 14)), w=1.9, alpha=172, head=False)
    caption(im, ["長髮猋猋"])


def s335(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 208), (438, 208)], w=2.1, head=False)
    ink(d, [(330, 208), (326, 262)], w=2.0, alpha=186, head=False)
    ink(d, [(356, 236), (398, 236), (398, 274), (356, 274), (356, 236)], w=1.9, alpha=184, head=False)
    ink(d, bez((366, 290), (354, 320), (352, 340)), w=1.9, alpha=172, head=False)
    ink(d, [(392, 340), (392, 292)], w=1.7, alpha=168, head=False)
    caption(im, ["繼體君"])


def _ji(d, x, y, s=1.0, a=190, flip=1):
    """卩：屈膝之人——一竖而下折，一横承之。"""
    ink(d, [(x, y), (x, y + 44 * s)], w=2.0, alpha=a, head=False)
    ink(d, bez((x, y + 44 * s), (x + flip * 26 * s, y + 50 * s), (x + flip * 34 * s, y + 40 * s)), w=2.0, alpha=a, head=False)


def s336(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(322, 214), (438, 214)], w=2.2, head=False)
    ink(d, [(322, 214), (322, 246)], w=2.0, alpha=186, head=False)
    ink(d, [(352, 236), (398, 236)], w=1.9, alpha=182, head=False)
    ink(d, bez((362, 262), (348, 310), (346, 344)), w=2.0, alpha=176, head=False)
    ink(d, [(394, 344), (394, 264)], w=1.9, alpha=176, head=False)
    caption(im, ["臣司事於外"])


def s337(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((330, 200), (378, 186), (426, 200)), w=2.0, head=False)
    ink(d, bez((330, 200), (322, 268), (378, 292)), w=2.1, head=False)
    ink(d, bez((426, 200), (434, 268), (378, 292)), w=2.1, head=False)
    ink(d, [(352, 300), (404, 300)], w=1.9, alpha=180, head=False)
    _ji(d, 378, 302, 0.8, 176, -1)
    caption(im, ["圜器也 一名觛"])


def s338(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(322, 216), (322, 298), (388, 302)], w=2.2, head=False)
    ink(d, [(444, 216), (444, 298), (380, 302)], w=2.2, head=False)
    ink(d, [(384, 302), (384, 318)], w=1.8, alpha=176, head=False)
    ink(d, [(384, 318), (384, 334)], w=1.8, alpha=176, head=False)
    caption(im, ["相合之形"])


def s339(im):
    d = ImageDraw.Draw(im, "RGBA")
    for dx in (-26, 0, 26):
        ink(d, bez((382 + dx, 196), (376 + dx, 226), (372 + dx, 250)), w=2.0, alpha=184, head=False)
    ink(d, [(340, 258), (424, 258)], w=2.1, head=False)
    _ji(d, 382, 262, 0.95, 180, -1)
    caption(im, ["執政所持信"])


def s340(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 380, 288, 14, 15, w=2.0, alpha=186)
    ink(d, [(380, 303), (380, 352)], w=2.0, alpha=180, head=False)
    ink(d, [(356, 320), (404, 320)], w=1.8, alpha=174, head=False)
    ink(d, [(368, 372), (380, 352)], w=1.8, alpha=172, head=False)
    ink(d, [(392, 372), (380, 352)], w=1.8, alpha=172, head=False)
    ink(d, bez((352, 258), (380, 240), (410, 258)), w=1.8, alpha=170, head=False)
    ink(d, bez((344, 234), (380, 210), (418, 234)), w=1.6, alpha=156, head=False)
    caption(im, ["顏气也"])


def s341(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(316, 208), (316, 280), (374, 284)], w=2.2, head=False)
    ink(d, [(430, 208), (430, 280), (368, 284)], w=2.2, head=False)
    ink(d, [(300, 316), (446, 316)], w=2.0, alpha=176, head=False)
    caption(im, ["事之制也"])


def s342(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 辛
    ink(d, [(398, 190), (398, 300)], w=2.2, head=False)
    ink(d, [(374, 222), (422, 222)], w=2.0, alpha=184, head=False)
    ink(d, [(380, 260), (416, 260)], w=1.9, alpha=180, head=False)
    # 卩在左
    ink(d, [(336, 210), (336, 258)], w=1.9, alpha=176, head=False)
    ink(d, bez((336, 258), (352, 264), (358, 254)), w=1.9, alpha=176, head=False)
    # 口在下
    ink(d, [(376, 316), (420, 316), (420, 342), (376, 342), (376, 316)], w=1.8, alpha=170, head=False)
    caption(im, ["法也"])


def s343(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((410, 196), (366, 190), (336, 232)), w=2.4, head=False)
    ink(d, bez((336, 232), (322, 302), (344, 344)), w=2.4, head=False)
    ink(d, bez((344, 344), (392, 356), (426, 336)), w=2.3, head=False)
    ink(d, bez((426, 336), (438, 300), (432, 264)), w=2.2, head=False)
    caption(im, ["裹也"])


def s344(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((418, 206), (370, 196), (338, 236)), w=2.3, head=False)
    ink(d, bez((338, 236), (326, 300), (350, 340)), w=2.3, head=False)
    ink(d, bez((350, 340), (398, 350), (428, 328)), w=2.2, head=False)
    ink(d, bez((428, 328), (424, 288), (430, 250)), w=2.0, alpha=188, head=False)
    ink(d, bez((392, 276), (372, 284), (374, 302)), w=1.8, alpha=170, head=False)
    ink(d, bez((374, 302), (390, 310), (400, 296)), w=1.8, alpha=170, head=False)
    caption(im, ["象人褢妊"])


def s345(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 羊省：上二横＋中竖
    ink(d, [(348, 224), (412, 224)], w=2.0, alpha=186, head=False)
    ink(d, [(344, 258), (416, 258)], w=2.0, alpha=186, head=False)
    ink(d, [(380, 196), (380, 286)], w=2.1, head=False)
    # 口在下
    ink(d, [(354, 296), (410, 296), (410, 336), (354, 336), (354, 296)], w=1.9, head=False)
    caption(im, ["自急敕"])


def s346(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(338, 236), (406, 236), (406, 288), (338, 288), (338, 236)], w=1.9, alpha=186, head=False)
    ink(d, [(356, 258), (386, 258)], w=1.5, alpha=160, head=False)
    ink(d, bez((360, 294), (348, 330), (346, 348)), w=2.0, head=False)
    ink(d, [(396, 348), (396, 296)], w=1.9, head=False)
    ink(d, bez((414, 258), (424, 274), (416, 292)), w=1.7, alpha=166, head=False)
    caption(im, ["人所歸爲鬼"])


def s347(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(344, 226), (344, 288), (416, 288), (416, 226), (344, 226)], w=2.1, head=False)
    ink(d, [(362, 244), (398, 244)], w=1.7, alpha=172, head=False)
    ink(d, [(362, 268), (398, 268)], w=1.7, alpha=172, head=False)
    caption(im, ["鬼頭也"])


def s348(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((350, 244), (386, 226), (416, 258)), w=2.3, head=False)
    ink(d, bez((416, 258), (430, 300), (392, 330)), w=2.3, head=False)
    caption(im, ["自營爲厶"])


def s349(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(316, 316), (338, 214), (360, 316)], w=2.2, head=False)
    ink(d, [(352, 316), (380, 244), (408, 316)], w=2.2, alpha=182, head=False)
    ink(d, [(400, 316), (428, 190), (456, 316)], w=2.3, head=False)
    ink(d, [(306, 320), (466, 320)], w=1.6, alpha=154, head=False)
    caption(im, ["高不平也"])


def s350(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(310, 318), (372, 186), (434, 318)], w=2.5, head=False)
    ink(d, bez((330, 318), (372, 244), (414, 318)), w=1.6, alpha=156, head=False)
    ink(d, [(300, 322), (444, 322)], w=1.8, alpha=160, head=False)
    caption(im, ["宣气生萬物"])


def s351(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(296, 320), (330, 232), (364, 320)], w=2.2, head=False)
    ink(d, [(382, 320), (416, 232), (450, 320)], w=2.2, head=False)
    ink(d, [(286, 324), (460, 324)], w=1.7, alpha=156, head=False)
    caption(im, ["二山也"])


def s352(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(318, 320), (362, 200), (406, 320)], w=2.3, head=False)
    ink(d, [(406, 320), (406, 246)], w=2.2, head=False)
    ink(d, [(406, 246), (430, 226)], w=2.0, alpha=180, head=False)
    ink(d, [(306, 324), (444, 324)], w=1.7, alpha=156, head=False)
    caption(im, ["岸高也"])


def s353(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(300, 190), (462, 190)], w=2.3, head=False)
    ink(d, [(300, 190), (300, 322)], w=2.2, head=False)
    ink(d, bez((300, 190), (344, 200), (392, 214)), w=2.0, alpha=178, head=False)
    ink(d, [(382, 214), (382, 322)], w=1.8, alpha=168, head=False)
    ink(d, [(290, 326), (474, 326)], w=1.6, alpha=154, head=False)
    caption(im, ["因广爲屋"])


def s354(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(304, 196), (458, 196)], w=2.3, head=False)
    ink(d, bez((304, 196), (286, 260), (262, 322)), w=2.2, head=False)
    ink(d, [(290, 326), (470, 326)], w=1.6, alpha=154, head=False)
    caption(im, ["山石之厓巖"])


def s355(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 380, 264, 42, 42, w=2.2)
    ink(d, bez((338, 300), (368, 322), (410, 316)), w=1.6, alpha=160, head=False)
    ink(d, [(420, 212), (438, 190)], w=1.6, alpha=156, head=False)
    ink(d, [(290, 326), (470, 326)], w=1.6, alpha=154, head=False)
    caption(im, ["傾側而轉者"])


def s356(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((308, 246), (286, 296), (268, 328)), w=2.2, head=False)
    ink(d, [(308, 246), (400, 246)], w=2.1, head=False)
    ell(d, 356, 222, 9, 9, w=1.8, alpha=180)
    ink(d, [(356, 232), (356, 268)], w=1.9, alpha=176, head=False)
    ink(d, [(340, 250), (376, 250)], w=1.6, alpha=164, head=False)
    ink(d, [(290, 332), (468, 332)], w=1.6, alpha=154, head=False)
    caption(im, ["在高而懼"])


def s357(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(312, 204), (450, 204)], w=2.2, head=False)
    ink(d, bez((312, 204), (296, 250), (284, 288)), w=2.1, head=False)
    ink(d, [(346, 258), (416, 258), (416, 300), (346, 300), (346, 258)], w=2.0, alpha=184, head=False)
    ink(d, [(296, 326), (460, 326)], w=1.6, alpha=154, head=False)
    caption(im, ["山石也"])


def s358(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 上横（发之总）
    ink(d, [(330, 194), (446, 194)], w=2.2, head=False)
    # 长撇（长发垂下）
    ink(d, bez((352, 194), (330, 262), (318, 322)), w=2.1, head=False)
    # 主竖
    ink(d, [(400, 194), (400, 302)], w=2.2, head=False)
    ink(d, [(388, 220), (412, 220)], w=1.6, alpha=160, head=False)
    # 倒亡（右上短笔）
    ink(d, [(400, 194), (428, 172)], w=1.9, alpha=178, head=False)
    # 二足
    ink(d, bez((400, 302), (386, 326), (384, 340)), w=1.8, alpha=166, head=False)
    ink(d, bez((400, 302), (414, 326), (418, 340)), w=1.8, alpha=166, head=False)
    caption(im, ["久遠也"])


def s359(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(316, 322), (316, 190)], w=2.2, head=False)
    for i, (x2, y2) in enumerate([(360, 202), (372, 232), (366, 264)]):
        ink(d, bez((316, 202 + i * 22), (x2, 196 + i * 22), (x2 + 22, y2)), w=1.8, alpha=176, head=False)
    ink(d, [(300, 328), (400, 328)], w=1.5, alpha=150, head=False)
    caption(im, ["有三游"])


def s360(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(3):
        x0 = 350 + i * 30
        ink(d, bez((x0, 200), (x0 - 10, 264), (x0 + 6, 322)), w=1.7, alpha=168 + i * 4, head=False)
    ink(d, [(334, 196), (426, 196)], w=1.9, alpha=176, head=False)
    caption(im, ["毛冄冄也"])


def s361(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(306, 226), (452, 226)], w=2.2, head=False)
    for i in range(4):
        x0 = 330 + i * 30
        ink(d, bez((x0, 228), (x0 - 4, 278), (x0 + 4, 318)), w=1.8, alpha=168, head=False)
    ink(d, [(310, 208), (450, 208)], w=1.5, alpha=156, head=False)
    caption(im, ["頰毛也"])


def s362(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((320, 236), (368, 216), (424, 232)), w=2.2, head=False)
    ink(d, bez((320, 236), (306, 270), (316, 296)), w=2.0, head=False)
    ink(d, bez((424, 232), (438, 268), (430, 296)), w=2.0, head=False)
    ink(d, [(340, 296), (340, 326)], w=1.8, alpha=174, head=False)
    ink(d, [(404, 296), (404, 326)], w=1.8, alpha=174, head=False)
    for i in range(3):
        ink(d, bez((426, 240 + i * 12), (446, 236 + i * 12), (450, 250 + i * 12)), w=1.4, alpha=158, head=False)
    ink(d, [(310, 330), (446, 330)], w=1.5, alpha=150, head=False)
    caption(im, ["竭其尾 故謂之豕"])


def s363(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((316, 210), (350, 206), (372, 222)), w=2.0, alpha=186, head=False)
    ink(d, [(372, 222), (400, 262)], w=2.0, head=False)
    ink(d, [(372, 222), (338, 260)], w=1.9, head=False)
    ink(d, [(338, 260), (336, 306)], w=1.8, alpha=172, head=False)
    for i in range(4):
        ink(d, bez((352 + i * 18, 306), (350 + i * 18, 326), (354 + i * 18, 336)), w=1.6, alpha=162, head=False)
    ink(d, [(312, 340), (446, 340)], w=1.5, alpha=150, head=False)
    caption(im, ["脩豪獸"])


def s364(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 178), (334, 268)], w=2.2, head=False)
    ink(d, [(380, 178), (426, 268)], w=2.2, head=False)
    ink(d, [(334, 268), (426, 268)], w=2.0, alpha=184, head=False)
    ink(d, [(380, 214), (380, 268)], w=1.8, alpha=172, head=False)
    caption(im, ["豕之頭 銳而上見"])


def s365(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((330, 250), (374, 234), (422, 248)), w=2.1, head=False)
    ink(d, bez((330, 250), (316, 282), (328, 304)), w=1.9, head=False)
    ink(d, bez((422, 248), (436, 280), (428, 304)), w=1.9, head=False)
    ink(d, [(350, 304), (350, 328)], w=1.7, alpha=172, head=False)
    ink(d, [(402, 304), (402, 328)], w=1.7, alpha=172, head=False)
    ink(d, bez((430, 254), (446, 250), (450, 262)), w=1.4, alpha=156, head=False)
    ink(d, [(320, 332), (440, 332)], w=1.5, alpha=150, head=False)
    caption(im, ["小豕也"])


def s366(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((306, 240), (378, 218), (444, 244)), w=2.3, head=False)
    ink(d, [(320, 262), (320, 306)], w=1.8, alpha=174, head=False)
    ink(d, [(356, 262), (356, 306)], w=1.8, alpha=174, head=False)
    ink(d, [(400, 262), (400, 306)], w=1.8, alpha=174, head=False)
    ink(d, [(432, 262), (432, 306)], w=1.8, alpha=174, head=False)
    ink(d, bez((444, 244), (458, 254), (452, 268)), w=1.6, alpha=160, head=False)
    ink(d, [(304, 310), (450, 310)], w=1.5, alpha=150, head=False)
    caption(im, ["獸長脊"])


def s367(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(330, 232), (424, 228)], w=2.2, head=False)
    ink(d, [(330, 232), (310, 268)], w=2.0, head=False)
    ink(d, [(318, 256), (300, 220)], w=1.7, alpha=176, head=False)
    ink(d, [(342, 254), (356, 216)], w=1.7, alpha=176, head=False)
    for x0 in (346, 378, 410):
        ink(d, [(x0, 240), (x0, 306)], w=1.8, alpha=172, head=False)
    ink(d, [(300, 310), (440, 310)], w=1.5, alpha=150, head=False)
    caption(im, ["如野牛而青"])


def s368(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 身（扁椭圆）
    ell(d, 386, 254, 42, 20, w=2.1)
    # 头
    ink(d, bez((344, 262), (330, 254), (326, 244)), w=1.9, alpha=184, head=False)
    # 四足
    for x0, xd in ((358, -1), (382, 1), (404, -1), (424, 1)):
        ink(d, bez((x0, 270), (x0 + xd * 8, 292), (x0 + xd * 16, 304)), w=1.7, alpha=166, head=False)
    # 长尾
    ink(d, bez((428, 252), (452, 262), (456, 300)), w=1.9, alpha=174, head=False)
    ink(d, [(314, 308), (462, 308)], w=1.5, alpha=150, head=False)
    caption(im, ["蜥易 蝘蜓 守宮"])


def s369(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((316, 246), (356, 216), (398, 228)), w=2.2, head=False)
    ink(d, bez((398, 228), (434, 250), (442, 292)), w=2.1, head=False)
    ink(d, bez((316, 246), (302, 290), (312, 320)), w=2.0, head=False)
    ink(d, bez((316, 246), (294, 270), (276, 300)), w=1.8, alpha=176, head=False)
    ink(d, [(296, 300), (296, 246)], w=1.9, alpha=176, head=False)
    for x0 in (344, 380, 416):
        ink(d, [(x0, 300), (x0, 336)], w=1.9, alpha=172, head=False)
    ink(d, [(306, 340), (446, 340)], w=1.5, alpha=150, head=False)
    caption(im, ["長鼻牙 南越大獸"])


def s370(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 身：背弧与腹线
    ink(d, bez((350, 262), (390, 248), (424, 262)), w=2.2, head=False)
    ink(d, bez((350, 262), (392, 272), (424, 262)), w=2.0, alpha=182, head=False)
    # 颈与头
    ink(d, bez((350, 262), (332, 226), (326, 204)), w=2.1, head=False)
    ell(d, 324, 200, 8, 7, w=1.7, alpha=182)
    # 鬃
    for i in range(3):
        ink(d, bez((336, 216 + i * 10), (346, 210 + i * 10), (350, 220 + i * 10)), w=1.4, alpha=158, head=False)
    # 四足
    for x0 in (360, 382, 406, 426):
        ink(d, [(x0, 266), (x0, 320)], w=1.8, alpha=172, head=False)
    # 尾
    ink(d, bez((424, 262), (438, 288), (434, 314)), w=1.7, alpha=166, head=False)
    ink(d, [(348, 324), (446, 324)], w=1.5, alpha=150, head=False)
    caption(im, ["怒也 武也"])


def s371(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(352, 240), (430, 232)], w=2.2, head=False)
    ink(d, [(352, 240), (330, 276)], w=2.0, head=False)
    ink(d, [(330, 276), (336, 306)], w=1.9, head=False)
    ink(d, [(340, 236), (330, 170)], w=1.9, head=False)
    for x0 in (366, 404, 440):
        ink(d, [(x0, 246), (x0, 324)], w=1.8, alpha=172, head=False)
    ink(d, [(322, 328), (450, 328)], w=1.5, alpha=150, head=False)
    caption(im, ["解廌 一角"])


def s372(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((338, 264), (368, 234), (404, 240)), w=2.1, head=False)
    ink(d, bez((404, 240), (434, 264), (442, 300)), w=2.1, head=False)
    ink(d, bez((338, 264), (326, 300), (334, 322)), w=1.9, head=False)
    for x0 in (360, 394, 424):
        ink(d, [(x0, 300), (x0, 336)], w=1.8, alpha=172, head=False)
    ink(d, [(352, 232), (340, 186)], w=1.8, alpha=176, head=False)
    ink(d, [(352, 232), (372, 186)], w=1.8, alpha=176, head=False)
    ink(d, bez((340, 186), (330, 170), (340, 164)), w=1.6, alpha=162, head=False)
    ink(d, bez((372, 186), (384, 170), (374, 164)), w=1.6, alpha=162, head=False)
    ink(d, [(322, 340), (450, 340)], w=1.5, alpha=150, head=False)
    caption(im, ["象頭角四足之形"])


def s373(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i, (x0, sc) in enumerate([(300, 0.7), (368, 0.78), (438, 0.7)]):
        ink(d, bez((x0, 290), (x0 + 10, 254), (x0 + 30, 246)), w=1.9, alpha=176, head=False)
        ink(d, bez((x0 + 30, 246), (x0 + 46, 268), (x0 + 48, 290)), w=1.9, alpha=176, head=False)
        ink(d, [(x0 + 12, 290), (x0 + 12, 322)], w=1.6, alpha=164, head=False)
        ink(d, [(x0 + 42, 290), (x0 + 42, 322)], w=1.6, alpha=164, head=False)
    ink(d, [(288, 326), (494, 326)], w=1.5, alpha=150, head=False)
    caption(im, ["行超遠也"])


def s374(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 兔头（长耳）
    ell(d, 372, 258, 24, 22, w=2.0)
    ink(d, bez((362, 240), (352, 198), (360, 176)), w=1.8, alpha=174, head=False)
    ink(d, bez((382, 240), (392, 198), (384, 176)), w=1.8, alpha=174, head=False)
    # 鹿足（细长四足）
    for x0 in (352, 380, 408):
        ink(d, [(x0, 284), (x0, 330)], w=1.8, alpha=170, head=False)
    ink(d, [(340, 334), (430, 334)], w=1.5, alpha=150, head=False)
    caption(im, ["頭與兔同 足與鹿同"])


def s375(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 身（踞坐之团）
    ink(d, bez((340, 300), (336, 268), (368, 258)), w=2.1, head=False)
    ink(d, bez((368, 258), (406, 266), (414, 298)), w=2.1, head=False)
    ink(d, bez((330, 302), (392, 314), (420, 300)), w=1.9, alpha=180, head=False)
    # 头与双耳
    ell(d, 350, 268, 11, 10, w=1.7, alpha=182)
    ink(d, bez((344, 258), (332, 220), (344, 196)), w=1.7, alpha=174, head=False)
    ink(d, bez((358, 258), (372, 220), (360, 196)), w=1.7, alpha=174, head=False)
    # 短尾在后
    ink(d, bez((414, 298), (436, 306), (430, 322)), w=1.7, alpha=164, head=False)
    ink(d, [(330, 330), (438, 330)], w=1.5, alpha=150, head=False)
    caption(im, ["象踞 後其尾"])


def s376(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((340, 296), (352, 250), (386, 240)), w=2.1, head=False)
    ink(d, bez((386, 240), (420, 252), (430, 296)), w=2.1, head=False)
    ink(d, [(340, 296), (324, 268)], w=1.9, head=False)
    for i in range(2):
        ink(d, bez((344 + i * 12, 254), (336 + i * 12, 214), (346 + i * 12, 190)), w=1.7, alpha=176, head=False)
    for x0 in (362, 396, 420):
        ink(d, [(x0, 298), (x0, 332)], w=1.7, alpha=168, head=False)
    ink(d, [(322, 336), (440, 336)], w=1.5, alpha=150, head=False)
    caption(im, ["山羊細角者"])


def s377(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 身
    ink(d, bez((344, 264), (388, 252), (424, 268)), w=2.2, head=False)
    # 头
    ell(d, 336, 250, 12, 11, w=1.8, alpha=184)
    # 垂耳
    ink(d, bez((330, 256), (320, 276), (330, 286)), w=1.8, alpha=176, head=False)
    # 四足
    for x0 in (358, 390, 418):
        ink(d, [(x0, 270), (x0, 310)], w=1.8, alpha=172, head=False)
    ink(d, [(342, 312), (432, 312)], w=1.5, alpha=150, head=False)
    # 尾上卷
    ink(d, bez((424, 268), (444, 250), (436, 232)), w=1.8, alpha=170, head=False)
    caption(im, ["視犬之字如畫狗"])


def s378(im):
    d = ImageDraw.Draw(im, "RGBA")
    for side in (-1, 1):
        bx = 382 + side * 52
        ink(d, bez((bx - side * 30, 288), (bx - side * 12, 264), (bx, 262)), w=1.9, alpha=180, head=False)
        ink(d, [(bx, 262), (bx + side * 10, 292)], w=1.8, alpha=172, head=False)
        ell(d, bx - side * 4, 268, 9, 9, w=1.6, alpha=176)
        ink(d, [(bx + side * 20, 292), (bx + side * 20, 318)], w=1.6, alpha=164, head=False)
    ink(d, [(306, 320), (458, 320)], w=1.5, alpha=150, head=False)
    caption(im, ["兩犬相齧"])


def s379(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((336, 300), (330, 262), (352, 248)), w=2.0, head=False)
    ink(d, bez((352, 248), (402, 250), (416, 282)), w=2.1, head=False)
    ell(d, 344, 264, 11, 10, w=1.7, alpha=180)
    ink(d, bez((330, 264), (312, 274), (314, 288)), w=1.6, alpha=166, head=False)
    ink(d, bez((416, 282), (442, 300), (448, 330)), w=1.8, alpha=172, head=False)
    ink(d, [(360, 300), (360, 328)], w=1.6, alpha=164, head=False)
    ink(d, [(396, 300), (396, 328)], w=1.6, alpha=164, head=False)
    ink(d, [(324, 334), (450, 334)], w=1.5, alpha=150, head=False)
    caption(im, ["穴蟲之總名"])


def s380(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 背与腹（闭合之身）
    ink(d, bez((344, 268), (384, 240), (426, 258)), w=2.2, head=False)
    ink(d, bez((426, 258), (438, 282), (428, 300)), w=2.0, alpha=182, head=False)
    ink(d, bez((428, 300), (386, 312), (348, 300)), w=2.0, alpha=182, head=False)
    # 头
    ell(d, 340, 280, 13, 12, w=1.9, alpha=184)
    # 足似鹿：细长四足
    for x0 in (356, 386, 412):
        ink(d, [(x0, 310), (x0, 342)], w=1.7, alpha=170, head=False)
    ink(d, [(342, 346), (438, 346)], w=1.5, alpha=150, head=False)
    caption(im, ["熊屬 足似鹿"])


def s381(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((336, 302), (348, 248), (394, 238)), w=2.2, head=False)
    ink(d, bez((394, 238), (432, 256), (444, 302)), w=2.2, head=False)
    ell(d, 334, 262, 14, 13, w=1.9, alpha=184)
    for x0 in (356, 392, 424):
        ink(d, [(x0, 306), (x0, 338)], w=2.0, alpha=176, head=False)
    ink(d, [(322, 344), (456, 344)], w=1.5, alpha=150, head=False)
    caption(im, ["似豕 山居冬蟄"])


def s382(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((330, 320), (356, 262), (380, 216)), w=2.3, head=False)
    ink(d, bez((380, 216), (404, 262), (430, 320)), w=2.3, head=False)
    ink(d, bez((360, 320), (376, 282), (394, 250)), w=1.6, alpha=166, head=False)
    ink(d, [(316, 326), (444, 326)], w=1.5, alpha=152, head=False)
    caption(im, ["燬也 炎而上"])


def s383(im):
    d = ImageDraw.Draw(im, "RGBA")
    for sc, (bx, by) in [(1.0, (372, 296)), (0.6, (372, 190))]:
        ink(d, bez((bx - 26 * sc, by), (bx - 8 * sc, by - 36 * sc), (bx, by - 56 * sc)), w=2.0, alpha=182, head=False)
        ink(d, bez((bx, by - 56 * sc), (bx + 10 * sc, by - 34 * sc), (bx + 28 * sc, by)), w=2.0, alpha=182, head=False)
    ink(d, [(316, 330), (444, 330)], w=1.5, alpha=152, head=False)
    caption(im, ["火光上也"])


def s384(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(352, 300), (416, 300), (416, 246), (352, 246), (352, 300)], w=2.0, alpha=182, head=False)
    ink(d, [(352, 246), (352, 214)], w=1.8, alpha=172, head=False)
    ink(d, [(416, 246), (416, 214)], w=1.8, alpha=172, head=False)
    ink(d, bez((368, 340), (384, 316), (402, 300)), w=1.9, alpha=176, head=False)
    ink(d, [(330, 344), (438, 344)], w=1.5, alpha=150, head=False)
    caption(im, ["火所熏之色"])


def s385(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(344, 236), (420, 236), (420, 318), (344, 318), (344, 236)], w=2.1, head=False)
    ink(d, [(382, 236), (382, 318)], w=1.6, alpha=164, head=False)
    ink(d, [(344, 276), (420, 276)], w=1.6, alpha=164, head=False)
    ink(d, [(330, 344), (436, 344)], w=1.5, alpha=150, head=False)
    caption(im, ["在屋曰囱"])


def s386(im):
    d = ImageDraw.Draw(im, "RGBA")
    for bx, by, sc in [(320, 316, 0.62), (382, 296, 0.9), (444, 320, 0.6)]:
        ink(d, bez((bx - 22 * sc, by), (bx - 6 * sc, by - 30 * sc), (bx, by - 48 * sc)), w=1.9, alpha=176, head=False)
        ink(d, bez((bx, by - 48 * sc), (bx + 8 * sc, by - 28 * sc), (bx + 22 * sc, by)), w=1.9, alpha=176, head=False)
    ink(d, [(288, 326), (476, 326)], w=1.5, alpha=150, head=False)
    caption(im, ["火華也"])


def s387(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((348, 236), (392, 216), (436, 236)), w=2.0, head=False)
    ink(d, bez((348, 236), (392, 254), (436, 236)), w=1.9, alpha=180, head=False)
    for x in (372, 392, 412):
        ink(d, [(x, 222), (x, 246)], w=1.4, alpha=150, head=False)
    # 火：三焰各向上收尖而偏右（旋势）
    for cx, h, a in ((392, 62, 188), (362, 36, 168), (422, 34, 168)):
        ink(d, bez((cx - 9, 316), (cx - 6, 316 - h * 0.55), (cx + 5, 316 - h)), w=1.7, alpha=a, head=False)
        ink(d, bez((cx + 5, 316 - h), (cx + 12, 316 - h * 0.4), (cx + 14, 316)), w=1.7, alpha=a, head=False)
    caption(im, ["炮肉也 从肉在火上"])


def s388(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 180), (384, 244)], w=2.1, head=False)
    ink(d, bez((384, 202), (356, 220), (344, 234)), w=2.0, alpha=182, head=False)
    ink(d, bez((384, 202), (412, 220), (424, 234)), w=2.0, alpha=182, head=False)
    ink(d, bez((384, 244), (362, 276), (350, 296)), w=1.9, alpha=178, head=False)
    ink(d, bez((384, 244), (406, 276), (418, 296)), w=1.9, alpha=178, head=False)
    for cx, h in ((384, 66), (350, 40), (418, 40)):
        ink(d, bez((cx - 10, 356), (cx - 7, 356 - h * 0.55), (cx + 5, 356 - h)), w=1.8, alpha=196, col=(164, 92, 48), head=False)
        ink(d, bez((cx + 5, 356 - h), (cx + 13, 356 - h * 0.4), (cx + 15, 356)), w=1.8, alpha=196, col=(164, 92, 48), head=False)
    caption(im, ["南方色也 从大从火"])


def s389(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 196), (384, 268)], w=2.2, head=False)
    ink(d, bez((384, 226), (348, 244), (330, 258)), w=2.0, alpha=184, head=False)
    ink(d, bez((384, 226), (420, 244), (438, 258)), w=2.0, alpha=184, head=False)
    ink(d, bez((384, 268), (352, 314), (336, 342)), w=2.0, alpha=180, head=False)
    ink(d, bez((384, 268), (416, 314), (432, 342)), w=2.0, alpha=180, head=False)
    ink(d, [(318, 346), (450, 346)], w=1.5, alpha=148, head=False)
    caption(im, ["天大 地大 人亦大"])

def s390(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 208), (384, 284)], w=2.1, head=False)
    ink(d, bez((384, 232), (356, 250), (344, 264)), w=1.9, alpha=182, head=False)
    ink(d, bez((384, 232), (412, 250), (424, 264)), w=1.9, alpha=182, head=False)
    ink(d, bez((384, 284), (362, 316), (350, 336)), w=1.8, alpha=176, head=False)
    ink(d, bez((384, 284), (406, 316), (418, 336)), w=1.8, alpha=176, head=False)
    # 两亦（腋下二点）
    for x, y in ((338, 274), (430, 274)):
        ell(d, x, y, 5, 5, w=1.6, alpha=184)
    ink(d, [(326, 340), (444, 340)], w=1.5, alpha=148, head=False)
    caption(im, ["人之臂亦也"])

def s391(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 400, 214, 9, 8, w=1.8, alpha=182)
    ink(d, [(394, 224), (390, 296)], w=2.0, alpha=180, head=False)
    ink(d, bez((390, 246), (364, 262), (352, 274)), w=1.8, alpha=176, head=False)
    ink(d, bez((391, 248), (414, 264), (424, 276)), w=1.8, alpha=176, head=False)
    ink(d, bez((390, 296), (368, 326), (356, 344)), w=1.8, alpha=172, head=False)
    ink(d, bez((390, 296), (410, 326), (420, 344)), w=1.8, alpha=172, head=False)
    ink(d, [(334, 348), (438, 348)], w=1.5, alpha=146, head=False)
    caption(im, ["傾頭也"])


def s392(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((392, 214), (380, 244), (388, 268)), w=2.0, head=False)
    ink(d, [(388, 226), (388, 292)], w=2.0, alpha=178, head=False)
    ink(d, bez((388, 246), (366, 262), (356, 272)), w=1.7, alpha=172, head=False)
    ink(d, bez((388, 246), (410, 266), (420, 278)), w=1.7, alpha=172, head=False)
    ink(d, bez((388, 292), (368, 320), (360, 338)), w=1.7, alpha=170, head=False)
    ink(d, bez((388, 292), (404, 322), (410, 340)), w=1.7, alpha=170, head=False)
    ink(d, [(340, 344), (428, 344)], w=1.5, alpha=146, head=False)
    caption(im, ["屈也 从大象形"])

def s393(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(388, 204), (388, 266)], w=2.1, head=False)
    ink(d, bez((388, 226), (360, 244), (348, 258)), w=2.0, alpha=184, head=False)
    ink(d, bez((388, 226), (416, 244), (428, 258)), w=2.0, alpha=184, head=False)
    # 二胫自胯出而下，互相穿越
    ink(d, bez((388, 266), (410, 300), (434, 330)), w=2.0, alpha=180, head=False)
    ink(d, bez((388, 266), (366, 300), (342, 330)), w=2.0, alpha=180, head=False)
    ink(d, bez((448, 314), (434, 320), (420, 324)), w=1.6, alpha=160, head=False)
    ink(d, bez((328, 314), (342, 320), (356, 324)), w=1.6, alpha=160, head=False)
    ink(d, [(320, 334), (458, 334)], w=1.5, alpha=146, head=False)
    caption(im, ["交脛也 象交形"])


def s394(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 206), (384, 268)], w=2.1, head=False)
    ink(d, bez((384, 228), (356, 246), (344, 260)), w=1.9, alpha=182, head=False)
    ink(d, bez((384, 228), (412, 246), (424, 260)), w=1.9, alpha=182, head=False)
    # 一足直立，一足偏曲
    ink(d, [(384, 268), (370, 320)], w=1.8, alpha=176, head=False)
    ink(d, bez((384, 268), (412, 300), (414, 326)), w=2.0, alpha=180, head=False)
    ink(d, bez((414, 326), (398, 340), (388, 342)), w=1.8, alpha=168, head=False)
    ink(d, [(336, 346), (438, 346)], w=1.5, alpha=146, head=False)
    caption(im, ["㝿 曲脛也"])

def s395(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 圜器之腹
    ink(d, bez((356, 274), (360, 336), (392, 344)), w=2.0, head=False)
    ink(d, bez((392, 344), (424, 336), (428, 274)), w=2.0, head=False)
    ink(d, bez((356, 274), (392, 264), (428, 274)), w=2.0, alpha=182, head=False)
    # 盖
    ink(d, bez((344, 250), (392, 226), (440, 250)), w=1.9, alpha=176, head=False)
    ell(d, 392, 222, 6, 8, w=1.6, alpha=170)
    # 双耳
    for x in (356, 428):
        ink(d, bez((x, 286), (x - 14, 296), (x, 308)), w=1.5, alpha=160, head=False)
    ink(d, [(340, 348), (446, 348)], w=1.5, alpha=144, head=False)
    caption(im, ["昆吾圜器也 象形"])

def s396(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((358, 276), (362, 338), (392, 346)), w=2.0, head=False)
    ink(d, bez((392, 346), (422, 338), (426, 276)), w=2.0, head=False)
    ink(d, bez((358, 276), (392, 266), (426, 276)), w=1.9, alpha=180, head=False)
    ink(d, bez((346, 252), (392, 230), (438, 252)), w=1.8, alpha=174, head=False)
    # 吉：器内一横（气不泄）
    ink(d, [(372, 306), (412, 306)], w=1.9, alpha=182, head=False)
    ink(d, [(392, 286), (392, 326)], w=1.6, alpha=166, head=False)
    ink(d, [(338, 350), (446, 350)], w=1.5, alpha=144, head=False)
    caption(im, ["專壹也 从壺吉聲"])

def s397(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 大
    ink(d, [(384, 204), (384, 292)], w=2.0, head=False)
    ink(d, bez((384, 228), (358, 246), (346, 258)), w=1.8, alpha=180, head=False)
    ink(d, bez((384, 228), (410, 246), (422, 258)), w=1.8, alpha=180, head=False)
    ink(d, bez((384, 292), (364, 326), (354, 342)), w=1.7, alpha=172, head=False)
    ink(d, bez((384, 292), (404, 326), (414, 342)), w=1.7, alpha=172, head=False)
    # 干（犯）
    ink(d, [(452, 206), (452, 320)], w=1.9, alpha=176, head=False)
    ink(d, [(436, 244), (468, 244)], w=1.8, alpha=170, head=False)
    ink(d, [(340, 346), (472, 346)], w=1.5, alpha=144, head=False)
    caption(im, ["所以驚人也 从大从干"])

def s398(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 大而张
    ink(d, [(376, 200), (376, 280)], w=2.0, head=False)
    ink(d, bez((376, 224), (338, 242), (316, 256)), w=2.2, alpha=184, head=False)
    ink(d, bez((376, 224), (414, 242), (436, 256)), w=2.2, alpha=184, head=False)
    ink(d, bez((376, 280), (340, 320), (320, 344)), w=2.0, alpha=178, head=False)
    ink(d, bez((376, 280), (412, 320), (432, 344)), w=2.0, alpha=178, head=False)
    # 者（其下之积）
    ink(d, [(388, 262), (416, 262)], w=1.7, alpha=164, head=False)
    ink(d, [(388, 278), (416, 278)], w=1.7, alpha=164, head=False)
    ink(d, [(312, 348), (444, 348)], w=1.5, alpha=146, head=False)
    caption(im, ["張也 从大者聲"])

def s399(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 200), (384, 286)], w=2.1, head=False)
    ink(d, bez((384, 226), (356, 244), (344, 258)), w=1.9, alpha=182, head=False)
    ink(d, bez((384, 226), (412, 244), (424, 258)), w=1.9, alpha=182, head=False)
    ink(d, bez((384, 286), (362, 320), (350, 340)), w=1.8, alpha=174, head=False)
    ink(d, bez((384, 286), (406, 320), (418, 340)), w=1.8, alpha=174, head=False)
    # 颈脉：颈侧二短横
    for y in (210, 222):
        ink(d, [(394, y), (410, y)], w=1.5, alpha=158, head=False)
    ink(d, [(332, 344), (436, 344)], w=1.5, alpha=146, head=False)
    caption(im, ["人頸也 象頸脉形"])

def s400(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(380, 202), (380, 278)], w=2.0, head=False)
    ink(d, bez((380, 226), (354, 244), (342, 256)), w=1.8, alpha=180, head=False)
    ink(d, bez((380, 226), (406, 244), (418, 256)), w=1.8, alpha=180, head=False)
    ink(d, bez((380, 278), (360, 312), (350, 330)), w=1.7, alpha=172, head=False)
    ink(d, bez((380, 278), (400, 312), (410, 330)), w=1.7, alpha=172, head=False)
    # 十（兼十人）
    ink(d, [(452, 210), (452, 322)], w=1.9, alpha=176, head=False)
    ink(d, [(432, 240), (472, 240)], w=1.8, alpha=170, head=False)
    ink(d, [(336, 334), (474, 334)], w=1.5, alpha=144, head=False)
    caption(im, ["進趣也 从大从十"])

def s401(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 202), (384, 270)], w=2.0, head=False)
    ink(d, bez((384, 224), (358, 242), (346, 254)), w=1.8, alpha=180, head=False)
    ink(d, bez((384, 224), (410, 242), (422, 254)), w=1.8, alpha=180, head=False)
    # 八分：下二笔分张
    ink(d, bez((384, 270), (352, 300), (334, 322)), w=2.0, alpha=178, head=False)
    ink(d, bez((384, 270), (416, 300), (434, 322)), w=2.0, alpha=178, head=False)
    ink(d, [(320, 328), (448, 328)], w=1.5, alpha=146, head=False)
    caption(im, ["放也 从大而八分也"])

def s402(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 天（上）
    ink(d, [(330, 210), (438, 210)], w=1.9, alpha=170, head=False)
    ink(d, bez((330, 210), (346, 194), (368, 192)), w=1.7, alpha=158, head=False)
    ink(d, bez((438, 210), (422, 194), (400, 192)), w=1.7, alpha=158, head=False)
    # 人（中）
    ink(d, [(384, 232), (384, 286)], w=2.1, head=False)
    ink(d, bez((384, 250), (360, 264), (350, 274)), w=1.8, alpha=180, head=False)
    ink(d, bez((384, 250), (408, 264), (418, 274)), w=1.8, alpha=180, head=False)
    ink(d, bez((384, 286), (364, 314), (354, 330)), w=1.7, alpha=174, head=False)
    ink(d, bez((384, 286), (404, 314), (414, 330)), w=1.7, alpha=174, head=False)
    # 地（下）
    ink(d, bez((322, 348), (384, 356), (446, 348)), w=1.8, alpha=166, head=False)
    caption(im, ["天大 地大 人亦大"])

def s403(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 214), (384, 288)], w=2.1, head=False)
    ink(d, bez((384, 240), (358, 258), (346, 270)), w=1.9, alpha=182, head=False)
    ink(d, bez((384, 240), (410, 258), (422, 270)), w=1.9, alpha=182, head=False)
    ink(d, bez((384, 288), (362, 320), (352, 338)), w=1.8, alpha=176, head=False)
    ink(d, bez((384, 288), (406, 320), (416, 338)), w=1.8, alpha=176, head=False)
    # 一以象簪（顶上一横贯首）
    ink(d, [(356, 200), (412, 200)], w=2.0, alpha=184, head=False)
    ink(d, [(332, 344), (436, 344)], w=1.5, alpha=146, head=False)
    caption(im, ["丈夫也 一以象簪"])


def _big(d, cx, cy, a=184, k=1.0):
    """简笔大形（正面人形张臂），cy 为胯点。"""
    ink(d, [(cx, cy - 76 * k), (cx, cy)], w=2.0, alpha=a, head=False)
    ink(d, bez((cx, cy - 56 * k), (cx - 26 * k, cy - 40 * k), (cx - 38 * k, cy - 28 * k)), w=1.9, alpha=a - 4, head=False)
    ink(d, bez((cx, cy - 56 * k), (cx + 26 * k, cy - 40 * k), (cx + 38 * k, cy - 28 * k)), w=1.9, alpha=a - 4, head=False)
    ink(d, bez((cx, cy), (cx - 20 * k, cy + 30 * k), (cx - 30 * k, cy + 46 * k)), w=1.8, alpha=a - 8, head=False)
    ink(d, bez((cx, cy), (cx + 20 * k, cy + 30 * k), (cx + 30 * k, cy + 46 * k)), w=1.8, alpha=a - 8, head=False)

def s404(im):
    d = ImageDraw.Draw(im, "RGBA")
    _big(d, 384, 272, a=184, k=0.92)
    ink(d, [(336, 322), (432, 322)], w=2.0, alpha=172, head=False)
    caption(im, ["住也 从大立一之上"])

def s405(im):
    d = ImageDraw.Draw(im, "RGBA")
    _big(d, 344, 286, a=176, k=0.78)
    _big(d, 424, 286, a=176, k=0.78)
    ink(d, [(298, 338), (470, 338)], w=1.7, alpha=162, head=False)
    caption(im, ["併也 从二立"])

def s406(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 头骨之顶，中留未合之隙
    ink(d, bez((352, 316), (352, 240), (384, 222)), w=1.9, alpha=180, head=False)
    ink(d, bez((416, 316), (416, 240), (384, 222)), w=1.9, alpha=180, head=False)
    ink(d, [(340, 320), (428, 320)], w=1.8, alpha=172, head=False)
    ink(d, bez((336, 244), (356, 230), (372, 232)), w=1.7, alpha=164, head=False)
    ink(d, bez((432, 244), (412, 230), (396, 232)), w=1.7, alpha=164, head=False)
    ell(d, 384, 236, 3, 8, w=1.6, alpha=150)
    caption(im, ["頭會 匘蓋也 象形"])

def _xin(d, cx, cy, s=1.0, a=184):
    # 心形：左右二弧抱中一点
    ink(d, bez((cx - 22 * s, cy - 16 * s), (cx - 30 * s, cy + 6 * s), (cx - 8 * s, cy + 18 * s)), w=1.8, alpha=a, head=False)
    ink(d, bez((cx + 22 * s, cy - 16 * s), (cx + 30 * s, cy + 6 * s), (cx + 8 * s, cy + 18 * s)), w=1.8, alpha=a, head=False)
    ink(d, bez((cx - 22 * s, cy - 16 * s), (cx, cy - 26 * s), (cx + 22 * s, cy - 16 * s)), w=1.7, alpha=a - 6, head=False)
    ink(d, [(cx, cy - 14 * s), (cx, cy + 12 * s)], w=1.5, alpha=a - 10, head=False)

def s407(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((356, 264), (356, 222), (384, 208)), w=1.8, alpha=178, head=False)
    ink(d, bez((412, 264), (412, 222), (384, 208)), w=1.8, alpha=178, head=False)
    ink(d, [(350, 268), (418, 268)], w=1.7, alpha=170, head=False)
    _xin(d, 384, 312, s=1.2, a=186)
    caption(im, ["容也 从心 囟聲"])


def s408(im):
    d = ImageDraw.Draw(im, "RGBA")
    _xin(d, 384, 300, s=1.5, a=188)
    ell(d, 384, 300, 3, 5, w=1.6, alpha=170)
    caption(im, ["人心 土藏 象形"])


def s409(im):
    d = ImageDraw.Draw(im, "RGBA")
    _xin(d, 384, 236, s=0.9, a=178)
    _xin(d, 350, 316, s=0.9, a=178)
    _xin(d, 418, 316, s=0.9, a=178)
    caption(im, ["心疑也 从三心"])

def _water(d, cx, cy, k=1.0, a=184, flip=False):
    sgn = -1 if flip else 1
    ink(d, bez((cx - 4 * k, cy - 62 * k), (cx + 16 * k, cy - 30 * k), (cx + 2 * k, cy)), w=1.9, alpha=a, head=False)
    ink(d, bez((cx + 2 * k, cy), (cx - 12 * k, cy + 30 * k), (cx - 2 * k, cy + 62 * k)), w=1.9, alpha=a, head=False)
    for y in (-48, -18, 14, 44):
        x0 = cx - 18 * k + sgn * 4
        ink(d, bez((x0, cy + y * k), (x0 - 10 * k + sgn * 4, cy + (y + 6) * k), (x0 - 4 * k + sgn * 4, cy + (y + 15) * k)), w=1.6, alpha=a - 14, head=False)

def s410(im):
    d = ImageDraw.Draw(im, "RGBA")
    _water(d, 392, 256, k=1.0, a=186)
    caption(im, ["準也 北方之行 象眾水並流"])

def s411(im):
    d = ImageDraw.Draw(im, "RGBA")
    _water(d, 356, 262, k=0.82, a=178)
    _water(d, 412, 262, k=0.82, a=178)
    caption(im, ["二水也"])

def s412(im):
    d = ImageDraw.Draw(im, "RGBA")
    _water(d, 330, 264, k=0.82, a=176)
    ink(d, bez((378, 312), (416, 300), (454, 300)), w=1.8, alpha=170, head=False)
    ink(d, [(392, 218), (392, 300)], w=2.0, alpha=182, head=False)
    ell(d, 392, 208, 8, 8, w=1.7, alpha=180)
    ink(d, bez((392, 232), (372, 246), (362, 256)), w=1.6, alpha=174, head=False)
    ink(d, bez((392, 232), (412, 246), (422, 256)), w=1.6, alpha=174, head=False)
    ink(d, bez((392, 300), (382, 290), (376, 300)), w=1.5, alpha=166, head=False)
    ink(d, bez((392, 300), (402, 290), (408, 300)), w=1.5, alpha=166, head=False)
    caption(im, ["水厓 頻蹙不前而止"])


def s413(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i, y in enumerate((232, 268, 304)):
        w0 = 11 - i
        ink(d, bez((384 - w0, y), (382, y + 9), (384 + w0, y)), w=1.7, alpha=182 - i * 6, head=False)
        ink(d, bez((384 + w0, y), (386, y - 9), (384 - w0, y)), w=1.5, alpha=166 - i * 6, head=False)
    ink(d, [(352, 322), (420, 322)], w=1.5, alpha=152, head=False)
    caption(im, ["水小流也"])


def s414(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x in (356, 384, 412):
        ink(d, bez((x, 226), (x + 4, 270), (x, 314)), w=1.8, alpha=178, head=False)
    ink(d, [(344, 220), (424, 220)], w=1.5, alpha=160, head=False)
    ink(d, [(340, 320), (428, 320)], w=1.5, alpha=160, head=False)
    caption(im, ["水流澮澮也 方百里為巜"])

def s415(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i, x in enumerate((356, 384, 412)):
        ink(d, bez((x, 214), (x + 6, 260), (x, 316)), w=1.9, alpha=184 - i * 4, head=False)
    caption(im, ["貫穿通流水也"])

def s416(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((354, 318), (354, 268), (384, 250)), w=1.8, alpha=178, head=False)
    ink(d, bez((414, 318), (414, 268), (384, 250)), w=1.8, alpha=178, head=False)
    ink(d, [(344, 322), (424, 322)], w=1.6, alpha=168, head=False)
    for x in (368, 384, 400):
        ink(d, bez((x, 248), (x + 3, 282), (x, 316)), w=1.6, alpha=172, head=False)
    caption(im, ["水原也 象水流出成川形"])

def s417(im):
    d = ImageDraw.Draw(im, "RGBA")
    for cx in (352, 384, 416):
        ink(d, bez((cx - 14, 310), (cx - 14, 276), (cx, 264)), w=1.5, alpha=172, head=False)
        ink(d, bez((cx + 14, 310), (cx + 14, 276), (cx, 264)), w=1.5, alpha=172, head=False)
        ink(d, bez((cx, 264), (cx + 3, 292), (cx, 316)), w=1.5, alpha=176, head=False)
    caption(im, ["三泉也 闕"])

def s418(im):
    d = ImageDraw.Draw(im, "RGBA")
    _water(d, 384, 262, k=1.08, a=186)
    caption(im, ["長也 象水巠理之長"])


def s419(im):
    d = ImageDraw.Draw(im, "RGBA")
    _water(d, 384, 258, k=1.05, a=182, flip=True)
    caption(im, ["水之衺流別也 从反永"])

def s420(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 两山夹水，水自口出
    ink(d, bez((338, 322), (348, 250), (376, 226)), w=1.7, alpha=164, head=False)
    ink(d, bez((430, 322), (420, 250), (392, 226)), w=1.7, alpha=164, head=False)
    for x in (372, 384, 396):
        ink(d, bez((x, 240), (x + 3, 278), (x, 316)), w=1.7, alpha=180, head=False)
    ink(d, [(330, 326), (438, 326)], w=1.5, alpha=152, head=False)
    caption(im, ["泉出通川為谷"])


def _bird(d, cx, cy, k=1.0, a=182, up=True):
    # 身
    ink(d, bez((cx - 26 * k, cy), (cx, cy - 10 * k), (cx + 26 * k, cy)), w=1.8, alpha=a, head=False)
    ink(d, bez((cx - 26 * k, cy), (cx, cy + 12 * k), (cx + 26 * k, cy)), w=1.7, alpha=a - 6, head=False)
    # 头与喙
    ell(d, cx + 28 * k, cy - 4 * k, 7 * k, 6 * k, w=1.6, alpha=a)
    ink(d, [(cx + 34 * k, cy - 4 * k), (cx + 42 * k, cy - 2 * k)], w=1.4, alpha=a - 10, head=False)
    # 翅
    sgn = -1 if up else 1
    ink(d, bez((cx - 4 * k, cy - 4 * k), (cx - 16 * k, cy + sgn * 34 * k), (cx + 6 * k, cy + sgn * 54 * k)), w=1.7, alpha=a - 4, head=False)
    ink(d, bez((cx + 4 * k, cy - 2 * k), (cx + 14 * k, cy + sgn * 30 * k), (cx + 28 * k, cy + sgn * 44 * k)), w=1.6, alpha=a - 10, head=False)
    # 尾
    ink(d, bez((cx - 26 * k, cy), (cx - 40 * k, cy + 14 * k), (cx - 52 * k, cy + 8 * k)), w=1.6, alpha=a - 8, head=False)

def s421(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 水凝之纹：冰裂
    ink(d, bez((352, 214), (384, 258), (352, 316)), w=1.7, alpha=178, head=False)
    ink(d, bez((416, 214), (384, 258), (416, 316)), w=1.7, alpha=178, head=False)
    ink(d, [(384, 200), (384, 330)], w=1.7, alpha=174, head=False)
    for p0, p1 in (((368, 244), (400, 244)), ((368, 276), (400, 276))):
        ink(d, [p0, p1], w=1.4, alpha=158, head=False)
    caption(im, ["凍也 象水凝之形"])

def s422(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 天横
    ink(d, [(320, 196), (448, 196)], w=1.7, alpha=166, head=False)
    # 冂 云
    ink(d, bez((340, 232), (340, 210), (384, 206)), w=1.7, alpha=174, head=False)
    ink(d, bez((428, 232), (428, 210), (384, 206)), w=1.7, alpha=174, head=False)
    ink(d, [(334, 236), (434, 236)], w=1.6, alpha=170, head=False)
    # 雨点
    for x in (356, 384, 412):
        ink(d, bez((x, 248), (x - 3, 284), (x, 320)), w=1.5, alpha=164, head=False)
    caption(im, ["水從雲下也 一象天 冂象雲"])

def s423(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((326, 286), (366, 232), (404, 246)), w=2.0, alpha=184, head=False)
    ink(d, bez((326, 286), (358, 312), (402, 306)), w=1.9, alpha=178, head=False)
    ink(d, bez((402, 306), (428, 300), (434, 268)), w=1.8, alpha=174, head=False)
    caption(im, ["山川气也 象雲回轉形"])


def _fish(d, cx, cy, k=1.0, a=182, flip=False):
    sg = -1 if flip else 1
    ink(d, bez((cx - 30 * k, cy), (cx + 6 * k, cy - 26 * k), (cx + 34 * k, cy)), w=1.8, alpha=a, head=False)
    ink(d, bez((cx - 30 * k, cy), (cx + 6 * k, cy + 26 * k), (cx + 34 * k, cy)), w=1.8, alpha=a, head=False)
    ink(d, bez((cx + 34 * k, cy), (cx + 28 * k, cy - 16 * k), (cx + 44 * k, cy - 22 * k)), w=1.6, alpha=a - 8, head=False)
    ink(d, bez((cx + 34 * k, cy), (cx + 28 * k, cy + 16 * k), (cx + 44 * k, cy + 22 * k)), w=1.6, alpha=a - 8, head=False)
    ell(d, cx - 24 * k, cy - 3 * k, 3 * k, 3 * k, w=1.4, alpha=a - 6)

def s424(im):
    d = ImageDraw.Draw(im, "RGBA")
    _fish(d, 384, 272, k=1.15, a=184)
    caption(im, ["水蟲也 象形 魚尾與燕尾相似"])

def s425(im):
    d = ImageDraw.Draw(im, "RGBA")
    _fish(d, 348, 236, k=0.86, a=176)
    _fish(d, 420, 306, k=0.86, a=176)
    caption(im, ["二魚也"])

def s426(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 身：自左首斜向右上
    ink(d, [(352, 282), (416, 258)], w=2.0, alpha=184, head=False)
    ell(d, 346, 284, 8, 7, w=1.6, alpha=178)
    ink(d, [(338, 286), (328, 288)], w=1.4, alpha=160, head=False)
    # 双翅：自肩斜上，长而外张
    ink(d, bez((382, 270), (368, 224), (334, 200)), w=1.8, alpha=180, head=False)
    ink(d, bez((384, 270), (400, 224), (434, 202)), w=1.8, alpha=180, head=False)
    # 枝尾：二尖向后（右下）
    ink(d, [(416, 258), (446, 276)], w=1.7, alpha=172, head=False)
    ink(d, [(416, 258), (452, 254)], w=1.7, alpha=172, head=False)
    ink(d, [(330, 300), (448, 288)], w=1.3, alpha=146, head=False)
    caption(im, ["玄鳥也 布翅枝尾"])


def s427(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 344, 226, 8, 7, w=1.6, alpha=178)
    ink(d, [(338, 220), (328, 204)], w=1.4, alpha=164, head=False)
    ink(d, [(350, 218), (358, 202)], w=1.4, alpha=164, head=False)
    ink(d, bez((352, 232), (368, 268), (394, 296)), w=2.0, alpha=184, head=False)
    ink(d, bez((394, 296), (418, 320), (430, 346)), w=2.0, alpha=182, head=False)
    for p0, p1 in (((374, 262), (358, 288)), ((396, 294), (416, 302)), ((412, 318), (396, 342)), ((428, 340), (446, 356))):
        ink(d, [p0, p1], w=1.5, alpha=162, head=False)
    caption(im, ["鱗蟲之長 能幽能明"])


def s428(im):
    d = ImageDraw.Draw(im, "RGBA")
    _bird(d, 384, 272, k=1.0, a=184, up=True)
    caption(im, ["鳥翥也 象形"])

def s429(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 220), (384, 248)], w=1.6, alpha=172, head=False)
    # 左羽
    ink(d, bez((384, 248), (360, 262), (342, 296)), w=2.0, alpha=184, head=False)
    ink(d, [(342, 296), (332, 306)], w=1.7, alpha=174, head=False)
    ink(d, [(342, 296), (350, 312)], w=1.7, alpha=174, head=False)
    # 右羽
    ink(d, bez((384, 248), (408, 262), (426, 296)), w=2.0, alpha=184, head=False)
    ink(d, [(426, 296), (436, 306)], w=1.7, alpha=174, head=False)
    ink(d, [(426, 296), (418, 312)], w=1.7, alpha=174, head=False)
    caption(im, ["違也 从飛下翅 取其相背"])


def s430(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 疾飞而羽不见：只余一影
    ink(d, bez((350, 300), (382, 258), (420, 216)), w=1.9, alpha=180, head=False)
    ink(d, bez((356, 306), (388, 264), (426, 222)), w=1.5, alpha=158, head=False)
    ell(d, 428, 210, 6, 5, w=1.4, alpha=160)
    caption(im, ["疾飛也 从飛而羽不見"])

def s431(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 玄鸟（燕）之形，形如乙
    ink(d, bez((348, 220), (384, 250), (348, 292)), w=1.9, alpha=182, head=False)
    ink(d, bez((348, 292), (384, 316), (424, 306)), w=1.9, alpha=180, head=False)
    ell(d, 344, 214, 7, 6, w=1.5, alpha=170)
    caption(im, ["玄鳥也 齊魯之間謂之乙"])

def s432(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(322, 202), (446, 202)], w=1.7, alpha=168, head=False)
    _bird(d, 376, 286, k=0.95, a=182, up=True)
    ink(d, [(326, 342), (450, 342)], w=1.4, alpha=148, head=False)
    caption(im, ["鳥飛上翔不下來也 一猶天也"])

def s433(im):
    d = ImageDraw.Draw(im, "RGBA")
    _bird(d, 384, 236, k=0.95, a=182, up=False)
    ink(d, [(316, 330), (452, 330)], w=1.7, alpha=170, head=False)
    caption(im, ["鳥飛从高下至地也 一猶地也"])

def s434(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 巢
    ink(d, bez((344, 316), (348, 276), (384, 270)), w=1.7, alpha=172, head=False)
    ink(d, bez((424, 316), (420, 276), (384, 270)), w=1.7, alpha=172, head=False)
    ink(d, [(336, 320), (432, 320)], w=1.5, alpha=158, head=False)
    for i in range(3):
        ink(d, [(356 + i * 14, 288), (368 + i * 14, 302)], w=1.3, alpha=150, head=False)
    # 鸟在上
    _bird(d, 384, 250, k=0.72, a=180, up=False)
    caption(im, ["鳥在巢上 日在西方而鳥棲"])

def s435(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(348, 216), (348, 316)], w=1.8, alpha=176, head=False)
    ink(d, [(348, 216), (428, 216)], w=1.8, alpha=176, head=False)
    ink(d, [(428, 216), (428, 316)], w=1.6, alpha=170, head=False)
    ink(d, [(340, 320), (436, 320)], w=1.5, alpha=156, head=False)
    for x, y in ((372, 248), (404, 248), (372, 288), (404, 288)):
        ell(d, x, y, 4, 4, w=1.3, alpha=152)
    caption(im, ["西方鹹地也 象鹽形"])

def s436(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 鹵（左）与監（右）
    ink(d, [(330, 224), (330, 312)], w=1.5, alpha=170, head=False)
    ink(d, [(330, 224), (372, 224)], w=1.5, alpha=170, head=False)
    ink(d, [(372, 224), (372, 312)], w=1.4, alpha=164, head=False)
    for x, y in ((344, 252), (360, 252), (344, 288), (360, 288)):
        ell(d, x, y, 3, 3, w=1.2, alpha=148)
    # 監：皿上人目
    ink(d, bez((398, 246), (398, 222), (426, 216)), w=1.5, alpha=170, head=False)
    ink(d, bez((454, 246), (454, 222), (426, 216)), w=1.5, alpha=170, head=False)
    ink(d, [(392, 250), (460, 250)], w=1.4, alpha=160, head=False)
    ink(d, [(388, 312), (388, 288)], w=1.4, alpha=158, head=False)
    ink(d, [(464, 312), (464, 288)], w=1.4, alpha=158, head=False)
    ink(d, [(382, 314), (470, 314)], w=1.4, alpha=156, head=False)
    caption(im, ["鹹也 从鹵監聲"])

def s437(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 半门
    ink(d, [(384, 208), (384, 330)], w=1.9, alpha=180, head=False)
    ink(d, [(384, 208), (332, 220)], w=1.8, alpha=176, head=False)
    ink(d, [(332, 220), (332, 330)], w=1.7, alpha=170, head=False)
    ink(d, [(332, 330), (384, 330)], w=1.5, alpha=158, head=False)
    ink(d, [(348, 258), (368, 258)], w=1.3, alpha=152, head=False)
    caption(im, ["護也 半門曰戶 象形"])


def s438(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 二扇门
    for x0, x1 in ((348, 384), (384, 420)):
        ink(d, [(x0, 214), (x1, 214)], w=1.7, alpha=176, head=False)
        ink(d, [(x0, 214), (x0, 330)], w=1.6, alpha=170, head=False)
        ink(d, [(x0, 268), (x1, 268)], w=1.5, alpha=164, head=False)
    ink(d, [(384, 214), (384, 330)], w=1.8, alpha=180, head=False)
    ink(d, [(330, 336), (438, 336)], w=1.5, alpha=152, head=False)
    caption(im, ["聞也 从二戶 象形"])

def s439(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 耳轮（外）
    ink(d, bez((390, 210), (352, 232), (350, 286)), w=1.9, alpha=182, head=False)
    ink(d, bez((350, 286), (352, 330), (386, 334)), w=1.9, alpha=182, head=False)
    ink(d, bez((386, 334), (418, 326), (420, 288)), w=1.9, alpha=182, head=False)
    ink(d, bez((420, 288), (418, 232), (390, 210)), w=1.9, alpha=182, head=False)
    # 耳中之软骨
    ink(d, bez((374, 238), (362, 276), (378, 300)), w=1.5, alpha=164, head=False)
    ink(d, [(376, 258), (404, 258)], w=1.4, alpha=156, head=False)
    caption(im, ["主聽也 象形"])


def s440(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 颐：上唇一横，下为颊弧
    ink(d, [(348, 238), (420, 238)], w=1.7, alpha=170, head=False)
    ink(d, bez((348, 238), (350, 300), (384, 320)), w=1.9, alpha=182, head=False)
    ink(d, bez((420, 238), (418, 300), (384, 320)), w=1.9, alpha=182, head=False)
    ink(d, [(366, 268), (402, 268)], w=1.5, alpha=162, head=False)
    ink(d, [(366, 292), (402, 292)], w=1.4, alpha=154, head=False)
    caption(im, ["𩔞也 象形"])


def s441(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 掌
    ink(d, [(352, 288), (416, 288)], w=1.8, alpha=178, head=False)
    ink(d, bez((352, 288), (350, 306), (360, 316)), w=1.6, alpha=168, head=False)
    ink(d, bez((416, 288), (418, 306), (408, 316)), w=1.6, alpha=168, head=False)
    ink(d, [(360, 316), (408, 316)], w=1.5, alpha=162, head=False)
    # 五指
    for i, x in enumerate((358, 374, 390, 406)):
        ink(d, [(x, 286), (x, 240 - (i % 2) * 8)], w=1.6, alpha=180 - i * 3, head=False)
    ink(d, [(422, 296), (446, 274)], w=1.6, alpha=170, head=False)
    caption(im, ["拳也 象形"])


def s442(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 206), (384, 330)], w=2.0, alpha=184, head=False)
    ink(d, [(360, 240), (414, 240)], w=1.5, alpha=160, head=False)
    for i in range(2):
        y = 252 + i * 26
        ink(d, bez((384, y), (362, y + 4), (348, y + 12)), w=1.5, alpha=164, head=False)
        ink(d, bez((384, y), (406, y + 4), (420, y + 12)), w=1.5, alpha=164, head=False)
    caption(im, ["背呂也 象脅肋形"])

def s443(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 妇人：跪坐敛手
    ell(d, 384, 216, 9, 9, w=1.6, alpha=176)
    ink(d, [(384, 226), (384, 276)], w=1.9, alpha=182, head=False)
    ink(d, bez((384, 240), (364, 262), (372, 284)), w=1.6, alpha=174, head=False)
    ink(d, bez((384, 240), (404, 262), (396, 284)), w=1.6, alpha=174, head=False)
    ink(d, bez((384, 276), (356, 300), (348, 322)), w=1.7, alpha=172, head=False)
    ink(d, bez((384, 276), (412, 300), (420, 322)), w=1.7, alpha=172, head=False)
    ink(d, [(336, 328), (432, 328)], w=1.4, alpha=150, head=False)
    caption(im, ["婦人也 象形"])

def s444(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 384, 216, 9, 9, w=1.6, alpha=176)
    ink(d, [(384, 226), (384, 276)], w=1.9, alpha=182, head=False)
    ink(d, bez((384, 240), (364, 262), (372, 284)), w=1.6, alpha=174, head=False)
    ink(d, bez((384, 240), (404, 262), (396, 284)), w=1.6, alpha=174, head=False)
    ink(d, bez((384, 276), (356, 300), (348, 322)), w=1.7, alpha=172, head=False)
    ink(d, bez((384, 276), (412, 300), (420, 322)), w=1.7, alpha=172, head=False)
    # 一横止之
    ink(d, [(336, 300), (432, 300)], w=1.9, alpha=184, head=False)
    caption(im, ["止之也 从女有奸之者"])

def s445(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 目形，旁有刃
    ink(d, bez((360, 250), (360, 296), (386, 306)), w=1.7, alpha=176, head=False)
    ink(d, bez((412, 250), (412, 296), (386, 306)), w=1.7, alpha=176, head=False)
    ink(d, [(354, 244), (418, 244)], w=1.6, alpha=168, head=False)
    ell(d, 386, 274, 5, 5, w=1.4, alpha=160)
    ink(d, [(430, 216), (446, 296)], w=1.7, alpha=172, head=False)
    ink(d, [(430, 216), (420, 210)], w=1.4, alpha=156, head=False)
    ink(d, [(340, 312), (452, 312)], w=1.4, alpha=150, head=False)
    caption(im, ["眾萌也 从古文之象"])

def s446(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((356, 210), (372, 270), (424, 330)), w=2.4, alpha=186, head=False)
    ink(d, [(336, 340), (444, 340)], w=1.4, alpha=148, head=False)
    caption(im, ["右戾也 象形"])

def s447(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(356, 216), (398, 320)], w=2.2, alpha=182, head=False)
    ink(d, bez((398, 320), (370, 332), (344, 322)), w=1.8, alpha=172, head=False)
    ink(d, [(344, 322), (338, 306)], w=1.6, alpha=160, head=False)
    ink(d, [(336, 338), (448, 338)], w=1.4, alpha=148, head=False)
    caption(im, ["曳也 象折木衺銳者形"])

def s448(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((424, 210), (408, 270), (356, 330)), w=2.4, alpha=186, head=False)
    ink(d, [(336, 340), (444, 340)], w=1.4, alpha=148, head=False)
    caption(im, ["流也 从反厂"])

def s449(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 山岸旁箸欲落之石
    ink(d, bez((330, 330), (344, 262), (384, 236)), w=1.7, alpha=166, head=False)
    ink(d, bez((384, 236), (424, 264), (440, 330)), w=1.7, alpha=166, head=False)
    ink(d, bez((366, 300), (382, 276), (404, 292)), w=1.6, alpha=176, head=False)
    ink(d, bez((404, 292), (392, 318), (370, 318)), w=1.5, alpha=166, head=False)
    caption(im, ["巴蜀名山岸脅之旁箸欲落者曰氏"])

def s450(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 氏形之石（上）
    ink(d, bez((350, 268), (382, 244), (416, 272)), w=1.7, alpha=172, head=False)
    ink(d, bez((416, 272), (396, 300), (356, 300)), w=1.6, alpha=166, head=False)
    # 下一横为地
    ink(d, [(330, 318), (438, 318)], w=2.0, alpha=186, head=False)
    caption(im, ["至也 从氏下箸一 一 地也"])


def s451(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 戈：横刃＋长柄
    ink(d, [(340, 226), (424, 226)], w=2.0, alpha=184, head=False)
    ink(d, [(340, 226), (330, 210)], w=1.6, alpha=168, head=False)
    ink(d, [(400, 232), (412, 330)], w=1.8, alpha=176, head=False)
    ink(d, [(412, 330), (398, 336)], w=1.5, alpha=158, head=False)
    ink(d, [(392, 258), (414, 288)], w=1.4, alpha=158, head=False)
    caption(im, ["平頭戟也 一橫之 象形"])

def s452(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 大斧：广刃＋柄
    ink(d, bez((330, 230), (384, 214), (420, 250)), w=2.0, alpha=182, head=False)
    ink(d, bez((420, 250), (382, 268), (334, 252)), w=1.9, alpha=174, head=False)
    ink(d, [(404, 264), (424, 336)], w=1.8, alpha=172, head=False)
    ink(d, [(384, 220), (392, 258)], w=1.5, alpha=160, head=False)
    caption(im, ["大斧也 从戈𠄌聲"])

def s453(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 我：戈在手，自谓
    ink(d, [(342, 232), (420, 232)], w=1.9, alpha=180, head=False)
    ink(d, [(342, 232), (332, 216)], w=1.5, alpha=166, head=False)
    ink(d, [(400, 238), (416, 330)], w=1.8, alpha=174, head=False)
    ink(d, [(386, 262), (408, 292)], w=1.4, alpha=158, head=False)
    ink(d, [(352, 300), (352, 240)], w=1.6, alpha=168, head=False)
    ink(d, [(352, 300), (388, 316)], w=1.4, alpha=154, head=False)
    caption(im, ["施身自謂也 从戈"])

def s454(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((356, 216), (392, 300), (368, 330)), w=2.2, alpha=184, head=False)
    ink(d, [(340, 338), (444, 338)], w=1.4, alpha=148, head=False)
    caption(im, ["鉤識也"])


def s455(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 琴：弧体，五弦，两端岳山龙龈
    ink(d, bez((330, 300), (384, 286), (438, 300)), w=2.0, alpha=182, head=False)
    ink(d, bez((330, 300), (384, 314), (438, 300)), w=1.7, alpha=166, head=False)
    for i in range(5):
        y0 = 292 - i * 3
        ink(d, bez((334, y0), (384, y0 - 4), (434, y0)), w=1.3, alpha=168 - i * 4, head=False)
    ink(d, [(332, 288), (332, 306)], w=1.5, alpha=158, head=False)
    ink(d, [(436, 288), (436, 306)], w=1.5, alpha=158, head=False)
    ink(d, [(360, 306), (360, 326)], w=1.3, alpha=146, head=False)
    ink(d, [(408, 306), (408, 326)], w=1.3, alpha=146, head=False)
    caption(im, ["禁也 練朱五弦 周加二弦"])


def s456(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 迟曲隐蔽：一横入而曲下
    ink(d, [(340, 226), (412, 226)], w=2.0, alpha=180, head=False)
    ink(d, bez((412, 226), (424, 282), (392, 316)), w=1.9, alpha=176, head=False)
    ink(d, bez((392, 316), (366, 330), (350, 312)), w=1.6, alpha=164, head=False)
    ink(d, [(336, 338), (444, 338)], w=1.4, alpha=146, head=False)
    caption(im, ["匿也 象遲曲隱蔽形"])

def s457(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 入而复曲：逃
    ink(d, [(360, 214), (390, 274)], w=1.9, alpha=176, head=False)
    ink(d, [(424, 214), (390, 274)], w=1.9, alpha=176, head=False)
    ink(d, bez((390, 274), (404, 312), (376, 330)), w=1.8, alpha=170, head=False)
    ink(d, [(336, 338), (444, 338)], w=1.4, alpha=146, head=False)
    caption(im, ["逃也 从入从乚"])

def s458(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 匸：上横左折，右下开口，中有藏物
    ink(d, [(348, 222), (426, 222)], w=1.9, alpha=178, head=False)
    ink(d, [(348, 222), (348, 314)], w=1.8, alpha=172, head=False)
    ink(d, [(348, 314), (392, 322)], w=1.6, alpha=162, head=False)
    ell(d, 402, 288, 12, 9, w=1.4, alpha=154)
    caption(im, ["衺徯有所俠藏也"])

def s459(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 匚：受物之器，右开口
    ink(d, [(346, 222), (426, 222)], w=2.0, alpha=180, head=False)
    ink(d, [(346, 222), (346, 320)], w=1.9, alpha=176, head=False)
    ink(d, [(346, 320), (426, 320)], w=1.9, alpha=176, head=False)
    ink(d, [(426, 320), (424, 258)], w=1.5, alpha=156, head=False)
    caption(im, ["受物之器 象形"])

def s460(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 曲：器曲受物
    ink(d, [(352, 240), (416, 240)], w=1.9, alpha=178, head=False)
    ink(d, [(352, 240), (348, 300)], w=1.8, alpha=172, head=False)
    ink(d, [(348, 300), (368, 314)], w=1.6, alpha=164, head=False)
    ink(d, [(416, 240), (420, 300)], w=1.8, alpha=172, head=False)
    ink(d, [(420, 300), (400, 314)], w=1.6, alpha=164, head=False)
    ink(d, [(368, 314), (400, 314)], w=1.5, alpha=158, head=False)
    ink(d, [(356, 276), (414, 276)], w=1.4, alpha=148, head=False)
    caption(im, ["象器曲受物之形"])

def s461(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 甾：缶，口大颈细
    ink(d, [(352, 236), (416, 236)], w=1.9, alpha=180, head=False)
    ink(d, [(352, 236), (362, 262)], w=1.7, alpha=170, head=False)
    ink(d, [(416, 236), (406, 262)], w=1.7, alpha=170, head=False)
    ink(d, bez((362, 262), (356, 306), (384, 322)), w=1.9, alpha=178, head=False)
    ink(d, bez((406, 262), (412, 306), (384, 322)), w=1.9, alpha=178, head=False)
    ink(d, [(384, 236), (384, 214)], w=1.4, alpha=152, head=False)
    caption(im, ["東楚名缶曰甾 象形"])

def s462(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 瓦：二瓦相覆，中有脊
    ink(d, bez((336, 268), (384, 236), (432, 268)), w=2.0, alpha=182, head=False)
    ink(d, bez((336, 268), (384, 292), (432, 268)), w=1.6, alpha=164, head=False)
    ink(d, bez((336, 302), (384, 274), (432, 302)), w=1.8, alpha=176, head=False)
    ink(d, bez((336, 302), (384, 326), (432, 302)), w=1.5, alpha=158, head=False)
    ink(d, [(384, 240), (384, 322)], w=1.3, alpha=148, head=False)
    caption(im, ["土器已燒之總名 象形"])


def s463(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 弓：弧弣两弰
    ink(d, bez((356, 210), (414, 274), (356, 340)), w=2.2, alpha=184, head=False)
    ink(d, [(356, 210), (348, 202)], w=1.4, alpha=156, head=False)
    ink(d, [(356, 340), (348, 348)], w=1.4, alpha=156, head=False)
    ink(d, [(384, 214), (384, 336)], w=1.3, alpha=148, head=False)
    caption(im, ["以近窮遠 古者揮作弓 象形"])

def s464(im):
    d = ImageDraw.Draw(im, "RGBA")
    for dx, a in ((-16, 178), (16, 168)):
        ink(d, bez((356 + dx, 212), (404 + dx, 274), (356 + dx, 336)), w=2.0, alpha=a, head=False)
    ink(d, [(340, 346), (440, 346)], w=1.3, alpha=144, head=False)
    caption(im, ["彊也 从二弓"])

def s465(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((350, 212), (406, 274), (350, 336)), w=2.1, alpha=182, head=False)
    ink(d, [(350, 212), (350, 336)], w=1.5, alpha=166, head=False)
    ink(d, [(350, 274), (384, 274)], w=1.3, alpha=150, head=False)
    ink(d, [(350, 212), (378, 272)], w=1.2, alpha=146, head=False)
    caption(im, ["弓弦也 从弓 象絲軫之形"])

def s466(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 系：束丝而下结
    ink(d, [(368, 236), (400, 236)], w=1.7, alpha=176, head=False)
    ink(d, [(368, 258), (400, 258)], w=1.6, alpha=168, head=False)
    ink(d, [(384, 236), (384, 300)], w=1.7, alpha=170, head=False)
    ink(d, bez((384, 300), (368, 314), (378, 328)), w=1.6, alpha=166, head=False)
    ink(d, bez((384, 300), (400, 314), (390, 328)), w=1.6, alpha=166, head=False)
    ink(d, [(378, 328), (390, 328)], w=1.4, alpha=154, head=False)
    ink(d, [(336, 344), (440, 344)], w=1.3, alpha=144, head=False)
    caption(im, ["繫也 从糸"])


def s467(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 束丝：中一束，上下各三歧
    ink(d, [(384, 240), (384, 300)], w=1.9, alpha=178, head=False)
    ink(d, [(366, 240), (402, 240)], w=1.5, alpha=158, head=False)
    ink(d, [(366, 300), (402, 300)], w=1.5, alpha=158, head=False)
    for dx in (-14, 0, 14):
        ink(d, [(384 + dx, 240), (384 + dx * 1.6, 214)], w=1.4, alpha=164, head=False)
        ink(d, [(384 + dx, 300), (384 + dx * 1.6, 326)], w=1.4, alpha=164, head=False)
    caption(im, ["細絲也 象束絲之形"])

def s468(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 素：缯一端，下三绺垂丝
    ink(d, [(336, 236), (432, 236)], w=2.0, alpha=180, head=False)
    ink(d, [(352, 236), (356, 328)], w=1.5, alpha=164, head=False)
    for i, (x, y2) in enumerate(((378, 336), (400, 330), (422, 322))):
        ink(d, bez((x, 240), (x + 4, (240 + y2) / 2), (x + 2, y2)), w=1.6, alpha=168 - i * 4, head=False)
    ink(d, [(352, 282), (426, 282)], w=1.3, alpha=148, head=False)
    caption(im, ["白緻繒也 从糸垂"])


def s469(im):
    d = ImageDraw.Draw(im, "RGBA")
    for cx in (360, 408):
        ink(d, [(cx - 10, 246), (cx + 10, 246)], w=1.4, alpha=164, head=False)
        ink(d, [(cx - 10, 292), (cx + 10, 292)], w=1.4, alpha=160, head=False)
        ink(d, [(cx, 246), (cx, 292)], w=1.5, alpha=172, head=False)
        for dx in (-8, 0, 8):
            ink(d, [(cx + dx, 246), (cx + dx * 1.5, 220)], w=1.3, alpha=160, head=False)
            ink(d, [(cx + dx, 292), (cx + dx * 1.5, 318)], w=1.3, alpha=160, head=False)
    ink(d, [(384, 260), (384, 280)], w=1.2, alpha=146, head=False)
    caption(im, ["蠶所吐也 从二糸"])


def s470(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 率：丝网上下其竿柄
    ink(d, [(384, 208), (384, 336)], w=1.9, alpha=178, head=False)
    ink(d, [(384, 208), (352, 200)], w=1.4, alpha=154, head=False)
    ink(d, [(384, 208), (416, 200)], w=1.4, alpha=154, head=False)
    for i, y in enumerate((240, 272, 304)):
        ink(d, [(356 + i * 3, y), (412 - i * 3, y)], w=1.5, alpha=168 - i * 4, head=False)
    ink(d, [(356, 240), (410, 304)], w=1.3, alpha=152, head=False)
    ink(d, [(412, 240), (358, 304)], w=1.3, alpha=152, head=False)
    caption(im, ["捕鳥畢也 象絲網上下其竿柄"])

def s471(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 蝮蛇卧而曲尾
    ink(d, bez((340, 292), (366, 268), (396, 286)), w=2.0, alpha=182, head=False)
    ink(d, bez((396, 286), (424, 300), (434, 322)), w=1.9, alpha=176, head=False)
    ink(d, bez((434, 322), (410, 334), (390, 322)), w=1.6, alpha=164, head=False)
    ink(d, [(340, 292), (330, 282)], w=1.6, alpha=160, head=False)
    ell(d, 340, 304, 5, 4, w=1.3, alpha=150)
    caption(im, ["一名蝮 博三寸 首大如擘指 象其臥形"])


def _snake(d, cx, cy, k=1.0, a=170, flip=False):
    x = -1 if flip else 1
    ink(d, bez((cx - 30*k*x, cy + 2*k), (cx - 6*k*x, cy - 12*k), (cx + 14*k*x, cy + 4*k)),
        w=1.8, alpha=a, head=False)
    ink(d, bez((cx + 14*k*x, cy + 4*k), (cx + 26*k*x, cy + 8*k), (cx + 30*k*x, cy - 6*k)),
        w=1.6, alpha=a-4, head=False)
    ink(d, [(cx - 30*k*x, cy + 2*k), (cx - 40*k*x, cy - 2*k)], w=1.6, alpha=a-6, head=False)
    ell(d, cx - 33*k*x, cy + 1*k, 3.2*k, 2.6*k, w=1.2, alpha=a-10)


def s472(im):
    d = ImageDraw.Draw(im, "RGBA")
    _snake(d, 368, 276, 1.0, 174)
    _snake(d, 404, 276, 1.0, 168, flip=True)
    ink(d, [(336, 306), (436, 306)], w=1.4, alpha=148, head=False)
    caption(im, ["蟲之總名也 从二虫 讀若昆"])

def s473(im):
    d = ImageDraw.Draw(im, "RGBA")
    _snake(d, 384, 246, 0.9, 174)
    _snake(d, 366, 288, 0.9, 168, flip=True)
    _snake(d, 402, 288, 0.9, 164)
    ink(d, [(336, 310), (436, 310)], w=1.4, alpha=146, head=False)
    caption(im, ["有足謂之蟲 無足謂之豸 从三虫"])

def s474(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 凡：外框
    ink(d, [(344, 236), (424, 236)], w=1.9, alpha=178, head=False)
    ink(d, [(352, 236), (352, 320)], w=1.7, alpha=168, head=False)
    ink(d, [(416, 236), (416, 320)], w=1.7, alpha=168, head=False)
    ink(d, [(352, 320), (416, 320)], w=1.6, alpha=162, head=False)
    # 中虫
    ink(d, bez((368, 298), (382, 270), (398, 286)), w=1.6, alpha=172, head=False)
    ink(d, bez((398, 286), (408, 296), (402, 308)), w=1.5, alpha=164, head=False)
    ink(d, [(336, 336), (440, 336)], w=1.4, alpha=146, head=False)
    caption(im, ["八風也 風動蟲生 故蟲八日而化"])

def s475(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 蛇曲垂尾
    ink(d, bez((340, 262), (372, 236), (404, 258)), w=2.0, alpha=180, head=False)
    ink(d, bez((404, 258), (430, 276), (426, 306)), w=1.9, alpha=172, head=False)
    ink(d, bez((426, 306), (404, 322), (386, 306)), w=1.6, alpha=162, head=False)
    ink(d, [(340, 262), (330, 254)], w=1.5, alpha=156, head=False)
    ell(d, 342, 268, 4, 3, w=1.2, alpha=148)
    caption(im, ["虫也 象冤曲垂尾形 上古草居患它"])

def s476(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 龟：背甲、头、四足、尾
    ink(d, bez((352, 292), (384, 240), (416, 292)), w=2.0, alpha=182, head=False)
    ink(d, bez((352, 292), (384, 318), (416, 292)), w=1.8, alpha=172, head=False)
    ink(d, bez((366, 262), (384, 274), (402, 262)), w=1.4, alpha=156, head=False)
    ink(d, [(424, 292), (438, 288)], w=1.6, alpha=158, head=False)
    ell(d, 440, 286, 4, 3, w=1.2, alpha=150)
    for x in (360, 378, 396, 412):
        ink(d, [(x, 316), (x, 330)], w=1.4, alpha=152, head=False)
    caption(im, ["舊也 外骨內肉者也 象足甲尾之形"])

def s477(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 黽：蛙，大口鼓腹
    ink(d, [(344, 250), (424, 250)], w=1.9, alpha=180, head=False)
    ink(d, bez((344, 250), (352, 292), (368, 306)), w=1.8, alpha=172, head=False)
    ink(d, bez((424, 250), (416, 292), (400, 306)), w=1.8, alpha=172, head=False)
    ink(d, [(368, 306), (400, 306)], w=1.5, alpha=158, head=False)
    for x in (352, 384, 416):
        ink(d, [(x, 306), (x - 6, 330)], w=1.4, alpha=150, head=False)
    ink(d, [(372, 274), (372, 292)], w=1.3, alpha=146, head=False)
    ink(d, [(396, 274), (396, 292)], w=1.3, alpha=146, head=False)
    caption(im, ["鼃黽也 象形 黽頭與它頭同"])

def s478(im):
    d = ImageDraw.Draw(im, "RGBA")
    for cx, cy in ((366, 288), (402, 288)):
        ink(d, bez((cx - 12, cy), (cx, cy - 20), (cx + 12, cy)), w=1.7, alpha=172, head=False)
        ink(d, bez((cx - 12, cy), (cx, cy + 20), (cx + 12, cy)), w=1.7, alpha=168, head=False)
    ink(d, [(336, 320), (436, 320)], w=1.4, alpha=146, head=False)
    caption(im, ["凡物無乳者卵生 象形"])

def s479(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(344, 262), (424, 262)], w=2.0, alpha=182, head=False)
    ink(d, [(344, 302), (424, 302)], w=2.0, alpha=182, head=False)
    caption(im, ["地之數也 从偶一"])

def s480(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(344, 306), (424, 306)], w=2.0, alpha=182, head=False)
    ink(d, [(344, 268), (424, 268)], w=1.8, alpha=174, head=False)
    ink(d, [(384, 268), (384, 250)], w=1.7, alpha=168, head=False)
    ink(d, [(384, 250), (372, 240)], w=1.4, alpha=152, head=False)
    ink(d, [(384, 250), (396, 240)], w=1.4, alpha=152, head=False)
    caption(im, ["地之吐生萬物者也 二象地之下地之中"])

def s481(im):
    d = ImageDraw.Draw(im, "RGBA")
    for cy, sc in ((318, 1.0), (278, 0.8), (244, 0.6)):
        w2 = 44 * sc
        ink(d, [(384 - w2, cy), (384 + w2, cy)], w=1.9, alpha=178, head=False)
        ink(d, [(384 - w2, cy - 18 * sc), (384 + w2, cy - 18 * sc)], w=1.6, alpha=164, head=False)
        ink(d, [(384 - w2 + 8, cy - 18 * sc), (384 - w2 + 8, cy)], w=1.4, alpha=152, head=False)
    caption(im, ["土高也 从三土"])

def s482(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(348, 300), (420, 300)], w=1.9, alpha=178, head=False)
    ink(d, bez((352, 300), (384, 268), (416, 300)), w=1.8, alpha=170, head=False)
    ink(d, [(384, 268), (384, 246)], w=1.5, alpha=158, head=False)
    ink(d, [(348, 308), (420, 308)], w=1.5, alpha=150, head=False)
    ink(d, [(370, 250), (398, 250)], w=1.4, alpha=152, head=False)
    caption(im, ["黏土也 从土从黃省"])

def s483(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 田
    ink(d, [(348, 244), (420, 244)], w=1.7, alpha=170, head=False)
    ink(d, [(348, 244), (348, 296)], w=1.7, alpha=170, head=False)
    ink(d, [(420, 244), (420, 296)], w=1.7, alpha=170, head=False)
    ink(d, [(348, 296), (420, 296)], w=1.7, alpha=170, head=False)
    ink(d, [(384, 244), (384, 296)], w=1.5, alpha=160, head=False)
    ink(d, [(348, 270), (420, 270)], w=1.5, alpha=160, head=False)
    # 土
    ink(d, [(348, 334), (420, 334)], w=1.9, alpha=178, head=False)
    ink(d, [(384, 334), (384, 308)], w=1.6, alpha=162, head=False)
    ink(d, [(368, 314), (400, 314)], w=1.4, alpha=152, head=False)
    caption(im, ["居也 从田从土"])

def s484(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 238), (428, 238)], w=1.9, alpha=178, head=False)
    ink(d, [(340, 316), (428, 316)], w=1.9, alpha=178, head=False)
    ink(d, [(340, 238), (340, 316)], w=1.9, alpha=178, head=False)
    ink(d, [(428, 238), (428, 316)], w=1.9, alpha=178, head=False)
    ink(d, [(384, 238), (384, 316)], w=1.6, alpha=164, head=False)
    ink(d, [(340, 277), (428, 277)], w=1.6, alpha=164, head=False)
    caption(im, ["陳也 樹穀曰田 象四囗十 阡陌之制"])

def s485(im):
    d = ImageDraw.Draw(im, "RGBA")
    for x0 in (336, 392):
        ink(d, [(x0, 252), (x0 + 44, 252)], w=1.7, alpha=172, head=False)
        ink(d, [(x0, 252), (x0, 304)], w=1.7, alpha=172, head=False)
        ink(d, [(x0 + 44, 252), (x0 + 44, 304)], w=1.7, alpha=172, head=False)
        ink(d, [(x0, 304), (x0 + 44, 304)], w=1.7, alpha=172, head=False)
        ink(d, [(x0 + 22, 252), (x0 + 22, 304)], w=1.4, alpha=158, head=False)
        ink(d, [(x0, 278), (x0 + 44, 278)], w=1.4, alpha=158, head=False)
    caption(im, ["比田也 从二田"])

def s486(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 田
    ink(d, [(348, 268), (420, 268)], w=1.7, alpha=172, head=False)
    ink(d, [(348, 332), (420, 332)], w=1.7, alpha=172, head=False)
    ink(d, [(348, 268), (348, 332)], w=1.7, alpha=172, head=False)
    ink(d, [(420, 268), (420, 332)], w=1.7, alpha=172, head=False)
    ink(d, [(384, 268), (384, 332)], w=1.4, alpha=158, head=False)
    ink(d, [(348, 300), (420, 300)], w=1.4, alpha=158, head=False)
    # 炗：光上出
    ink(d, [(384, 268), (384, 240)], w=1.5, alpha=160, head=False)
    ink(d, [(384, 240), (366, 226)], w=1.4, alpha=152, head=False)
    ink(d, [(384, 240), (402, 226)], w=1.4, alpha=152, head=False)
    ink(d, [(384, 226), (384, 214)], w=1.4, alpha=152, head=False)
    caption(im, ["地之色也 从田从炗 炗亦聲"])

def s487(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 244), (412, 244)], w=1.7, alpha=172, head=False)
    ink(d, [(340, 296), (412, 296)], w=1.7, alpha=172, head=False)
    ink(d, [(340, 244), (340, 296)], w=1.7, alpha=172, head=False)
    ink(d, [(412, 244), (412, 296)], w=1.7, alpha=172, head=False)
    ink(d, [(376, 244), (376, 296)], w=1.4, alpha=158, head=False)
    ink(d, [(340, 270), (412, 270)], w=1.4, alpha=158, head=False)
    # 力：筋形
    ink(d, bez((420, 240), (422, 288), (406, 314)), w=1.9, alpha=176, head=False)
    ink(d, bez((406, 314), (418, 322), (432, 306)), w=1.7, alpha=166, head=False)
    ink(d, [(420, 240), (412, 232)], w=1.4, alpha=152, head=False)
    caption(im, ["丈夫也 从田从力 言男用力於田也"])

def s488(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((360, 236), (374, 288), (402, 314)), w=2.1, alpha=182, head=False)
    ink(d, bez((402, 314), (420, 326), (438, 306)), w=1.9, alpha=174, head=False)
    ink(d, [(360, 236), (350, 226)], w=1.5, alpha=158, head=False)
    ink(d, [(336, 340), (444, 340)], w=1.4, alpha=146, head=False)
    caption(im, ["筋也 象人筋之形 治功曰力 能圉大災"])


def s489(im):
    d = ImageDraw.Draw(im, "RGBA")
    for dx, a in ((-34, 176), (0, 170), (34, 164)):
        ink(d, bez((384 + dx, 236), (376 + dx, 286), (404 + dx, 314)), w=1.8, alpha=a, head=False)
        ink(d, bez((404 + dx, 314), (420 + dx, 324), (434 + dx, 304)), w=1.6, alpha=a-6, head=False)
        ink(d, [(384 + dx, 236), (376 + dx, 226)], w=1.4, alpha=a-12, head=False)
    ink(d, [(336, 336), (444, 336)], w=1.4, alpha=146, head=False)
    caption(im, ["同力也 从三力"])


def s490(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 土中二注，上为今（倒口）
    ink(d, [(336, 300), (432, 300)], w=1.9, alpha=178, head=False)
    ink(d, bez((356, 300), (384, 274), (412, 300)), w=1.7, alpha=168, head=False)
    ell(d, 366, 288, 4, 4, w=1.3, alpha=156)
    ell(d, 402, 288, 4, 4, w=1.3, alpha=156)
    # 今声：上倒口，下短横
    ink(d, [(370, 246), (398, 246)], w=1.6, alpha=164, head=False)
    ink(d, [(370, 246), (362, 232)], w=1.4, alpha=156, head=False)
    ink(d, [(398, 246), (406, 232)], w=1.4, alpha=156, head=False)
    ink(d, [(372, 262), (396, 262)], w=1.4, alpha=152, head=False)
    caption(im, ["五色金也 黃為之長 久薶不生衣 从土"])

def s491(im):
    d = ImageDraw.Draw(im, "RGBA")
    for dx in (-24, 24):
        ink(d, [(384 + dx, 222), (384 + dx, 320)], w=1.9, alpha=176, head=False)
        ink(d, [(384 + dx - 14, 320), (384 + dx + 14, 320)], w=1.5, alpha=156, head=False)
        ink(d, [(384 + dx, 222), (384, 222)], w=1.4, alpha=152, head=False)
    ink(d, [(348, 222), (420, 222)], w=1.7, alpha=164, head=False)
    caption(im, ["平也 象二干對構 上平也"])

def s492(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 勺：曲柄，中有实
    ink(d, bez((340, 238), (368, 262), (388, 296)), w=1.9, alpha=176, head=False)
    ink(d, bez((388, 296), (404, 322), (426, 300)), w=1.8, alpha=170, head=False)
    ink(d, bez((426, 300), (416, 268), (386, 262)), w=1.6, alpha=160, head=False)
    ell(d, 396, 288, 5, 4, w=1.3, alpha=154)
    caption(im, ["挹取也 象形 中有實 與包同意"])

def s493(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 几：面与二足
    ink(d, [(348, 250), (420, 250)], w=1.9, alpha=178, head=False)
    ink(d, [(352, 250), (346, 320)], w=1.7, alpha=168, head=False)
    ink(d, [(416, 250), (422, 320)], w=1.7, alpha=168, head=False)
    ink(d, [(346, 320), (360, 320)], w=1.4, alpha=152, head=False)
    ink(d, [(422, 320), (408, 320)], w=1.4, alpha=152, head=False)
    caption(im, ["踞几也 象形"])

def s494(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(348, 246), (420, 246)], w=1.8, alpha=174, head=False)
    ink(d, [(348, 246), (348, 322)], w=1.7, alpha=166, head=False)
    ink(d, [(420, 246), (420, 322)], w=1.7, alpha=166, head=False)
    ink(d, [(348, 276), (420, 276)], w=1.5, alpha=158, head=False)
    ink(d, [(348, 298), (420, 298)], w=1.5, alpha=158, head=False)
    ink(d, [(336, 330), (432, 330)], w=1.5, alpha=150, head=False)
    caption(im, ["薦也 从几 足有二橫 一其下地也"])

def s495(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((342, 236), (352, 300), (330, 320)), w=1.8, alpha=172, head=False)
    ink(d, bez((418, 236), (408, 300), (430, 320)), w=1.8, alpha=172, head=False)
    ink(d, [(342, 236), (418, 236)], w=1.9, alpha=178, head=False)
    ink(d, [(384, 236), (384, 318)], w=1.6, alpha=162, head=False)
    caption(im, ["斫木斧也 象形"])

def s496(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 斗：口大，有柄
    ink(d, [(356, 252), (404, 252)], w=1.8, alpha=176, head=False)
    ink(d, [(356, 252), (352, 306)], w=1.7, alpha=168, head=False)
    ink(d, [(404, 252), (408, 306)], w=1.7, alpha=168, head=False)
    ink(d, [(352, 306), (408, 306)], w=1.6, alpha=162, head=False)
    ink(d, [(404, 262), (440, 240)], w=1.8, alpha=170, head=False)
    caption(im, ["十升也 象形 有柄"])

def s497(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 矛：刺在上，柄在下，旁有钩
    ink(d, [(384, 214), (384, 330)], w=1.8, alpha=174, head=False)
    ink(d, [(384, 214), (372, 236)], w=1.6, alpha=162, head=False)
    ink(d, [(384, 214), (396, 236)], w=1.6, alpha=162, head=False)
    ink(d, [(384, 250), (404, 274)], w=1.4, alpha=154, head=False)
    ink(d, [(384, 250), (364, 274)], w=1.4, alpha=154, head=False)
    ink(d, [(384, 330), (376, 340)], w=1.4, alpha=148, head=False)
    caption(im, ["酋矛也 長二丈 象形"])

def s498(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 384, 288, 26, 26, w=1.9, alpha=180)
    ell(d, 384, 288, 9, 9, w=1.5, alpha=164)
    ink(d, [(384, 262), (384, 314)], w=1.3, alpha=152, head=False)
    ink(d, [(358, 288), (410, 288)], w=1.3, alpha=152, head=False)
    ink(d, [(384, 220), (384, 262)], w=1.6, alpha=160, head=False)
    ink(d, [(360, 232), (408, 232)], w=1.5, alpha=154, head=False)
    caption(im, ["輿輪之總名 夏后時奚仲所造 象形"])

def s499(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((340, 314), (384, 258), (428, 314)), w=1.9, alpha=176, head=False)
    ink(d, bez((352, 322), (384, 288), (416, 322)), w=1.5, alpha=156, head=False)
    ink(d, [(332, 330), (436, 330)], w=1.4, alpha=146, head=False)
    caption(im, ["小阜也 象形"])

def s500(im):
    d = ImageDraw.Draw(im, "RGBA")
    for i, (y0, wd) in enumerate(((300, 48), (268, 40), (240, 32))):
        ink(d, [(384 - wd, y0), (384 + wd, y0)], w=1.9, alpha=178 - i * 4, head=False)
        ink(d, [(384, y0 + 14), (384 - wd, y0 + 14)], w=1.4, alpha=156, head=False)
        ink(d, [(384, y0 + 14), (384 + wd, y0 + 14)], w=1.4, alpha=156, head=False)
        ink(d, [(384, y0), (384, y0 - 22)], w=1.4, alpha=150, head=False)
    caption(im, ["大陸也 山無石者 象形"])

def s501(im):
    d = ImageDraw.Draw(im, "RGBA")
    for cx in (348, 420):
        for i, (y0, wd) in enumerate(((310, 22), (282, 18), (258, 14))):
            ink(d, [(cx - wd, y0), (cx + wd, y0)], w=1.7, alpha=176 - i * 5, head=False)
            ink(d, [(cx, y0 + 12), (cx - wd, y0 + 12)], w=1.3, alpha=156, head=False)
            ink(d, [(cx, y0 + 12), (cx + wd, y0 + 12)], w=1.3, alpha=156, head=False)
    ink(d, [(384, 250), (384, 320)], w=1.2, alpha=132, head=False)
    caption(im, ["兩阜之閒也 从二阜"])

def s502(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 坺土累为墙：三块相叠
    for i, (y0, dx) in enumerate(((300, 0), (272, -12), (272, 12), (246, 0))):
        pass
    ink(d, [(352, 316), (416, 316)], w=1.7, alpha=172, head=False)
    ink(d, [(352, 316), (352, 294)], w=1.5, alpha=160, head=False)
    ink(d, [(416, 316), (416, 294)], w=1.5, alpha=160, head=False)
    ink(d, [(352, 294), (416, 294)], w=1.6, alpha=164, head=False)
    ink(d, [(336, 292), (404, 292)], w=1.6, alpha=166, head=False)
    ink(d, [(336, 292), (336, 270)], w=1.4, alpha=156, head=False)
    ink(d, [(404, 292), (404, 270)], w=1.4, alpha=156, head=False)
    ink(d, [(336, 270), (404, 270)], w=1.5, alpha=160, head=False)
    ink(d, [(364, 268), (432, 268)], w=1.5, alpha=160, head=False)
    ink(d, [(364, 268), (364, 246)], w=1.3, alpha=152, head=False)
    ink(d, [(432, 268), (432, 246)], w=1.3, alpha=152, head=False)
    ink(d, [(364, 246), (432, 246)], w=1.5, alpha=158, head=False)
    caption(im, ["絫坺土為牆壁 象形"])

def s503(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 238), (428, 238)], w=1.9, alpha=178, head=False)
    ink(d, [(340, 238), (340, 316)], w=1.8, alpha=172, head=False)
    ink(d, [(340, 316), (428, 316)], w=1.8, alpha=172, head=False)
    ink(d, [(428, 238), (428, 316)], w=1.8, alpha=172, head=False)
    ink(d, [(384, 238), (384, 316)], w=1.6, alpha=164, head=False)
    ink(d, [(340, 277), (428, 277)], w=1.6, alpha=164, head=False)
    caption(im, ["陰數也 象四分之形"])

def s504(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 宁：上覆，中贮物
    ink(d, [(348, 252), (420, 252)], w=1.8, alpha=176, head=False)
    ink(d, [(348, 252), (348, 318)], w=1.7, alpha=168, head=False)
    ink(d, [(420, 252), (420, 318)], w=1.7, alpha=168, head=False)
    ink(d, [(348, 318), (420, 318)], w=1.6, alpha=162, head=False)
    ink(d, [(348, 252), (384, 232)], w=1.5, alpha=156, head=False)
    ink(d, [(420, 252), (384, 232)], w=1.5, alpha=156, head=False)
    ink(d, [(368, 272), (402, 272)], w=1.4, alpha=152, head=False)
    ink(d, [(384, 272), (384, 306)], w=1.4, alpha=150, head=False)
    caption(im, ["辨積物也 象形"])

def s505(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 四线连缀
    for y in (244, 272, 300):
        for x0 in (352, 400):
            ink(d, [(x0, y), (x0 + 24, y)], w=1.6, alpha=168, head=False)
    ink(d, [(352, 236), (352, 308)], w=1.5, alpha=160, head=False)
    ink(d, [(424, 236), (424, 308)], w=1.5, alpha=160, head=False)
    ink(d, [(376, 244), (376, 300)], w=1.3, alpha=148, head=False)
    ink(d, [(400, 244), (400, 300)], w=1.3, alpha=148, head=False)
    caption(im, ["綴聯也 象形"])


def s506(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 局背之人：侧影，背弓而首俯
    ink(d, bez((328, 322), (346, 252), (392, 224)), w=1.9, alpha=176, head=False)
    ink(d, bez((392, 224), (424, 258), (416, 316)), w=1.9, alpha=172, head=False)
    ell(d, 396, 214, 15, 13, w=1.7, alpha=168)
    ink(d, [(352, 262), (372, 286)], w=1.4, alpha=156, head=False)
    ink(d, [(328, 322), (312, 334)], w=1.4, alpha=148, head=False)
    ink(d, [(416, 316), (432, 330)], w=1.4, alpha=148, head=False)
    ink(d, [(316, 336), (440, 336)], w=1.4, alpha=144, head=False)
    caption(im, ["醜也 象人局背之形 賈侍中說以為次弟也"])

def s507(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 240), (432, 240)], w=1.9, alpha=178, head=False)
    ink(d, [(340, 320), (428, 320)], w=1.9, alpha=176, head=False)
    ink(d, [(356, 252), (412, 308)], w=1.7, alpha=164, head=False)
    ink(d, [(412, 252), (356, 308)], w=1.7, alpha=164, head=False)
    caption(im, ["五行也 从二 陰陽在天地閒交午也"])

def s508(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 232), (356, 274)], w=1.7, alpha=170, head=False)
    ink(d, [(384, 232), (412, 274)], w=1.7, alpha=170, head=False)
    ink(d, [(384, 236), (384, 272)], w=1.5, alpha=158, head=False)
    ink(d, [(360, 288), (384, 320)], w=1.7, alpha=166, head=False)
    ink(d, [(408, 288), (384, 320)], w=1.7, alpha=166, head=False)
    caption(im, ["易之數 陰變於六 正於八 从入从八"])

def s509(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 262), (432, 262)], w=1.9, alpha=176, head=False)
    ink(d, [(384, 262), (378, 320)], w=1.7, alpha=166, head=False)
    ink(d, [(378, 320), (392, 330)], w=1.5, alpha=156, head=False)
    caption(im, ["陽之正也 从一 微陰从中衺出也"])

def s510(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((344, 232), (352, 296), (396, 322)), w=1.9, alpha=176, head=False)
    ink(d, bez((396, 322), (424, 314), (428, 286)), w=1.8, alpha=170, head=False)
    ink(d, [(428, 286), (414, 258)], w=1.6, alpha=160, head=False)
    caption(im, ["陽之變也 象其屈曲究盡之形"])

def s511(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 兽足印：掌与四趾
    ell(d, 384, 296, 26, 20, w=1.8, alpha=174)
    for dx, dy in ((-30, -14), (-10, -22), (12, -22), (30, -12)):
        ell(d, 384 + dx, 296 + dy, 7, 7, w=1.5, alpha=160)
    ink(d, [(300, 336), (466, 336)], w=1.4, alpha=146, head=False)
    caption(im, ["獸足蹂地也 象形 九聲"])

def s512(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((330, 250), (384, 232), (438, 250)), w=1.8, alpha=172, head=False)
    ell(d, 344, 240, 9, 13, w=1.5, alpha=162)
    ell(d, 424, 240, 9, 13, w=1.5, alpha=162)
    ink(d, [(384, 250), (384, 300)], w=1.6, alpha=160, head=False)
    for dx in (-40, -14, 14, 40):
        ink(d, [(384 + dx, 300), (384 + dx, 330)], w=1.5, alpha=154, head=False)
    ink(d, [(300, 334), (468, 334)], w=1.4, alpha=144, head=False)
    caption(im, ["㹌也 象耳頭足蹂地之形"])

def s513(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(320, 314), (448, 314)], w=1.5, alpha=150, head=False)
    ink(d, [(384, 314), (384, 262)], w=1.7, alpha=164, head=False)
    ink(d, bez((384, 262), (362, 240), (348, 248)), w=1.5, alpha=158, head=False)
    ink(d, bez((384, 262), (406, 240), (420, 248)), w=1.5, alpha=158, head=False)
    ink(d, [(352, 262), (416, 262)], w=1.9, alpha=176, head=False)
    ink(d, [(352, 262), (364, 244)], w=1.5, alpha=158, head=False)
    ink(d, [(416, 262), (404, 244)], w=1.5, alpha=158, head=False)
    caption(im, ["東方之孟 陽气萌動 从木戴孚甲之象"])

def s514(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(324, 320), (444, 320)], w=1.5, alpha=148, head=False)
    ink(d, bez((368, 320), (356, 262), (392, 232)), w=1.9, alpha=176, head=False)
    ink(d, bez((392, 232), (418, 258), (406, 286)), w=1.8, alpha=168, head=False)
    caption(im, ["象春艸木冤曲而出 陰气尚彊 其出乙乙也"])

def s515(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 一入冂：象人肩
    ink(d, [(338, 244), (430, 244)], w=1.8, alpha=174, head=False)
    ink(d, [(350, 252), (350, 316)], w=1.7, alpha=166, head=False)
    ink(d, [(418, 252), (418, 316)], w=1.7, alpha=166, head=False)
    ink(d, [(350, 316), (418, 316)], w=1.5, alpha=156, head=False)
    ink(d, [(384, 244), (384, 274)], w=1.5, alpha=156, head=False)
    caption(im, ["位南方 萬物成 炳然 从一入冂 丙承乙 象人肩"])

def s516(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(340, 246), (428, 246)], w=1.9, alpha=176, head=False)
    ink(d, [(384, 246), (384, 320)], w=1.9, alpha=172, head=False)
    ink(d, [(370, 320), (398, 320)], w=1.5, alpha=154, head=False)
    caption(im, ["夏時萬物皆丁實 象形 丁承丙 象人心"])

def s517(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 六甲五龙相拘绞：交绞之纹
    ink(d, [(356, 240), (412, 300)], w=1.8, alpha=172, head=False)
    ink(d, [(412, 240), (356, 300)], w=1.8, alpha=172, head=False)
    ink(d, [(384, 226), (384, 316)], w=1.6, alpha=160, head=False)
    ink(d, bez((340, 268), (384, 254), (428, 268)), w=1.5, alpha=152, head=False)
    ink(d, bez((340, 296), (384, 310), (428, 296)), w=1.5, alpha=152, head=False)
    caption(im, ["中宮也 象六甲五龍相拘絞 戊承丁 象人脅"])

def s518(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 万物辟藏诎形：回曲藏形
    ink(d, bez((348, 240), (336, 300), (384, 314)), w=1.9, alpha=176, head=False)
    ink(d, bez((384, 314), (424, 300), (412, 262)), w=1.8, alpha=170, head=False)
    ink(d, bez((412, 262), (398, 236), (372, 240)), w=1.6, alpha=160, head=False)
    ink(d, [(372, 240), (384, 252)], w=1.4, alpha=152, head=False)
    caption(im, ["中宮也 象萬物辟藏詘形 己承戊 象人腹"])

def s519(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(334, 272), (352, 300), (410, 300)], w=1.9, alpha=174, head=False)
    ink(d, bez((334, 272), (350, 240), (398, 248)), w=1.8, alpha=168, head=False)
    ink(d, [(398, 248), (418, 240)], w=1.6, alpha=160, head=False)
    ink(d, [(418, 240), (408, 254)], w=1.4, alpha=152, head=False)
    ink(d, bez((410, 300), (438, 292), (444, 268)), w=1.6, alpha=156, head=False)
    ell(d, 404, 252, 4, 4, w=1.3, alpha=154)
    caption(im, ["蟲也 或曰食象蛇 象形"])

def s520(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 庚庚有实：穗垂实，中象人脐
    ink(d, [(384, 222), (384, 300)], w=1.7, alpha=168, head=False)
    for i, (dx, y0) in enumerate(((-30, 236), (-16, 240), (16, 240), (30, 236))):
        ink(d, bez((384, y0), (384 + dx, y0 + 20), (384 + dx, y0 + 46)), w=1.5, alpha=156, head=False)
        ell(d, 384 + dx, y0 + 50, 4, 6, w=1.3, alpha=150)
    ink(d, [(368, 306), (400, 306)], w=1.5, alpha=154, head=False)
    ink(d, [(360, 326), (408, 326)], w=1.6, alpha=158, head=False)
    caption(im, ["位西方 象秋時萬物庚庚有實也 庚承己 象人臍"])

def s521(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 从一从䇂：一为阳，䇂为罪——“辛”之形，载罪之刃
    ink(d, [(338, 232), (430, 232)], w=1.6, alpha=158, head=False)
    ink(d, [(384, 232), (384, 244)], w=1.6, alpha=158, head=False)
    ink(d, [(356, 250), (412, 250)], w=1.8, alpha=172, head=False)
    ink(d, [(368, 250), (368, 262)], w=1.4, alpha=154, head=False)
    ink(d, [(400, 250), (400, 262)], w=1.4, alpha=154, head=False)
    ink(d, [(384, 262), (384, 326)], w=1.9, alpha=176, head=False)
    ink(d, [(352, 296), (416, 296)], w=1.6, alpha=162, head=False)
    ink(d, [(352, 326), (416, 326)], w=1.5, alpha=156, head=False)
    caption(im, ["秋時萬物成而孰 金剛 味辛 辛痛即泣出 从一从䇂 䇂辠也"])


def s522(im):
    d = ImageDraw.Draw(im, "RGBA")
    for cx in (344, 424):
        k = 0.86
        ink(d, [(cx - 34 * k, 240), (cx + 34 * k, 240)], w=1.6, alpha=168, head=False)
        ink(d, [(cx, 240), (cx, 252)], w=1.4, alpha=152, head=False)
        ink(d, [(cx - 22 * k, 258), (cx + 22 * k, 258)], w=1.6, alpha=166, head=False)
        ink(d, [(cx - 12 * k, 258), (cx - 12 * k, 270)], w=1.3, alpha=150, head=False)
        ink(d, [(cx + 12 * k, 258), (cx + 12 * k, 270)], w=1.3, alpha=150, head=False)
        ink(d, [(cx, 270), (cx, 322)], w=1.7, alpha=172, head=False)
        ink(d, [(cx - 24 * k, 300), (cx + 24 * k, 300)], w=1.5, alpha=160, head=False)
        ink(d, [(cx - 24 * k, 322), (cx + 24 * k, 322)], w=1.4, alpha=154, head=False)
    caption(im, ["辠之兩辠也 从二辛"])


def s523(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 象人褢任：侧人腹前抱持，下承胫
    ink(d, [(336, 320), (344, 250), (378, 226)], w=1.9, alpha=176, head=False)
    ink(d, bez((378, 226), (404, 254), (398, 318)), w=1.8, alpha=170, head=False)
    ell(d, 372, 216, 14, 12, w=1.6, alpha=166)
    ell(d, 372, 288, 15, 14, w=1.5, alpha=160)
    ink(d, [(350, 268), (372, 288)], w=1.4, alpha=152, head=False)
    ink(d, [(392, 272), (372, 288)], w=1.4, alpha=152, head=False)
    ink(d, [(340, 320), (340, 338)], w=1.5, alpha=150, head=False)
    ink(d, [(398, 318), (398, 338)], w=1.5, alpha=150, head=False)
    caption(im, ["位北方也 陰極陽生 象人褢任之形 壬承辛 象人脛"])

def s524(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 384, 292, 20, 16, w=1.7, alpha=170)
    for sx, sy, ex, ey in ((330, 226, 366, 282), (438, 226, 402, 282), (330, 320, 366, 302), (438, 320, 402, 302)):
        ink(d, bez((sx, sy), ((sx + ex) / 2 + (6 if sx < 384 else -6), (sy + ey) / 2), (ex, ey)), w=1.6, alpha=160, head=False)
    ink(d, [(318, 334), (450, 334)], w=1.4, alpha=146, head=False)
    caption(im, ["冬時水土平 可揆度也 象水從四方流入地中之形 癸承壬 象人足"])

def s525(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 384, 240, 22, 20, w=1.8, alpha=174)
    ink(d, bez((384, 262), (376, 296), (364, 316)), w=1.6, alpha=160, head=False)
    ink(d, [(364, 232), (338, 214)], w=1.6, alpha=162, head=False)
    ink(d, [(404, 232), (430, 214)], w=1.6, alpha=162, head=False)
    ink(d, [(300, 330), (468, 330)], w=1.4, alpha=146, head=False)
    caption(im, ["十一月 陽气動 萬物滋 人以為偁 象形"])

def s526(im):
    d = ImageDraw.Draw(im, "RGBA")
    ell(d, 384, 248, 19, 17, w=1.8, alpha=174)
    ink(d, bez((384, 266), (378, 300), (396, 320)), w=1.7, alpha=166, head=False)
    ink(d, [(300, 330), (468, 330)], w=1.4, alpha=146, head=False)
    caption(im, ["尦也 从子無臂 象形"])

def s527(im):
    d = ImageDraw.Draw(im, "RGBA")
    for cx in (318, 384, 450):
        ell(d, cx, 262, 15, 14, w=1.6, alpha=168)
        ink(d, bez((cx, 276), (cx - 6, 300), (cx - 2, 318)), w=1.4, alpha=156, head=False)
        ink(d, [(cx - 14, 254), (cx - 26, 244)], w=1.3, alpha=152, head=False)
        ink(d, [(cx + 14, 254), (cx + 26, 244)], w=1.3, alpha=152, head=False)
    ink(d, [(286, 330), (482, 330)], w=1.4, alpha=144, head=False)
    caption(im, ["謹也 从三子"])

def s528(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 到子：倒子，头朝下
    ell(d, 384, 310, 20, 18, w=1.8, alpha=174)
    ink(d, bez((384, 292), (378, 262), (390, 240)), w=1.7, alpha=166, head=False)
    ink(d, [(352, 248), (366, 232)], w=1.5, alpha=158, head=False)
    ink(d, [(416, 248), (402, 232)], w=1.5, alpha=158, head=False)
    caption(im, ["不順忽出也 从到子 易曰突如其來如"])

def s529(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 象手之形
    ink(d, [(360, 316), (408, 316)], w=1.8, alpha=174, head=False)
    ink(d, [(360, 316), (354, 286)], w=1.6, alpha=162, head=False)
    for i, dx in enumerate((-14, 0, 14)):
        ink(d, [(384 + dx, 316), (374 + dx, 268 + i * 4)], w=1.5, alpha=158, head=False)
    ink(d, [(408, 316), (424, 292)], w=1.5, alpha=156, head=False)
    ink(d, [(330, 332), (440, 332)], w=1.4, alpha=146, head=False)
    caption(im, ["紐也 十二月 萬物動 用事 象手之形"])

def s530(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 宀不达：屋覆其上，阳气在下欲上出
    ink(d, [(324, 250), (384, 220)], w=1.9, alpha=176, head=False)
    ink(d, [(384, 220), (444, 250)], w=1.9, alpha=176, head=False)
    ink(d, [(324, 250), (324, 272)], w=1.5, alpha=156, head=False)
    ink(d, [(444, 250), (444, 272)], w=1.5, alpha=156, head=False)
    for dx, a in ((-26, 172), (0, 176), (26, 168)):
        ink(d, bez((384 + dx, 318), (378 + dx, 288), (394 + dx, 268)), w=1.6, alpha=a, head=False)
    ink(d, [(320, 326), (448, 326)], w=1.4, alpha=146, head=False)
    caption(im, ["髕也 正月 陽气動 去黃泉 欲上出 陰尚彊 象宀不達"])

def s531(im):
    d = ImageDraw.Draw(im, "RGBA")
    # 象开门之形
    ink(d, [(340, 232), (340, 322)], w=1.8, alpha=174, head=False)
    ink(d, [(428, 232), (428, 322)], w=1.8, alpha=174, head=False)
    ink(d, [(340, 232), (358, 246)], w=1.5, alpha=158, head=False)
    ink(d, [(340, 322), (358, 308)], w=1.5, alpha=158, head=False)
    ink(d, [(428, 232), (410, 246)], w=1.5, alpha=158, head=False)
    ink(d, [(428, 322), (410, 308)], w=1.5, alpha=158, head=False)
    ink(d, [(330, 330), (438, 330)], w=1.4, alpha=146, head=False)
    caption(im, ["冒也 二月 萬物冒地而出 象開門之形 故二月為天門"])

def s532(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(316, 320), (452, 320)], w=1.5, alpha=150, head=False)
    ink(d, [(384, 320), (384, 250)], w=1.7, alpha=164, head=False)
    for dx, dy in ((-26, 256), (0, 240), (26, 256)):
        ink(d, bez((384, 300), (384 + dx, 300 + dy - 300 + 30), (384 + dx * 1.4, 300 + dy - 300)), w=1.5, alpha=156, head=False)
    ink(d, [(368, 282), (384, 268)], w=1.4, alpha=152, head=False)
    ink(d, [(400, 282), (384, 268)], w=1.4, alpha=152, head=False)
    caption(im, ["震也 三月 陽气動 靁電振 民農時也 从乙匕象芒達"])

def s533(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, bez((344, 246), (336, 300), (384, 318)), w=1.8, alpha=172, head=False)
    ink(d, bez((384, 318), (428, 306), (424, 262)), w=1.8, alpha=168, head=False)
    ink(d, bez((424, 262), (400, 244), (372, 250)), w=1.6, alpha=160, head=False)
    ink(d, [(372, 250), (356, 262)], w=1.4, alpha=152, head=False)
    ell(d, 366, 256, 4, 4, w=1.3, alpha=150)
    caption(im, ["巳也 四月 陽气巳出 陰气巳藏 萬物見 成文章 故巳為它 象形"])

def s534(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 246), (432, 246)], w=1.8, alpha=172, head=False)
    ink(d, [(384, 232), (384, 322)], w=1.9, alpha=176, head=False)
    ink(d, [(356, 256), (412, 302)], w=1.5, alpha=158, head=False)
    ink(d, [(412, 256), (356, 302)], w=1.5, alpha=158, head=False)
    caption(im, ["啎也 五月 陰气啎逆陽 冒地而出 象形"])

def s535(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 320), (384, 226)], w=1.8, alpha=172, head=False)
    ink(d, [(384, 226), (356, 246)], w=1.6, alpha=162, head=False)
    ink(d, [(384, 226), (412, 246)], w=1.6, alpha=162, head=False)
    ink(d, [(384, 262), (350, 282)], w=1.6, alpha=162, head=False)
    ink(d, [(384, 262), (418, 282)], w=1.6, alpha=162, head=False)
    ink(d, [(384, 292), (352, 310)], w=1.5, alpha=156, head=False)
    ink(d, [(384, 292), (416, 310)], w=1.5, alpha=156, head=False)
    ink(d, [(318, 328), (450, 328)], w=1.4, alpha=146, head=False)
    caption(im, ["味也 六月 滋味也 五行 木老於未 象木重枝葉也"])

def s536(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(384, 232), (384, 320)], w=1.9, alpha=176, head=False)
    ink(d, [(352, 252), (416, 252)], w=1.6, alpha=162, head=False)
    ink(d, [(346, 252), (346, 286)], w=1.5, alpha=156, head=False)
    ink(d, [(422, 252), (422, 286)], w=1.5, alpha=156, head=False)
    ink(d, [(346, 286), (422, 286)], w=1.5, alpha=156, head=False)
    ink(d, [(368, 286), (360, 310)], w=1.4, alpha=150, head=False)
    ink(d, [(400, 286), (408, 310)], w=1.4, alpha=150, head=False)
    caption(im, ["神也 七月 陰气成 體自申束 从臼 自持也"])

def s537(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(352, 240), (416, 240)], w=1.7, alpha=170, head=False)
    ink(d, [(364, 240), (364, 256)], w=1.4, alpha=154, head=False)
    ink(d, [(404, 240), (404, 256)], w=1.4, alpha=154, head=False)
    ink(d, bez((364, 256), (352, 300), (384, 320)), w=1.7, alpha=166, head=False)
    ink(d, bez((404, 256), (416, 300), (384, 320)), w=1.7, alpha=166, head=False)
    ink(d, [(368, 284), (400, 284)], w=1.3, alpha=148, head=False)
    caption(im, ["就也 八月 黍成 可為酌酒 象古文酉之形"])

def s538(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(352, 236), (416, 236)], w=1.7, alpha=170, head=False)
    for dx in (-22, 0, 22):
        ell(d, 384 + dx, 224, 6, 4, w=1.4, alpha=156)
    ink(d, bez((364, 252), (350, 300), (384, 322)), w=1.7, alpha=166, head=False)
    ink(d, bez((404, 252), (418, 300), (384, 322)), w=1.7, alpha=166, head=False)
    ink(d, [(364, 252), (404, 252)], w=1.5, alpha=158, head=False)
    caption(im, ["繹酒也 从酉 水半見於上 禮有大酋 掌酒官也"])

def s539(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(356, 244), (412, 300)], w=1.7, alpha=168, head=False)
    ink(d, [(412, 244), (356, 300)], w=1.7, alpha=168, head=False)
    ink(d, [(384, 232), (384, 318)], w=1.6, alpha=160, head=False)
    ink(d, bez((340, 270), (384, 258), (428, 270)), w=1.5, alpha=152, head=False)
    ink(d, [(364, 300), (404, 300)], w=1.5, alpha=154, head=False)
    caption(im, ["滅也 九月 陽气微 萬物畢成 陽下入地也 从戊含一"])

def s540(im):
    d = ImageDraw.Draw(im, "RGBA")
    ink(d, [(336, 226), (432, 226)], w=1.7, alpha=168, head=False)
    ink(d, [(344, 248), (424, 248)], w=1.6, alpha=162, head=False)
    # 一人男，一人女
    for cx, s in ((348, 1.0), (420, 0.88)):
        ell(d, cx, 276, int(12 * s), int(11 * s), w=1.5, alpha=158)
        ink(d, [(cx, 288), (cx, 314)], w=1.5, alpha=154, head=False)
        ink(d, [(cx, 296), (cx - 12 * s, 306)], w=1.3, alpha=148, head=False)
        ink(d, [(cx, 296), (cx + 12 * s, 306)], w=1.3, alpha=148, head=False)
    ink(d, bez((384, 318), (398, 326), (416, 318)), w=1.5, alpha=152, head=False)
    capcaption = 0
    caption(im, ["荄也 十月 微陽起 接盛陰 从二 一人男 一人女 象褢子咳咳之形"])


SCENES = {







1: s001, 2: s002, 3: s003, 4: s004, 5: s005, 6: s006,
          7: s007, 8: s008, 9: s009, 10: s010, 11: s011, 12: s012, 13: s013, 14: s014,
          15: s015, 16: s016,
          17: s017, 18: s018, 19: s019, 20: s020,
          21: s021, 22: s022, 23: s023, 24: s024,
          25: s025, 26: s026, 27: s027, 28: s028,
          29: s029, 30: s030, 31: s031, 32: s032,
          33: s033, 34: s034, 35: s035, 36: s036,
          37: s037, 38: s038, 39: s039, 40: s040,
          41: s041, 42: s042, 43: s043, 44: s044,
          45: s045, 46: s046, 47: s047, 48: s048,
          49: s049, 50: s050, 51: s051, 52: s052,
          53: s053, 54: s054, 55: s055, 56: s056,
          57: s057, 58: s058, 59: s059, 60: s060,
          61: s061, 62: s062, 63: s063, 64: s064,
          65: s065, 66: s066, 67: s067, 68: s068,
          69: s069, 70: s070, 71: s071, 72: s072,
          73: s073, 74: s074, 75: s075, 76: s076,
          77: s077, 78: s078, 79: s079, 80: s080, 81: s081, 82: s082, 83: s083, 84: s084, 85: s085, 86: s086, 87: s087, 88: s088, 89: s089, 90: s090, 91: s091, 92: s092, 93: s093, 94: s094, 95: s095, 96: s096, 97: s097, 98: s098, 99: s099, 100: s100, 101: s101, 102: s102, 103: s103, 104: s104, 105: s105, 106: s106, 107: s107, 108: s108, 109: s109, 110: s110, 111: s111, 112: s112, 113: s113, 114: s114, 115: s115, 116: s116, 117: s117, 118: s118, 119: s119, 120: s120,
          121: s121, 122: s122, 123: s123, 124: s124, 125: s125, 126: s126, 127: s127,
          128: s128, 129: s129, 130: s130, 131: s131, 132: s132, 133: s133, 134: s134, 135: s135, 136: s136,
          137: s137, 138: s138, 139: s139, 140: s140, 141: s141, 142: s142,
          143: s143, 144: s144, 145: s145, 146: s146, 147: s147, 148: s148, 149: s149, 150: s150, 151: s151, 152: s152, 153: s153,
          154: s154, 155: s155, 156: s156, 157: s157, 158: s158, 159: s159,
          160: s160, 161: s161, 162: s162, 163: s163, 164: s164, 165: s165, 166: s166, 167: s167, 168: s168, 169: s169, 170: s170,
          171: s171, 172: s172, 173: s173, 174: s174, 175: s175, 176: s176,
          177: s177, 178: s178, 179: s179, 180: s180, 181: s181, 182: s182, 183: s183, 184: s184, 185: s185, 186: s186, 187: s187,
          188: s188, 189: s189, 190: s190, 191: s191, 192: s192, 193: s193,
          194: s194, 195: s195, 196: s196, 197: s197, 198: s198, 199: s199, 200: s200, 201: s201, 202: s202, 203: s203, 204: s204,
          205: s205, 206: s206, 207: s207, 208: s208, 209: s209, 210: s210,
          211: s211, 212: s212, 213: s213, 214: s214, 215: s215, 216: s216, 217: s217, 218: s218, 219: s219, 220: s220, 221: s221,
          222: s222, 223: s223, 224: s224, 225: s225, 226: s226, 227: s227,
          228: s228, 229: s229, 230: s230, 231: s231, 232: s232, 233: s233, 234: s234, 235: s235, 236: s236,
          237: s237, 238: s238, 239: s239, 240: s240, 241: s241, 242: s242,
          243: s243, 244: s244, 245: s245, 246: s246, 247: s247, 248: s248,
          249: s249, 250: s250,
          251: s251, 252: s252, 253: s253, 254: s254, 255: s255, 256: s256,
          257: s257, 258: s258, 259: s259, 260: s260, 261: s261, 262: s262,
          263: s263, 264: s264, 265: s265, 266: s266, 267: s267,
          268: s268, 269: s269, 270: s270, 271: s271, 272: s272, 273: s273,
          274: s274, 275: s275, 276: s276, 277: s277, 278: s278, 279: s279,
          280: s280, 281: s281, 282: s282, 283: s283, 284: s284,
          285: s285, 286: s286, 287: s287, 288: s288, 289: s289, 290: s290, 291: s291,
          292: s292, 293: s293, 294: s294, 295: s295, 296: s296, 297: s297, 298: s298,
          299: s299, 300: s300, 301: s301,
          302: s302, 303: s303, 304: s304, 305: s305, 306: s306, 307: s307, 308: s308,
          309: s309, 310: s310, 311: s311, 312: s312, 313: s313, 314: s314, 315: s315,
          316: s316, 317: s317, 318: s318,
          319: s319, 320: s320, 321: s321, 322: s322, 323: s323, 324: s324, 325: s325,
          326: s326, 327: s327, 328: s328, 329: s329, 330: s330, 331: s331, 332: s332,
          333: s333, 334: s334, 335: s335,
          336: s336, 337: s337, 338: s338, 339: s339, 340: s340, 341: s341, 342: s342,
          343: s343, 344: s344, 345: s345, 346: s346, 347: s347, 348: s348,
          349: s349, 350: s350, 351: s351, 352: s352,
          353: s353, 354: s354, 355: s355, 356: s356, 357: s357, 358: s358,
          359: s359, 360: s360, 361: s361, 362: s362, 363: s363, 364: s364,
          365: s365, 366: s366, 367: s367, 368: s368, 369: s369,
          370: s370, 371: s371, 372: s372, 373: s373, 374: s374, 375: s375,
          376: s376, 377: s377, 378: s378, 379: s379, 380: s380, 381: s381,
          382: s382, 383: s383, 384: s384, 385: s385, 386: s386,
          387: s387, 388: s388, 389: s389, 390: s390, 391: s391, 392: s392, 393: s393,
          394: s394, 395: s395, 396: s396, 397: s397, 398: s398, 399: s399, 400: s400,
          401: s401, 402: s402, 403: s403,
          404: s404, 405: s405, 406: s406, 407: s407, 408: s408, 409: s409,
          410: s410, 411: s411, 412: s412, 413: s413, 414: s414, 415: s415,
          416: s416, 417: s417, 418: s418, 419: s419, 420: s420,
          421: s421, 422: s422, 423: s423, 424: s424, 425: s425, 426: s426,
          427: s427, 428: s428, 429: s429, 430: s430, 431: s431, 432: s432,
          433: s433, 434: s434, 435: s435, 436: s436, 437: s437,
          438: s438, 439: s439, 440: s440, 441: s441, 442: s442, 443: s443,
          444: s444, 445: s445, 446: s446, 447: s447, 448: s448, 449: s449,
          450: s450, 451: s451, 452: s452, 453: s453, 454: s454,
          455: s455, 456: s456, 457: s457, 458: s458, 459: s459, 460: s460,
          461: s461, 462: s462, 463: s463, 464: s464, 465: s465, 466: s466,
          467: s467, 468: s468, 469: s469, 470: s470, 471: s471,
          472: s472, 473: s473, 474: s474, 475: s475, 476: s476, 477: s477,
          478: s478, 479: s479, 480: s480, 481: s481, 482: s482, 483: s483,
          484: s484, 485: s485, 486: s486, 487: s487, 488: s488,
          489: s489, 490: s490, 491: s491, 492: s492, 493: s493, 494: s494,
          495: s495, 496: s496, 497: s497, 498: s498, 499: s499, 500: s500,
          501: s501, 502: s502, 503: s503, 504: s504, 505: s505,
          506: s506, 507: s507, 508: s508, 509: s509, 510: s510, 511: s511,
          512: s512, 513: s513, 514: s514, 515: s515, 516: s516, 517: s517,
          518: s518, 519: s519, 520: s520, 521: s521, 522: s522,
          523: s523, 524: s524, 525: s525, 526: s526, 527: s527, 528: s528,
          529: s529, 530: s530, 531: s531, 532: s532, 533: s533, 534: s534,
          535: s535, 536: s536, 537: s537, 538: s538, 539: s539, 540: s540}
GLYPH_IMG = {"𨺅": "fu5.png","䖵": "kun2.png","𩔞": "yi5.png", "𡐦": "duo2.png", "𠄒": "chui3.png","𠘧": "shu2.png", "𥄎": "xue.png", "𦫳": "guai.png", "𥄕": "mo.png", "𠦒": "pan2.png", "𢆶": "you2.png",
              "𠬪": "piao.png", "𣦼": "can2.png", "叀": "zhuan.png", "㓞": "qia.png", "㫃": "yan.png", "𢎘": "han.png", "𣐺": "han2.png", "𠧪": "tiao.png", "𠙴": "xu2.png", "𣆪": "hou.png", "𣎵": "bie.png", "𠂹": "chui.png", "𠌶": "hua.png", "𥝌": "qu3.png", "𨛜": "xiang.png", "𩫏": "guo.png", "𣎳": "pin.png", "𠔼": "mao2.png", "𠀠": "ji.png", "𣥂": "bo3.png", "𡕒": "kua.png", "𠑹": "gu2.png", "𦣻": "shou2.png", "𥄉": "jiao2.png", "𠨍": "qing.png", "𤉡": "si2.png", "㣇": "yi3.png", "𢊁": "zhi3.png","菐": "bo.png","䢅": "chen.png","𠬞": "gong.png","𧮫": "kuo.png","䰜": "li2.png","𠬜": "pan.png","䇂": "qian.png","𠦃": "sa.png","沝": "shui2.png","𠃉": "ya4.png","𦣞": "yi4.png","𠂆": "yi6.png","乁": "yi7.png","𠦬": "guai.png"}
CN = "〇一二三四五六七八九"


def cn_no(n):
    return CN[n // 100] + CN[(n // 10) % 10] + CN[n % 10]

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

def rnd2(i):
    return [0, 1, -1, 0, 1, 0, -1, 0][i % 8]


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
    7: dict(key="玨", py="jué", xiang="二玉并列", jie="合",
            tong="班 · 珏", note="同质同制，才配得上，配不上只是并置",
            concl="合者，相配之谓"),
    8: dict(key="气", py="qì", xiang="三横云气", jie="无形而有状",
            tong="氛", note="无质而能推物、能成象、能生变",
            concl="气者，未成形之物"),
    9: dict(key="士", py="shì", xiang="一横一竖", jie="总持",
            tong="壻 · 壯", note="十事散在，能见其同归一处者",
            concl="士者，能十归一"),
    10: dict(key="丨", py="gǔn", xiang="一竖出画", jie="通",
             tong="中", note="不为阻、不为隔，不因经过而改其直",
             concl="丨者，通之至简"),
    11: dict(key="屮", py="chè", xiang="一茎二枝", jie="始生",
             tong="屯 · 每 · 毒", note="芽要出，须先破土；生之初必带艰难",
             concl="生之初，无不屯"),
    12: dict(key="艸", py="cǎo", xiang="二屮并立", jie="众",
             tong="艽 · 芣 · 葛 · 藍", note="不可一一立名，却可为一类",
             concl="类之宽者，辨其所同"),
    13: dict(key="蓐", py="rù", xiang="艸下辱声", jie="复",
             tong="薅", note="生是从无到有，复是从有回到有",
             concl="复生即在陈处"),
    77: dict(key="𠂇", py="zuǒ", xiang="左手之形", jie="左手",
            tong="左 · 差（一说）", note="右手主，左手辅；一手之形，分成主与辅",
            concl="𠂇者，非左之謂，乃輔之謂"),
    78: dict(key="史", py="shǐ", xiang="手持中", jie="記事",
            tong="（本部无属文）", note="中者正也；史之能记事，不在笔，在持正",
            concl="史者，非記之謂，乃持中之謂"),
    79: dict(key="支", py="zhī", xiang="手持半竹", jie="去枝",
            tong="枝 · 肢（一说）", note="枝者木之分，支者去其分；一字之反，分与去并存",
            concl="支者，非枝之謂，乃去其枝之謂"),
    80: dict(key="𦘒", py="niè", xiang="手持巾", jie="捷巧",
            tong="（本部无属文）", note="捷不是快，是持物而知其轻；巾在手而能疾，才是巧",
            concl="捷者，非巧之謂，乃執巾而能疾之謂"),
    73: dict(key="爪", py="zhǎo", xiang="覆手三指", jie="覆手",
            tong="（本部无属文）抓 · 爬（一说）", note="覆手才叫爪；仰手是受，覆手是取",
            concl="爪者，非指之謂，乃覆而取之謂"),
    74: dict(key="丮", py="jǐ", xiang="手持一物", jie="持",
            tong="（本部无属文）", note="持者有所据；无所据而执，只是握",
            concl="丮者，非執之謂，乃持而有據之謂"),
    75: dict(key="鬥", py="dòu", xiang="兩士相抵", jie="相對",
            tong="鬮 · 鬩（一说）", note="斗不在力之大小，在二力相抵；一力独在，无斗可言",
            concl="鬥者，非爭之謂，乃兩力相抵之謂"),
    76: dict(key="又", py="yòu", xiang="一手三指", jie="手",
            tong="（本部属文极盛，见後）", note="又本是右手之形，借为「再」；借义行而本义隐",
            concl="又者，非再之謂，乃右手之謂"),
    69: dict(key="爨", py="cuàn", xiang="灶上手木火", jie="炊",
            tong="（本部无属文）", note="火上无手，只是烧；火下有手，才叫炊",
            concl="爨者，非火之謂，乃以火治食之謂"),
    70: dict(key="革", py="gé", xiang="皮张毛去", jie="更",
            tong="鞅 · 鞍 · 鞭（一说）", note="革不是皮的别名，是皮之已治者；去毛而后可用",
            concl="革者，非改之謂，乃去其毛而更之謂"),
    71: dict(key="鬲", py="lì", xiang="三足鼓腹", jie="鼎屬",
            tong="（本部无属文）融 · 鬻（一说）", note="三足者，不倚而自定；一足则倾，四足则滞",
            concl="鬲者，非器之謂，乃分足而立之谓"),
    72: dict(key="䰜", py="lì", xiang="鬲上叉手", jie="㽁",
            tong="（本部无属文）", note="器之与手，一受一授；无手之器，只是器",
            concl="䰜者，非器之謂，乃器与手相接之謂"),
    65: dict(key="異", py="yì", xiang="畀物两手", jie="分",
            tong="（本部无属文）", note="分不是断，是予；予者必有受，故分中有接",
            concl="異者，非別之謂，乃分而有予之謂"),
    66: dict(key="舁", py="yú", xiang="四手举物", jie="共舉",
            tong="與 · 輿", note="一手能执，兩手能持，四手才举；举者须众力同起",
            concl="舁者，非舉之謂，乃眾手同承一物之謂"),
    67: dict(key="𦥑", py="jú", xiang="两手叉指", jie="叉",
            tong="（本部无属文）", note="叉是交而各守其位；绞是交而成一结，二者形近而义远",
            concl="叉者，非交之謂，乃交而各守其位之謂"),
    68: dict(key="䢅", py="chén", xiang="叉手承辰", jie="早",
            tong="（本部无属文）晨 · 晨宇自此", note="早昧爽者，天未明而人已起；晨之名，起于事之初",
            concl="晨者，非早之謂，乃執事之始之謂"),
    61: dict(key="菐", py="pú", xiang="草盛手理", jie="理",
            tong="僕", note="杂，不是错，是手还没到；凡乱处都备着一双能理的手",
            concl="菐者，非雜之謂，乃手理其叢之謂"),
    62: dict(key="𠬞", py="gǒng", xiang="两手并举", jie="共持",
            tong="弄 · 戒 · 兵 · 具 · 攀", note="一只手只能执，两只手才能持；执者掌握，持者承托",
            concl="廾者，非手之謂，乃兩手共持之謂"),
    63: dict(key="𠬜", py="pān", xiang="两掌外翻", jie="引",
            tong="（本部阙）攀 · 樊", note="手不向内取，而向外推；推至极处，物反就之",
            concl="攀者，非上之謂，乃引而向上之謂"),
    64: dict(key="共", py="gòng", xiang="廿下承两手", jie="同",
            tong="龔", note="同是质之合，共是量之分；共恰恰以不同为前提",
            concl="共者，非同之謂，乃共持一物之謂"),
    57: dict(key="誩", py="jìng", xiang="两言并列", jie="競",
            tong="競 · 譱", note="两言并立，必有一校；校不是吵，是让两说各照见自处",
            concl="競者，非爭之謂，乃兩言相校之謂"),
    58: dict(key="音", py="yīn", xiang="言中含一", jie="聲成文",
            tong="響 · 韶（一说）", note="声只是响，音是响之有序；言中这一横，就是那根定准",
            concl="音者，非聲之謂，乃聲而有節之謂"),
    59: dict(key="䇂", py="qiān", xiang="干上加二", jie="辠",
            tong="辠 · 妾 · 童（一说）", note="干是自下犯上，上加二者，犯到无可再上；罪之名自此立",
            concl="䇂者，非罪之謂，乃犯而受制之謂"),
    60: dict(key="丵", py="zhuó", xiang="群草并出", jie="叢",
            tong="叢 · 菐 · 業 · 對", note="丛生不是多，是同一处并出而各有其位",
            concl="丵者，非多之謂，乃並出之謂"),
    53: dict(key="古", py="gǔ", xiang="十口相传", jie="故",
            tong="嘏 · 故 · 詁 · 苦 · 固", note="识前言者，不等于时间久；话有人接，才叫古",
            concl="古者，非遠之謂，乃傳之謂"),
    54: dict(key="十", py="shí", xiang="一横一竖，四方中央", jie="具",
            tong="丈 · 千 · 廿 · 卅", note="九是多的尽头，十是序的开头；终是断，具是备",
            concl="十者，非數之盡，乃數之成"),
    55: dict(key="𠦃", py="sà", xiang="三竖共一横", jie="并",
            tong="（本部无属文）", note="并是共界，不是相加；三十个一是数，三个十是形",
            concl="卅者，非數之積，乃三其十之謂"),
    56: dict(key="言", py="yán", xiang="口上出气", jie="直",
            tong="語 · 信 · 論 · 諺 · 諭 · 謀（属文二百四十余，为五百四十部之冠）",
            note="言与语之别不在声，在有无来回；直者能决，辩者能校，不可互代",
            concl="言者，非口之能，乃意之直"),
    49: dict(key="只", py="zhǐ", xiang="口下气垂", jie="語已",
            tong="（单文部，无属文）", note="说完不是无，是气改了方向：由平出转为下垂",
            concl="已者，非无之谓，乃气落之谓"),
    50: dict(key="㕯", py="nè", xiang="口内藏内", jie="訥",
            tong="（单文部，无属文）", note="讷不是卡住，是往回收；急处惧处敬处话都往里",
            concl="訥者，非无言之谓，乃言而未出之谓"),
    51: dict(key="句", py="gōu", xiang="口带曲钩", jie="曲",
            tong="拘 · 笱 · 鉤", note="直只能顶，曲才能兜；三字共点不在材质，在曲",
            concl="句者，非折之谓，乃曲而能留之谓"),
    52: dict(key="丩", py="jiū", xiang="两线相绞", jie="糾",
            tong="丩之古文", note="同向两线永远绞不成结；异向才绞得住",
            concl="糾者，非亂之謂，乃異向而相結之謂"),
    45: dict(key="㗊", py="jí", xiang="四口围方", jie="滿",
            tong="器 · 囂 · 歰", note="四口齐开谁也听不清；读若戢，满而后收",
            concl="㗊者，非声之盛，乃声之尽"),
    46: dict(key="舌", py="shé", xiang="干入于口", jie="判",
            tong="舌之古文 · 舐", note="言与味同出一舌，都要细、都要准",
            concl="舌者，非口之属，乃口之判"),
    47: dict(key="干", py="gān", xiang="一竖破横", jie="犯",
            tong="干之古文", note="入是自上容受，反入是自下冲撞；方向一反，义就反",
            concl="干者，非兵之谓，乃自下犯上之谓"),
    48: dict(key="𧮫", py="jué", xiang="口上纹理", jie="理",
            tong="（单文部，无属文）", note="一片上腭也有纹，有纹就可别、可名、可立部",
            concl="细者，非不足道，乃道之所存"),
    41: dict(key="疋", py="shū", xiang="腓肠加止", jie="别形",
            tong="𤴓 · 疏", note="同是一足，取景不同，部就不同",
            concl="部者，以形分，不以义分"),
    42: dict(key="品", py="pǐn", xiang="三口成列", jie="眾",
            tong="喦 · 嵒", note="众是可数的：多而有序，才有等第",
            concl="品者，非多之谓，乃多而成列之谓"),
    43: dict(key="龠", py="yuè", xiang="编管有孔", jie="龢",
            tong="龢 · 龤", note="众管同声不必调，正因高低不同才需和",
            concl="和者，非同之谓，乃异而相调之谓"),
    44: dict(key="冊", py="cè", xiang="简札二编", jie="编",
            tong="嗣", note="字是简，部是绳；无绳只是字堆",
            concl="文者，非字之积，乃编而后成"),
    37: dict(key="行", py="xíng", xiang="一纵一横", jie="通",
            tong="街 · 衙 · 衝 · 術 · 衢", note="路不是一个人走出来的，是两个方向的人相遇之处",
            concl="行者，非足之能，乃路之通"),
    38: dict(key="齒", py="chǐ", xiang="口中齿列", jie="值",
            tong="齗 · 齬 · 齵 · 齲", note="齿之德不在硬，在位对不对；错位即病",
            concl="齒之德，不在其堅，而在其值"),
    39: dict(key="牙", py="yá", xiang="上下交错", jie="錯",
            tong="（单文部，无属文）", note="完全对齐反而咬不住，须错开半格",
            concl="牙之能，不在其齊，而在其錯"),
    40: dict(key="足", py="zú", xiang="胫上趾下", jie="承",
            tong="跟 · 踝 · 跂 · 跬 · 蹶", note="由承引申为够：夠是撑得住，不是数目到",
            concl="足者，非行之具，乃身之基"),
    33: dict(key="辵", py="chuò", xiang="彳止相间", jie="乍行乍止",
            tong="迹 · 邁 · 進 · 返 · 逃 · 追 · 遲 · 速", note="迟与速并立，正因行止相间",
            concl="行者，非一贯之动，乃行止相间之谓"),
    34: dict(key="彳", py="chì", xiang="三折相连", jie="小步",
            tong="徒 · 徐 · 很 · 循 · 微 · 往 · 復", note="慢不是走不动的将就，是愿意细看的选择",
            concl="彳者，非行之缓，乃愿细之谓"),
    35: dict(key="廴", py="yǐn", xiang="一弧引长", jie="引",
            tong="廷 · 建 · 延", note="长不是堆短，是把一截往外拉；廷先有地才有人",
            concl="廴者，非积短为长，乃引之使长"),
    36: dict(key="㢟", py="chān", xiang="长引加一足", jie="安步",
            tong="（单文部，无属文）", note="引而不止是远，引而能止是安",
            concl="远者，非疾之谓，乃引而能止之谓"),
    29: dict(key="步", py="bù", xiang="两足相背", jie="行",
            tong="歲", note="立时两足并，行时两足分；步是重心之移",
            concl="步者，非足之动，乃重心之移"),
    30: dict(key="此", py="cǐ", xiang="足止匕比", jie="近指",
            tong="些", note="不凭空说「此」，说「此」时必已站在某处",
            concl="此者，非言之指，乃足之所止"),
    31: dict(key="正", py="zhèng", xiang="止上一横", jie="界",
            tong="乏", note="不动不算正，动而合界才算；反正为乏",
            concl="正者，非不动之谓，乃动而有所止之谓"),
    32: dict(key="是", py="shì", xiang="日正影短", jie="直",
            tong="韪", note="直可以量：看影长短，是就有准",
            concl="是者，非口舌之胜，乃影之可验"),
    25: dict(key="哭", py="kū", xiang="二口出聲", jie="哀",
            tong="（单文部，无属文）", note="一口是惊，两口以上才是哀；声自狱来",
            concl="哭者，非一声之谓，乃众口同哀之谓"),
    26: dict(key="走", py="zǒu", xiang="屈身疾趋", jie="趋",
            tong="趨 · 赴 · 超 · 越", note="身不屈则走不起来；快在腰，不在腿",
            concl="走者，非行之谓，乃屈身以赴之谓"),
    27: dict(key="止", py="zhǐ", xiang="三趾立地", jie="基",
            tong="歱 · 歭 · 疌", note="凡停都以能立为前提；无基停不住",
            concl="止者，非停之谓，乃立之谓"),
    28: dict(key="癶", py="bō", xiang="两足相背", jie="起",
            tong="登 · 發", note="静时两足并，起步时两足张",
            concl="行者，起于两足之分"),
    21: dict(key="告", py="gào", xiang="角间横木", jie="示",
            tong="（单文部，无属文）", note="横木是人所加，非牛本形；告即摆出一个样子",
            concl="告者，非言之谓，乃使之自见之谓"),
    22: dict(key="口", py="kǒu", xiang="一周中空", jie="出纳",
            tong="喙 · 吻 · 吞 · 哺 · 嘅", note="言与食同出一器，哺咀与咆哮并置",
            concl="口之用，不在其边，在其虚"),
    23: dict(key="凵", py="kǎn", xiang="三边一缺", jie="开",
            tong="（单文部，无属文）", note="开非无，是三边仍在、一边让开",
            concl="开者，非无之谓，乃一边之让"),
    24: dict(key="吅", py="xuān", xiang="二口并列", jie="齐",
            tong="單 · 喿", note="一口只是叫，两口声齐才成喧",
            concl="喧者，非声之大，乃声之齐"),
    17: dict(key="釆", py="biàn", xiang="一爪四趾", jie="辨",
            tong="番 · 悉 · 釋 · 審", note="辨不在物，在迹；有迹才有着力处",
            concl="辨者，非心之能，乃迹之所示"),
    18: dict(key="半", py="bàn", xiang="一物中断", jie="中分",
            tong="胖 · 叛", note="分须有中，中不正则两半不均",
            concl="半者，非任意之一截，乃中分而后得"),
    19: dict(key="牛", py="niú", xiang="角头脊尾", jie="件",
            tong="牡 · 牝 · 物 · 牲 · 犧", note="剖为数件，每件各成一事",
            concl="牛之爲大，不在其身，在其可分"),
    20: dict(key="犛", py="lí", xiang="毛长垂地", jie="异形",
            tong="（单文部，无属文）", note="同类同用，只异其形，仍自为部",
            concl="部者，形之别，非义之别"),
    15: dict(key="小", py="xiǎo", xiang="一竖两点分张", jie="微",
            tong="少 · 尐", note="先有界，才看得见大小；分在先，小在后",
            concl="小者，非少之谓，乃分而后见之谓"),
    16: dict(key="八", py="bā", xiang="两笔相背", jie="別",
            tong="分 · 公 · 半 · 必", note="相背才是分，相向便是合",
            concl="八者，分之动，非分之果"),
    14: dict(key="茻", py="mǎng", xiang="四屮相向", jie="极众",
             tong="莽 · 葬", note="厚到能藏、能埋、能没人迹",
             concl="始一终众，其序不乱"),
}


FIG2.update({
489: dict(key="劦", py="xié", xiang="三力相并", jie="同", tong="（部屬一：協）",
          note="同力也，从三力：三力为劦，二力不为劦——「同」之义，须「众」而后成", concl="劦者，非力之謂，乃同力"),
490: dict(key="金", py="jīn", xiang="金在土中", jie="五色金", tong="（部屬眾）",
          note="五色金也，黄为之长；久薶不生衣，百炼不轻，从革不违——二十二言，是一部「金属志」", concl="金者，非屬之謂，乃五色之金"),
491: dict(key="幵", py="jiān", xiang="二干对构上平", jie="平", tong="（部屬數）",
          note="平也，象二干对构，上平也：二干并立而其顶齐，故为「平」——平不是「不斜」，是「相齐」", concl="幵者，非二之謂，乃上平"),
492: dict(key="勺", py="zhuó", xiang="曲柄有实", jie="挹取", tong="（部屬數）",
          note="挹取也，中有实，与包同意：一器中空而所容为实——与「包」同者，在「含」。", concl="勺者，非器之謂，乃挹取"),
493: dict(key="几", py="jǐ", xiang="面与二足", jie="踞", tong="（部屬二：且）",
          note="踞几也：几非卧具，是「踞」时之凭——古人跪坐而凭几，几之形即其「倚」", concl="几者，非案之謂，乃踞而所憑"),
494: dict(key="且", py="jū", xiang="几上二横", jie="薦", tong="（部屬一）",
          note="荐也，从几，足有二横，一其下地也：上二横为荐物之层，下一横为地——「且」之初义是「荐」，不是「并且」", concl="且者，非又之謂，乃薦"),
495: dict(key="斤", py="jīn", xiang="斫木斧", jie="斫", tong="（部屬眾）",
          note="斫木斧也，象形：斤是斧之一种，柄直而刃横——今「斤两」之斤，是借其重量之名", concl="斤者，非斧之謂，乃斫木之斧"),
496: dict(key="斗", py="dǒu", xiang="器有柄", jie="十升", tong="（部屬眾）",
          note="十升也，象形，有柄：斗为量器，十升为一斗——「北斗」之斗，取其形似，非此器", concl="斗者，非器之謂，乃十升之量"),
497: dict(key="矛", py="máo", xiang="刺与柄", jie="酋矛", tong="（部屬數）",
          note="酋矛也，建于兵车，长二丈：酋者长也——「长兵」之名，其字即其制", concl="矛者，非刺之謂，乃酋矛之長"),
498: dict(key="車", py="chē", xiang="轮与舆", jie="奚仲所造", tong="（部屬最眾）",
          note="舆轮之总名，夏后时奚仲所造：许慎于器必记其始造之人——此「不忘所自」之法，全书屡见", concl="車者，非輪之謂，乃輿輪之總名"),
499: dict(key="𠂤", py="duī", xiang="小阜", jie="小", tong="（部屬數）",
          note="小阜也，象形：阜之大者为山，小者为𠂤——大小之别，即部之别", concl="𠂤者，非丘之謂，乃小阜"),
500: dict(key="𨸏", py="fù", xiang="层叠无石", jie="大陸", tong="（部屬九十二）",
          note="大陆也，山无石者：山有石，阜无石——许慎以「石」界山阜，与今天的地貌学竟合", concl="𨸏者，非山之謂，乃無石之陸"),
501: dict(key="𨺅", py="fù", xiang="二阜之间", jie="間", tong="（部屬四）",
          note="两阜之间也，从二阜：二阜相对而中空，故为「间」——「隙」「隘」之义，皆自此空处来", concl="𨺅者，非二之謂，乃兩阜之間"),
502: dict(key="厽", py="lěi", xiang="累土为墙", jie="絫", tong="（部屬三：壘）",
          note="絫坺土为墙壁，象形：三块土坯相叠，是「垒」之初文——段注辨「厽」为未烧之坯，「垒」为已烧之砖", concl="厽者，非土之謂，乃絫坺為牆"),
503: dict(key="四", py="sì", xiang="四分之形", jie="陰數", tong="（部屬一）",
          note="阴数也，象四分之形：四为阴数之极（二二），故其形四分——数字之义，从「阴阳」立，不从「计数」立", concl="四者，非數之謂，乃陰數"),
504: dict(key="宁", py="zhù", xiang="覆下贮物", jie="辨積物", tong="（部屬二）",
          note="辨积物也，象形：宁为贮物之所，辨者分也——积而能辨，是「贮藏」之要；今「贮」字从此", concl="宁者，非安之謂，乃辨積物"),
505: dict(key="叕", py="zhuó", xiang="四线连缀", jie="綴聯", tong="（部屬二：綴）",
          note="缀联也，象形：四线相连而不相属，是「缀」之初形——今「缀」「辍」「掇」皆从此", concl="叕者，非又之謂，乃綴聯"),
})



FIG2.update({
 86: dict(key="殳", py="shū", xiang="杖積竹八觚", jie="擊", tong="杸 · 㱿",
          note="力須有柄，棱多則受力勻；器之善在能傳力", concl="殳者，非兵之謂，乃以手授力之謂"),
 87: dict(key="殺", py="shā", xiang="杖下有一物", jie="戮", tong="弑",
          note="殺從殳不從刀，重者使人見，速者使人不見", concl="殺者，非死之謂，乃戮而後定之謂"),
 88: dict(key="𠘧", py="shū", xiang="二筆短羽", jie="始飛", tong="（部小，一字而已）",
          note="短羽亦羽，形未足而其動已真", concl="𠘧者，非飛之謂，乃飛之始之謂"),
 89: dict(key="寸", py="cùn", xiang="手卻一寸", jie="度", tong="寺 · 專 · 尉 · 府",
          note="度自人身出，尺可亡而寸口常在", concl="寸者，非度之謂，乃以手自度之謂"),
 90: dict(key="皮", py="pí", xiang="手剝獸革", jie="剝", tong="鞄 · 鞣",
          note="獸有革而無名，手一剝而名乃立", concl="皮者，非革之謂，乃剝而後見之謂"),
})


FIG2.update({
 91: dict(key="㼱", py="ruǎn", xiang="二革在手相背", jie="柔", tong="韋 · 鞣",
          note="生革硬則折，揉之數百乃可屈伸；柔由工出", concl="柔者，非弱之謂，乃治而使柔之謂"),
 92: dict(key="攴", py="pū", xiang="手執小杖", jie="小擊", tong="政 · 改 · 效 · 故",
          note="力大者折，力小者警；警則可改，折則不可再", concl="攴者，非擊之謂，乃小擊之謂"),
 93: dict(key="教", py="jiāo", xiang="上施下效", jie="效", tong="斅",
          note="教以被教者為準；不能效者，雖善不名為教", concl="教者，非授之謂，乃使下效之謂"),
 94: dict(key="卜", py="bǔ", xiang="灼龜出兆", jie="兆", tong="卦 · 卟 · 貞",
          note="問者有心，答者無口；火一灼而紋自出", concl="卜者，非問之謂，乃以兆答之謂"),
 95: dict(key="用", py="yòng", xiang="卜而中", jie="可", tong="甫 · 庸",
          note="用非有，乃能；合而後施，不中而施則逆勢", concl="用者，非有之謂，乃可施之謂"),
 96: dict(key="爻", py="yáo", xiang="二乂相交", jie="交", tong="㸚 · 學古文",
          note="變生於交錯，不生於增加；換一交才是變", concl="爻者，非交之謂，乃交而可變之謂"),
 97: dict(key="㸚", py="lǐ", xiang="二爻相疊", jie="再交", tong="爽 · 爾",
          note="交至再乃生隙，隙者光之所入；繁非亂，繁而有隙則明", concl="㸚者，非二之謂，乃交而又交之謂"),
})


FIG2.update({
 98: dict(key="𥄎", py="xuè", xiang="杖下舉目", jie="示", tong="（部小，目示之事）",
          note="目一舉而人自知，不言而告，是示之另一路", concl="舉目者，非視之謂，乃以目使人之謂"),
 99: dict(key="目", py="mù", xiang="眶中重瞳", jie="受", tong="眼 · 看 · 見 · 睡",
          note="一受一辨，受之深不在目開，在目有層", concl="目者，非見之謂，乃能受之謂"),
100: dict(key="䀠", py="jù", xiang="二目各視", jie="分視", tong="瞿 · 奭",
          note="所見者廣，所辨者淺；張望之形常帶驚惶", concl="䀠者，非視之謂，乃兩目各視之謂"),
101: dict(key="眉", py="méi", xiang="目上眉與額理", jie="界", tong="省",
          note="眉騎目與額之間，故能通受與思，光至而不亂", concl="眉者，非毛之謂，乃目之界之謂"),
102: dict(key="盾", py="dùn", xiang="方面有脊", jie="蔽", tong="瞂",
          note="護身先護目：身可復，目一傷則終身不視", concl="盾者，非扞之謂，乃蔽而後能立之謂"),
103: dict(key="自", py="zì", xiang="鼻梁二准", jie="氣之所自", tong="鼻",
          note="指己者指鼻：思可止，息不可止", concl="自者，非鼻之謂，乃氣之所自出"),
104: dict(key="白", py="zì", xiang="省自之半", jie="言氣", tong="者 · 皆 · 魯",
          note="口成形，鼻供氣；氣促則言急，氣浮則言虛", concl="白者，非白之謂，乃氣從鼻出之謂"),
})


FIG2.update({
105: dict(key="鼻", py="bí", xiang="鼻梁與來氣", jie="引", tong="齅 · 鼾",
          note="氣不入我，我引氣入；受者偶然，引者可久", concl="鼻者，非氣之謂，乃引氣之謂"),
106: dict(key="皕", py="bì", xiang="二百並立", jie="滿", tong="奭",
          note="多者累加，滿者並峙；並峙須有兩端", concl="皕者，非二百之謂，乃以二為並之謂"),
107: dict(key="習", py="xí", xiang="羽在日上", jie="數飛", tong="（借隹羽之部）",
          note="會非懂，是飛到會為止；不記其敗，只記其再", concl="習者，非學之謂，乃數飛之謂"),
108: dict(key="羽", py="yǔ", xiang="二翼長翎", jie="舉", tong="翼 · 翻 · 翔 · 翠",
          note="覆身者取溫，舉身者取升；能舉者先已肯輕", concl="羽者，非毛之謂，乃能舉之謂"),
109: dict(key="隹", py="zhuī", xiang="短尾之鳥", jie="短尾", tong="雀 · 雅 · 雄 · 雌 · 集",
          note="名非物影，是物的門；門之廣，必自一條清楚的界", concl="隹者，非鳥之謂，乃短尾之總名"),
110: dict(key="奞", py="suī", xiang="人張臂而鳥張羽", jie="自奮", tong="奪 · 奮",
          note="奪是驚走，奮是自起；人只能給一個空的場", concl="奞者，非奮之謂，乃自奮之謂"),
})


FIG2.update({
111: dict(key="雈", py="huán", xiang="鳥生毛角", jie="異", tong="雚",
          note="名取其異：凡鳥皆有翼，唯頭有角者成一部", concl="雈者，非鳥之謂，乃有角之鴟"),
112: dict(key="𦫳", py="guǎi", xiang="兩角相背", jie="角", tong="羋 · 羌",
          note="角是長出來的界：向外張而不內收，故能爭亦能護", concl="𦫳者，非角之謂，乃角之始生之謂"),
113: dict(key="𥄕", py="mò", xiang="目上覆一畫", jie="少精", tong="眇 · 盲 · 矇",
          note="盲是無所見，眇是見不全，一曰見而無力", concl="𥄕者，非盲之謂，乃目少精之謂"),
114: dict(key="羊", py="yáng", xiang="頭角足尾", jie="祥", tong="羔 · 美 · 善 · 群",
          note="美與善皆從羊：字的來歷，常在生活之下", concl="羊者，非畜之謂，乃祥之謂"),
})


FIG2.update({
115: dict(key="羴", py="shān", xiang="三羊之角成陣", jie="聚", tong="羼",
          note="一羊在野無羴，三羊同欄而氣不可掩", concl="羴者，非臭之謂，乃三羊相聚之氣"),
116: dict(key="瞿", py="jù", xiang="隹下二目各張", jie="遽視", tong="矍",
          note="一目之視有限，兩目各視則四面俱到；極視生驚", concl="瞿者，非視之謂，乃視而遽之謂"),
117: dict(key="雔", py="chóu", xiang="二鳥並立", jie="耦", tong="讎",
          note="勢均者，和則成侶，爭則成仇——同構而兩質", concl="雔者，非二鳥之謂，乃兩鳥相耦之謂"),
118: dict(key="雥", py="zá", xiang="三鳥成陣", jie="群", tong="集",
          note="耦講關係，群講秩序；集者，眾至而有歸處", concl="雥者，非多鳥之謂，乃群而有序之謂"),
119: dict(key="鳥", py="niǎo", xiang="長尾全形", jie="長尾", tong="鳳 · 鶴 · 鳴",
          note="界粗而用廣：只取尾之長短，餘處留與後人細分", concl="鳥者，非禽之謂，乃以其形總之"),
120: dict(key="烏", py="wū", xiang="鳥而少一目", jie="黑", tong="焉 · 舄",
          note="目與羽一色，故省目；看不見不等於沒有", concl="烏者，非黑之謂，乃取其助氣"),
121: dict(key="𠦒", py="pān", xiang="箕形有舌", jie="棄", tong="（形近箕，義通棄）",
          note="箕能揚谷亦能棄穢：棄不是丟，是分而後舍", concl="𠦒者，非箕之謂，乃推而棄之"),
122: dict(key="冓", py="gòu", xiang="二材對交", jie="構", tong="遘 · 媾 · 構",
          note="並置者各存其形，合作者各讓一分；交者受力", concl="冓者，非交之謂，乃材相構之謂"),
123: dict(key="幺", py="yāo", xiang="一筆回曲", jie="初生", tong="幼 · 幽 · 幾",
          note="回曲者留生長之餘地；動之微，常自最細處起", concl="幺者，非小之謂，乃始生之謂"),
124: dict(key="𢆶", py="yōu", xiang="二幺相並", jie="微", tong="幽 · 幾",
          note="微非量，是可見度；察微者不修目，先修其光", concl="𢆶者，非微之謂，乃微而又微"),
125: dict(key="叀", py="zhuān", xiang="絲藏草間", jie="謹", tong="專 · 惠",
          note="謹是收小自己，不是做小事；收其九而露其一", concl="叀者，非專之謂，乃小謹之謂"),
126: dict(key="玄", py="xuán", xiang="覆而下曲", jie="幽", tong="茲 · 率",
          note="純黑者死，帶赤者活；深與暗不同，深者有所藏", concl="玄者，非黑之謂，乃黑而有赤"),
127: dict(key="予", py="yǔ", xiang="兩手相推", jie="推", tong="舒 · 序",
          note="與不是給，是推到對方面前；一推一承，與乃完整", concl="予者，非與之謂，乃推而與之"),
128: dict(key="放", py="fàng", xiang="杖指一方", jie="逐", tong="敖 · 斁",
          note="放必有方向；無所往而縱之，不名為放，名為失", concl="放者，非逐之謂，乃逐而去之"),
129: dict(key="𠬪", py="piǎo", xiang="上下二手相付", jie="付", tong="爰 · 受",
          note="落不是失，是交接；崩壞多在下者之不承", concl="𠬪者，非落之謂，乃上下相付之謂"),
130: dict(key="𣦼", py="cán", xiang="殘骨有缺而手穿", jie="穿", tong="叡",
          note="通是把隔斷打通；破壞留缺口，洞穿有彼端", concl="𣦼者，非殘之謂，乃殘而穿之"),
131: dict(key="歹", py="è", xiang="半冎之骨", jie="殘", tong="死 · 殂 · 殤 · 殯",
          note="死是「餘下」的狀態，不是「離去」的動作", concl="歹者，非死之謂，乃骨之殘"),
})


FIG2.update({
132: dict(key="死", py="sǐ", xiang="殘骨與人並立", jie="離", tong="薨 · 歾 · 殪",
          note="死非消失，是分離：兩處俱存而不相接", concl="死者，非盡之謂，乃離之謂"),
133: dict(key="冎", py="guǎ", xiang="去肉之骨", jie="見骨", tong="別 · 骨",
          note="骨不作完整之軀，只作支架：所存者，撐過一切的部分", concl="冎者，非骨之謂，乃去肉而見之謂"),
134: dict(key="骨", py="gǔ", xiang="冎中有肉", jie="覈", tong="體 · 骾 · 骰",
          note="去肉則成冎，有肉則成骨：同架兩境", concl="骨者，非堅之謂，乃肉之覈"),
135: dict(key="肉", py="ròu", xiang="一方胾肉", jie="胾", tong="肌 · 肥 · 肖",
          note="在身為肌，在案為肉；位置一變，名亦一變", concl="肉者，非體之謂，乃可食之謂"),
136: dict(key="筋", py="jīn", xiang="肉中一束", jie="力", tong="腱",
          note="力有形體，不是氣勢；竹中空而節堅，是紋理之強", concl="筋者，非力之謂，乃力之所由生"),
137: dict(key="刀", py="dāo", xiang="一側出刃", jie="兵", tong="刺 · 割 · 刑 · 則",
          note="兩面皆利者不成刀；有所鈍，才有所利", concl="刀者，非利之謂，乃一刃之謂"),
138: dict(key="刃", py="rèn", xiang="刀上重一線", jie="堅處", tong="刅",
          note="鋒利不是遍布，是集中；能入者，必極窄", concl="刃者，非刀之謂，乃刀之堅處"),
139: dict(key="㓞", py="qià", xiang="刀入散草", jie="刻", tong="契 · 齧",
          note="刻是留痕，不是斷絕；寫可擦，刻難滅", concl="㓞者，非刻之謂，乃刻而有界"),
140: dict(key="丯", py="jiè", xiang="草散不齊", jie="亂", tong="（為聲為形，散在它部）",
          note="天之散為野，手之散為拙；亂之當否在其有無可歸", concl="丯者，非亂之謂，乃草生之散"),
141: dict(key="耒", py="lěi", xiang="曲木推草", jie="推", tong="耕 · 耤 · 耦",
          note="掘者直下，推者斜入而前行；一曲字，即全部農學", concl="耒者，非耕之謂，乃手耕之木"),
142: dict(key="角", py="jiǎo", xiang="外張內收", jie="抵", tong="解 · 觸 · 觴",
          note="護與犯，共用一件東西；先認其形，再談其用", concl="角者，非骨之謂，乃能抵之謂"),
143: dict(key="竹", py="zhú", xiang="二枝有節", jie="冬生", tong="簡 · 篇 · 籍 · 算",
          note="中空故柔，有節故剛；一物之內，剛在其節", concl="竹者，非草之謂，乃冬生而有節"),
144: dict(key="箕", py="jī", xiang="竹體三足", jie="簸", tong="簸",
          note="分不必手挑：借風一過，糠自去而米自留", concl="箕者，非器之謂，乃簸而分"),
145: dict(key="丌", py="jī", xiang="一橫二足", jie="薦", tong="典 · 奠",
          note="承物者自身須穩；托舉者不顯其功", concl="丌者，非基之謂，乃荐物而承"),
146: dict(key="左", py="zuǒ", xiang="手與工並", jie="助", tong="差",
          note="助者主在其人，我在其側；代者我據其位", concl="左者，非位之謂，乃手之助"),
147: dict(key="工", py="gōng", xiang="三筆平直", jie="矩", tong="巧 · 式 · 巨",
          note="無矩之巧偶然得之，有矩之巧可以復得", concl="工者，非巧之謂，乃有矩之謂"),
148: dict(key="㠭", py="zhǎn", xiang="四工並列", jie="察", tong="展",
          note="極巧不在做，在辨：四重的檢驗，不是四倍的手藝", concl="㠭者，非巧之謂，乃極巧而視之"),
})


FIG2.update({
149: dict(key="巫", py="wū", xiang="兩褎起舞", jie="降", tong="覡 · 靈",
          note="神無形不可執，故必有一身；以舞降神，留下的是法不是義", concl="巫者，非術之謂，乃以舞降神"),
150: dict(key="甘", py="gān", xiang="口含其一", jie="含", tong="甚 · 嘗 · 甜",
          note="甜是舌上之事，甘是口中含一之事；含者不出，故成甘", concl="甘者，非味之謂，乃美之謂"),
151: dict(key="旨", py="zhǐ", xiang="甘下加匕", jie="別", tong="嘗",
          note="甘是己身之美，旨是及物之美；同訓而別部，各有所指", concl="旨者，非甘之謂，乃甘而有別"),
152: dict(key="曰", py="yuē", xiang="口上一氣", jie="出", tong="曷 · 曾 · 沓 · 曹",
          note="所說之物不在字裏，只有那一口氣的形狀：曰管秩序不管聲音", concl="曰者，非言之謂，乃氣之出而有詞"),
153: dict(key="乃", py="nǎi", xiang="氣出而難", jie="曳", tong="仍 · 迺",
          note="話到難處才見語詞之用；氣在喉間繞一圈才出來", concl="乃者，非難之謂，乃氣之曳而後出"),
154: dict(key="丂", py="kǎo", xiang="氣見礙於一", jie="礙", tong="寧",
          note="受阻不是敗，是遇；直出者曰，受阻者丂，同一口氣", concl="丂者，非阻之謂，乃氣欲出而見礙"),
155: dict(key="可", py="kě", xiang="口中有丂", jie="肯", tong="哥 · 歌",
          note="應允先有一阻：不假思索而應者諾，受阻而後應者可", concl="可者，非許之謂，乃氣之得舒"),
156: dict(key="兮", py="xī", xiang="丂上而八分", jie="稽", tong="（楚辭句尾）",
          note="說求人懂，嘆不求人懂；凡兮皆非語法，是呼吸", concl="兮者，非語之謂，乃語之稽"),
157: dict(key="号", py="háo", xiang="口在丂上", jie="極", tong="號",
          note="泣無聲，哭有節，号无節而極；痛是根，号是不得已之形", concl="号者，非哭之謂，乃痛之聲"),
158: dict(key="亏", py="yú", xiang="一氣橫舒", jie="舒", tong="虧",
          note="虛詞有形：語助亦有其走向與節律；凡氣之事只以氣寫之", concl="亏者，非於之謂，乃氣之舒"),
159: dict(key="喜", py="xǐ", xiang="壴上口下", jie="應", tong="憙 · 歖",
          note="樂先作而口後開；不說出來的喜，字裏還差一半", concl="喜者，非樂之謂，乃聞樂而樂"),
160: dict(key="壴", py="zhù", xiang="陳樂而高", jie="陳", tong="豈 · 鼓 · 彭 · 嘉",
          note="樂須先有形然後有聲；無聲之先，形已在", concl="壴者，非器之謂，乃陳樂而見"),
161: dict(key="鼓", py="gǔ", xiang="壴側加支", jie="張", tong="鼖 · 鼗 · 鼙",
          note="皮不張則無聲，張而不擊則寂；郭者正是那張蒙上去的皮", concl="鼓者，非聲之謂，乃皮之張"),
162: dict(key="豈", py="qǐ", xiang="豆上微省", jie="歸", tong="愷",
          note="戰陳之樂主厲，還師之樂主安；今言凱旋，即此字之遺", concl="豈者，非樂之謂，乃還師之樂"),
163: dict(key="豆", py="dòu", xiang="盤柄圈足", jie="盛", tong="豋 · 豎 · 豌",
          note="盛黍者簋，盛肉者豆；器之身份在其內容", concl="豆者，非器之謂，乃肉之所盛"),
164: dict(key="豊", py="lǐ", xiang="豆中有禮", jie="行", tong="豔",
          note="同一器盛肉則豆、盛禮則豊；器亡禮存，是字之功", concl="豊者，非器之謂，乃行禮之器"),
165: dict(key="豐", py="fēng", xiang="豆滿外溢", jie="滿", tong="豔",
          note="無器則無豐，逾器則為溢；多者數之增，豐者容之盡", concl="豐者，非多之謂，乃豆之滿"),
})


FIG2.update({
166: dict(key="䖒", py="xī", xiang="豆上虎文", jie="古", tong="（部無屬字）",
          note="陶器易碎，「古」字已須加注；而字形不碎，一直傳到許慎手上", concl="䖒者，非陶之謂，乃陶之古"),
167: dict(key="虍", py="hū", xiang="虎文二道", jie="文", tong="虎 · 虤 · 虐 · 虞",
          note="虎會死，紋可以一直畫下去；立部取紋不取骨，是辨識先於實體", concl="虍者，非虎之謂，乃虎之文"),
168: dict(key="虎", py="hǔ", xiang="虎文而人足", jie="君", tong="虣 · 彪 · 虨",
          note="獸皆伏行，虎獨稱君；足象人足，是把伏行之獸抬到立行", concl="虎者，非猛之謂，乃山之君"),
169: dict(key="虤", py="yán", xiang="二虎並列", jie="並", tong="虩",
          note="怒不因饑餓，因逼近；火要有柴，怒要有對手", concl="虤者，非怒之謂，乃二虎相視"),
170: dict(key="皿", py="mǐn", xiang="寬口淺腹", jie="受", tong="盂 · 盆 · 益 · 盥 · 盈 · 監",
          note="器之為器在其空；器中滿者可用，器外滿者已失", concl="皿者，非器之謂，乃食之具"),
171: dict(key="𠙴", py="qū", xiang="圓腹大口", jie="虛", tong="去",
          note="陶之為物，質在壁，用在空；圍愈整則虛愈大", concl="𠙴者，非皿之謂，乃器之虛"),
172: dict(key="去", py="qù", xiang="人離其器", jie="違", tong="朅",
          note="走者身動，去者心決；所去者，曾是所居", concl="去者，非行之謂，乃相違"),
173: dict(key="血", py="xuè", xiang="皿中一點", jie="薦", tong="衄 · 釁 · 衊",
          note="血不可自用，須有所歸；接住了才成血這個字", concl="血者，非液之謂，乃薦之誠"),
174: dict(key="丶", py="zhǔ", xiang="一點居空", jie="識", tong="主",
          note="文不斷則氣不轉，斷而無記則讀不出；最小可辨之物", concl="丶者，非點之謂，乃絕而識之"),
175: dict(key="丹", py="dān", xiang="井中一點", jie="采", tong="雘",
          note="顏色是結果，礦是原因；不取則無丹", concl="丹者，非赤之謂，乃石之精"),
176: dict(key="青", py="qīng", xiang="生上丹下", jie="生", tong="靛 · 靜 · 靖",
          note="青是一個時：東方、春、木、生；有物不褪，人才敢言必然", concl="青者，非色之謂，乃生之始"),
177: dict(key="井", py="jǐng", xiang="九區一格", jie="共", tong="阱 · 刑 · 型",
          note="無界則爭，有界則安；一格既能圍水，也能範人", concl="井者，非水之謂，乃八家之共"),
178: dict(key="皀", py="bī", xiang="器中谷旁匕", jie="香", tong="即",
          note="谷在器中是實，谷之香在氣中是虛；先聞而後食，是人多出的一步", concl="皀者，非香之謂，乃穀之馨"),
179: dict(key="鬯", py="chàng", xiang="器中米與匕", jie="降", tong="鬱",
          note="氣味無孔不入，可越界而行；一器之香上達而神至", concl="鬯者，非酒之謂，乃降神之香"),
180: dict(key="食", py="shí", xiang="亼覆皀", jie="合", tong="飯 · 飢 · 養 · 饋",
          note="器盛穀、蓋覆之，氣不外泄；食之要在合不在吞", concl="食者，非米之謂，乃米之成"),
181: dict(key="亼", py="jí", xiang="三方收於一", jie="合", tong="合 · 會",
          note="三方來會，若無一處可收則散；共可並行，合須收斂", concl="亼者，非合之謂，乃三合"),
182: dict(key="會", py="huì", xiang="亼上層累", jie="益", tong="（會計 · 會盟 · 會面）",
          note="合不是相加，是生出新東西；人齊而事未增，只是聚", concl="會者，非聚之謂，乃合而有增益"),
})


FIG2.update({
183: dict(key="倉", py="cāng", xiang="屋覆而下有倉口", jie="藏", tong="槍 · 蒼",
          note="穀熟不待，風雨一至則盡；藏者不是從容之事，是搶在壞掉之前", concl="倉者，非藏之謂，乃取而藏之"),
184: dict(key="入", py="rù", xiang="自上分下", jie="下", tong="內 · 全",
          note="入必有口：必有一處可墜，才成入；門未越，猶在門外", concl="入者，非進之謂，乃自上俱下"),
185: dict(key="缶", py="fǒu", xiang="瓦器有蓋", jie="瓦", tong="缸 · 罌 · 罄 · 缺",
          note="瓦器之貴在其賤：不貴而能入歌；擊瓮叩缶，本是秦聲", concl="缶者，非瓦之謂，乃盛漿而能鳴"),
186: dict(key="矢", py="shǐ", xiang="鏑杆羽三段", jie="直", tong="矯 · 短 · 知",
          note="直不是形，是行；只有一直在飛的東西，才配作直的證據", concl="矢者，非射之謂，乃入而後直"),
187: dict(key="高", py="gāo", xiang="臺觀三層", jie="望", tong="亭 · 亳",
          note="高不是長度，是位置；有基則安，無基則危", concl="高者，非長之謂，乃可望之"),
188: dict(key="冂", py="jiōng", xiang="一框不封", jie="遠", tong="市",
          note="邑、郊、野、林、冂五重而止：至冂已無實物可指，只餘一道線", concl="冂者，非界之謂，乃遠界之謂"),
189: dict(key="𩫏", py="guō", xiang="重圍兩亭", jie="度", tong="郭",
          note="有亭則成郭，無亭則成牢；古人畫城必畫亭，是「可通」為城之命脈", concl="𩫏者，非城之謂，乃人所度居"),
190: dict(key="京", py="jīng", xiang="丘上疊臺", jie="為", tong="就",
          note="山是天給的，京是人造的：人可以造出比山更高的東西", concl="京者，非大之謂，乃絕高之丘"),
191: dict(key="亯", py="xiǎng", xiang="高省加曰", jie="獻", tong="孰之古文",
          note="生肉不可獻，生穀不可獻；火之功是把自然之物變成可獻之物", concl="亯者，非祭之謂，乃進孰而通神"),
192: dict(key="𣆪", py="hòu", xiang="倒亯", jie="反", tong="（後世併入厚）",
          note="高者向上取勢，厚者向下取積；厚道不在人前顯高，在人後積德", concl="𣆪者，非厚之謂，乃反亯之厚"),
193: dict(key="畗", py="fú", xiang="高省疊層", jie="滿", tong="富 · 福",
          note="不高而厚只成堆，高而不厚只成片；高而且厚，才算滿", concl="畗者，非滿之謂，乃高厚之滿"),
194: dict(key="㐭", py="lǐn", xiang="屋中有戶牖", jie="振", tong="嗇 · 亶",
          note="不設門窗則入而不取、藏而不省；藏而不記，等於棄", concl="㐭者，非倉之謂，乃振入之穀"),
195: dict(key="嗇", py="sè", xiang="來入於㐭", jie="愛", tong="牆",
          note="吝不是小氣，是知道來之不易；未曾耕過的人難懂此字", concl="嗇者，非吝之謂，乃愛其所入"),
196: dict(key="來", py="lái", xiang="一莖二穗", jie="天所來", tong="麥",
          note="「來」這個動詞是從一粒麥借來的：往主動，來被動", concl="來者，非行之謂，乃天所來"),
197: dict(key="麥", py="mài", xiang="穗上足下", jie="芒", tong="麰 · 麪 · 麩",
          note="無芒者為草，有芒者為谷；上來下夊，天與人各居一半", concl="麥者，非穀之謂，乃來而有芒"),
198: dict(key="夊", py="suī", xiang="兩脛下垂", jie="曳", tong="复 · 夌 · 夔",
          note="慢不是無力，是有物牽之；往復之行，本就帶着舊路的重量", concl="夊者，非遲之謂，乃曳而後行"),
199: dict(key="舛", py="chuǎn", xiang="二脛相背", jie="背", tong="舞 · 桀 · 韋",
          note="相背仍在同一席上；舞者之步兩足常相反，正因相反才成節奏", concl="舛者，非背之謂，乃相背而相成"),
})


FIG2.update({
200: dict(key="舜", py="shùn", xiang="蔓地生華", jie="蔓", tong="蕣",
          note="草多伏、木多立；伏者不爭高，而華自連；一枝向東一枝向西，根卻在一處", concl="舜者，非草之謂，乃蔓地而連華"),
201: dict(key="韋", py="wéi", xiang="圍中相背", jie="束", tong="韜 · 韤 · 韝",
          note="剛者折物，柔者正物；折者一時，正者可久——愈柔愈能及物之曲折", concl="韋者，非皮之謂，乃相背而可束"),
202: dict(key="弟", py="dì", xiang="繩繞三道", jie="次", tong="梯 · 涕",
          note="一繞為一，再繞為二；先後分明而彼此無貴賤，尊卑是後起之義", concl="弟者，非兄弟之謂，乃次第之謂"),
203: dict(key="夂", py="zhǐ", xiang="脛後有推", jie="後", tong="夊（遲行）",
          note="有物在後則不得不前；凡被時代推着走的人，皆在此字中", concl="夂者，非至之謂，乃自後而至"),
204: dict(key="久", py="jiǔ", xiang="脛後有距", jie="距", tong="疚 · 玖",
          note="灸一處，痕留數日；故知久者不數日月，視其痕在否", concl="久者，非長之謂，乃後有距之謂"),
205: dict(key="桀", py="jié", xiang="二足立木", jie="立", tong="傑",
          note="刑者人分之，俊者人仰之；同一高度，一為被釘，一為被望", concl="桀者，非暴之謂，乃磔木之上"),
206: dict(key="木", py="mù", xiang="枝干根三段", jie="冒", tong="本 · 末 · 朱 · 果",
          note="木不生于地表而生於地內，故其生必先冒：土須被頂開才有干", concl="木者，非材之謂，乃冒地而生"),
207: dict(key="東", py="dōng", xiang="日居木中", jie="動", tong="棟",
          note="方位不是點而是事件：日從木間升，天乃明；不動則無東西", concl="東者，非方之謂，乃日在木中"),
208: dict(key="林", py="lín", xiang="二木並立", jie="叢", tong="楚 · 森 · 鬱",
          note="山上之木再多也只是木；平土之叢才稱林——林之意義在與人的距離", concl="林者，非木之謂，乃平土之叢"),
209: dict(key="才", py="cái", xiang="一莖穿地", jie="初", tong="材 · 在",
          note="能力的意思是「還能長」；已盡成者當稱材，不當稱才", concl="才者，非能之謂，乃木之初"),
210: dict(key="叒", py="ruò", xiang="三木層疊", jie="登", tong="桑",
          note="凡不能解釋的現象，先給它一個可畫的形狀——桑字之下是最早的一次天文建模", concl="叒者，非木之謂，乃日所登"),
211: dict(key="之", py="zhī", xiang="草出於地", jie="往", tong="（動 · 代 · 助）",
          note="出而未定所赴只是出，既出而有赴才為之；故「之」後必帶賓語", concl="之者，非往之謂，乃枝莖益大而有所之"),
212: dict(key="帀", py="zā", xiang="倒之", jie="周", tong="師",
          note="去者倒為回，回者遍及四方而復；只往而不返者，雖遠不周", concl="帀者，非周之謂，乃反之而周"),
213: dict(key="出", py="chū", xiang="節節上頂", jie="達", tong="茁",
          note="出是長出來的，不是走出來的；節節頂上去，謂之出", concl="出者，非出之謂，乃滋而上達"),
214: dict(key="𣎵", py="pò", xiang="旁枝別出", jie="別", tong="（後為聲符）",
          note="旁枝非不正，只是別；一木之茂正在旁枝之多", concl="𣎵者，非枝之謂，乃木之別生"),
215: dict(key="生", py="shēng", xiang="出土而根在下", jie="進", tong="產 · 甡",
          note="訓進不訓活：活是已生之態，進是方生之勢；生的證據是頂破了土", concl="生者，非活之謂，乃出土而進"),
216: dict(key="乇", py="zhé", xiang="垂葉貫地", jie="葉", tong="託 · 托",
          note="一葉有穗有根有地，天地俱在一片葉裏；看葉而知根，是古人觀物的習慣", concl="乇者，非葉之謂，乃垂穗而根"),
})


FIG2.update({
217: dict(key="𠂹", py="chuí", xiang="枝端葉下垂", jie="下", tong="（後作垂）",
          note="枝不能承，因華實已重；垂者物之將成之相", concl="𠂹者，非垂之謂，乃華葉之下向"),
218: dict(key="𠌶", py="huā", xiang="枝端葉上挑", jie="上", tong="華",
          note="向上是力氣：須枝能承，葉乃張而華見；上不是姿態是支撐之果", concl="𠌶者，非華之謂，乃華葉之上出"),
219: dict(key="華", py="huá", xiang="草上華張", jie="榮", tong="（後作花 · 华）",
          note="花者一朵，華者一株之盛；華夏之稱正取此盛", concl="華者，非花之謂，乃榮之謂"),
220: dict(key="𥝌", py="jī", xiang="木頂曲下", jie="止", tong="稽",
          note="止不是意志是形勢：長到某處力盡勢窮，頭自曲而下垂", concl="𥝌者，非曲之謂，乃止不能上"),
221: dict(key="稽", py="jī", xiang="曲頭加尤", jie="留", tong="（會計之所本）",
          note="同一止，一為力盡，一為有心；不停則不見，不究則不知", concl="稽者，非留之謂，乃留而能考"),
222: dict(key="巢", py="cháo", xiang="木上三鳥", jie="構", tong="窠（在穴）",
          note="穴是天給的，巢是鳥做的；居者就地，構者聚材", concl="巢者，非居之謂，乃木上之居"),
223: dict(key="桼", py="qī", xiang="木割汁下", jie="汁", tong="漆",
          note="漆之得不靠人巧，靠樹肯給；割一次須待數年——用物及源最早的注腳", concl="桼者，非漆之謂，乃木之汁"),
224: dict(key="束", py="shù", xiang="木在圍中", jie="約", tong="㯻 · 柬",
          note="約不是減少，是使有界；一堆散木不可數，一束之木可數", concl="束者，非縛之謂，乃圍而約之"),
225: dict(key="㯻", py="gǔn", xiang="兩端束、中腹鼓", jie="橐", tong="（捆 · 混）",
          note="布無定形，束之則成形，形既成乃能受物", concl="㯻者，非囊之謂，乃束而後成"),
226: dict(key="囗", py="wéi", xiang="一圈閉合", jie="回", tong="國 · 園 · 圈 · 囚",
          note="一畫閉合即成內外，內外既分則有主客有守攻；分別只在有無門", concl="囗者，非圍之謂，乃回帀之形"),
227: dict(key="員", py="yuán", xiang="貝上小口", jie="數", tong="（韵）",
          note="能數清的東西才是物；數不是抽象，須有一個可數的單位", concl="員者，非數之謂，乃物數之定"),
228: dict(key="貝", py="bèi", xiang="殼內二紋", jie="介", tong="財 · 貨 · 貴 · 賤 · 贈 · 賞",
          note="難得、可數、不朽，三德俱備遂為財貨之祖；錢的樣子變了，字的根沒變", concl="貝者，非貨之謂，乃海介之蟲"),
229: dict(key="邑", py="yì", xiang="城下一跪者", jie="制", tong="邦 · 都 · 鄙 · 郊 · 郵",
          note="城非土堆，是授權之形；有節者為邑，無節者為野", concl="邑者，非城之謂，乃尊卑所居"),
230: dict(key="𨛜", py="xiàng", xiang="二邑夾道", jie="鄰", tong="鄉 · 饗",
          note="近者空間之短，鄰者有路可往；失其道則名存實亡", concl="𨛜者，非鄰之謂，乃二邑之道"),
231: dict(key="日", py="rì", xiang="圓中一橫", jie="實", tong="旦 · 明 · 昌 · 時 · 早 · 昔",
          note="萬物皆有虧，唯日不虧；以此為一切測量之基準", concl="日者，非光之謂，乃實而不虧"),
232: dict(key="旦", py="dàn", xiang="日在地平上", jie="見", tong="倝",
          note="日未上則不見，既上則見；界在日不在日，在地平", concl="旦者，非晨之謂，乃日見於地"),
233: dict(key="倝", py="gàn", xiang="旦上光四射", jie="光", tong="乾 · 翰 · 韓",
          note="一片光無法以單筆寫盡，故疊言倝倝；乾自此出，後為天之義", concl="倝者，非光之謂，乃始出之光"),
})


FIG2.update({
234: dict(key="㫃", py="yǎn", xiang="杆端垂游", jie="游", tong="旗 · 旌 · 旃 · 旐",
          note="旗之所以為旗，在那幾條會動的布；游垂則無風，游張則有風", concl="㫃者，非旗之謂，乃游之垂"),
235: dict(key="冥", py="míng", xiang="日入覆下", jie="幽", tong="（溟 · 瞑）",
          note="暗不是感覺是曆數：十六日而月始虧；夜有其時，冥無其限", concl="冥者，非暗之謂，乃日數盡而月始虧"),
236: dict(key="晶", py="jīng", xiang="三日相疊", jie="精", tong="曐 · 曑",
          note="不是三倍之亮，是三重的純；燈可以很亮而不精，星可以很微而極精", concl="晶者，非光之謂，乃三日相疊之精"),
237: dict(key="月", py="yuè", xiang="一彎含虛", jie="闕", tong="朔 · 望 · 期 · 朏",
          note="日以實立，月以闕立；圓滿只是闕的一個時刻", concl="月者，非光之謂，乃闕之謂"),
238: dict(key="有", py="yǒu", xiang="月下有手", jie="不宜", tong="囿 · 宥",
          note="「有」本是說反常之詞（日食月食），後借為一切「有」；凡有皆當一問：本當有乎", concl="有者，非有之謂，乃不宜有"),
239: dict(key="朙", py="míng", xiang="窗與月對", jie="照", tong="明",
          note="明是「受」不是「發」：光為照者，囧為受者；光之事至此分三段：出、行、受", concl="朙者，非光之謂，乃月照窗牖"),
240: dict(key="囧", py="jiǒng", xiang="窗格縱橫", jie="牖", tong="（窘迫之貌）",
          note="明從縫裏進來：全通則光散，全隔則光絕，唯有格才使光成用", concl="囧者，非明之謂，乃牖之通光"),
241: dict(key="夕", py="xī", xiang="月半見", jie="半", tong="多 · 夜",
          note="月未全出為夕，已全出為夜；時間從「一半」認出", concl="夕者，非夜之謂，乃月半見"),
242: dict(key="多", py="duō", xiang="二夕相疊", jie="重", tong="夥 · 奓",
          note="重夕為多，重日為疊；多者時間的重複，不是空間的堆積", concl="多者，非數之謂，乃重夕"),
243: dict(key="毌", py="guàn", xiang="一橫貫貝", jie="持", tong="貫",
          note="能持者先能穿；一繩穿眾貝則成貫——與束同理：約而後可計", concl="毌者，非貫之謂，乃穿而持之"),
244: dict(key="𢎘", py="hán", xiang="苞中含未出", jie="含", tong="函 · 涵",
          note="未發之物比已發之物更滿：一開則散於外；含之愈久，發之愈盛", concl="𢎘者，非花之謂，乃含而未發"),
245: dict(key="𣐺", py="hàn", xiang="苞鼓而口未啟", jie="盛", tong="（菡萏）",
          note="荷未開者曰菡萏、已開者曰芙蓉；前者之評不在後者之下", concl="𣐺者，非盛之謂，乃草木含苞之盛"),
246: dict(key="𠧪", py="tiáo", xiang="莖下垂實", jie="垂", tong="（條）",
          note="花開向上取勢，果結向下承重；方向一轉即是一季", concl="𠧪者，非實之謂，乃垂實"),
247: dict(key="齊", py="qí", xiang="三穗上平", jie="平", tong="劑 · 齋 · 齏",
          note="齊是高處的等高，不是低處的相同；削低以求平不是齊，是伐", concl="齊者，非等之謂，乃穗上平"),
248: dict(key="朿", py="cì", xiang="枝端出銳", jie="芒", tong="刺 · 棗",
          note="尖是最省的防衛：一木不必有甲，一枝之端加一尖則獸不敢近", concl="朿者，非刺之謂，乃木之芒"),
249: dict(key="片", py="piàn", xiang="木之半", jie="判", tong="版 · 牒 · 牘 · 牖",
          note="整木不可寫，剖而為片則可為牘；文明之始多在此一刀", concl="片者，非半之謂，乃判木"),
250: dict(key="鼎", py="dǐng", xiang="三足兩耳", jie="和", tong="鼐 · 鼒",
          note="一足則傾、二足則搖、三足乃定；和不是態度是結構——先穩後調", concl="鼎者，非器之謂，乃和五味之寶"),
})


FIG2.update({
251: dict(key="克", py="kè", xiang="屋下刻木", jie="任", tong="（不列屬字）",
          note="「能」的本義是擔得起：不是打贏，是扛住；先能任而後能勝", concl="克者，非勝之謂，乃肩之謂"),
252: dict(key="彔", py="lù", xiang="木上刻痕", jie="刻", tong="錄 · 祿 · 綠",
          note="記錄之始是刻不是寫：刻入木三分，改不掉；凡被錄者都已刻在木上", concl="彔者，非錄之謂，乃刻木而見其跡"),
253: dict(key="禾", py="hé", xiang="一株垂穗", jie="時", tong="秦 · 稱 · 程 · 種",
          note="谷之名為禾，因它生得準時：二月生八月熟，恰在四時之中", concl="禾者，非穀之謂，乃得時之中"),
254: dict(key="秝", py="lì", xiang="二禾留隙", jie="適", tong="（歷 · 曆）",
          note="疏密之間有一個可數的度；不以密為勤，留其隙而各得其養", concl="秝者，非稀之謂，乃二禾之間有其適"),
255: dict(key="黍", py="shǔ", xiang="散穗而下三點", jie="黏", tong="黎 · 黏",
          note="黏是可用的性質不是缺陷：散者易炊而難聚，黏者難炊而能合", concl="黍者，非禾之謂，乃黏者"),
256: dict(key="香", py="xiāng", xiang="上黍下甘", jie="芳", tong="馨",
          note="香是穀氣不是花氣：古人聞香先想到飯熟；香在器，馨在室", concl="香者，非氣之謂，乃黍甘相合"),
257: dict(key="米", py="mǐ", xiang="十字四點", jie="實", tong="粱 · 粒 · 精 · 氣",
          note="米是「去」出來的：不在多，在淨；全者可以久藏，精者可以即食", concl="米者，非粟之謂，乃去殼之實"),
258: dict(key="毇", py="huǐ", xiang="米與杵", jie="數", tong="（不列屬字）",
          note="加工是有賬的：一斛得八斗，所損不是損耗，是度；每一分精都對應一分失", concl="毇者，非舂之謂，乃舂而有定數"),
259: dict(key="臼", py="jiù", xiang="凹槽中一點", jie="受", tong="舂",
          note="臼的全部意義是「凹」：掘地為臼，是把器變成處", concl="臼者，非器之謂，乃受舂之處"),
260: dict(key="凶", py="xiōng", xiang="地穿成坑", jie="陷", tong="兇",
          note="凶不是「壞」是「會掉下去」：凡讓人踏空的處所都是凶", concl="凶者，非惡之謂，乃地穿而陷"),
261: dict(key="𣎳", py="pìn", xiang="莖下二分", jie="分", tong="（不列屬字）",
          note="有用的東西常在裏面，須剝出來；皮與骨不分，則同棄", concl="𣎳者，非枲之謂，乃取其莖皮"),
262: dict(key="𣏟", py="pài", xiang="二細莖並立", jie="微", tong="麻",
          note="功不必在巨：一繩之微可系千鈞；世人重可見之形，器用之利常在不可見之微", concl="𣏟者，非麻之謂，乃微纖為功"),
263: dict(key="麻", py="má", xiang="廣下二麻", jie="治", tong="靡",
          note="野裏長的不算麻，屋下剝的才算；草木之名一加「广」，就成了工之名", concl="麻者，非草之謂，乃人所治於屋下"),
264: dict(key="尗", py="shū", xiang="莢中二粒", jie="莢", tong="（不列屬字）",
          note="豆之可貴在能自裹：有莢之實可以久藏，故為百穀之備", concl="尗者，非豆之謂，乃豆生之形"),
265: dict(key="耑", py="duān", xiang="根芽俱在", jie="端", tong="（喘 · 湍）",
          note="端不是「一頭」是「初生那一點」；今言端多指末，古義正相反", concl="耑者，非端之謂，乃初生之題"),
266: dict(key="韭", py="jiǔ", xiang="地上三叢", jie="久", tong="（不列屬字）",
          note="「久」不是「老」是「可再生」：一割一長，割而不絕，故能久", concl="韭者，非菜之謂，乃一種而久"),
267: dict(key="瓜", py="guā", xiang="蔓上垂瓜", jie="垂", tong="瓞 · 瓣",
          note="瓜不懸則不熟，人不待則不得：一物之成須有一段「掛着不動」的時間", concl="瓜者，非實之謂，乃蔓上之垂"),
})


FIG2.update({
268: dict(key="瓠", py="hù", xiang="蔓上葫蘆", jie="器", tong="（不列屬字）",
          note="同一物可食者可瓜、可用者曰瓠：實者一時之食，殼者長久之器", concl="瓠者，非瓜之謂，乃可剖而為器"),
269: dict(key="宀", py="mián", xiang="兩坡交覆", jie="覆", tong="宇 · 宙 · 宗 · 室 · 官",
          note="屋的本事是把天擋住：宀只畫頂不畫壁，深者賴訓釋補之", concl="宀者，非屋之謂，乃交覆而深"),
270: dict(key="宫", py="gōng", xiang="宀下二室相連", jie="室", tong="（不列屬字）",
          note="宮本義比殿樸素：一名之專，往往不是義之進，而是權之集", concl="宫者，非殿之謂，乃一宀之下眾室相連"),
271: dict(key="呂", py="lǚ", xiang="二節相屬", jie="連", tong="（不列屬字）",
          note="一身之力不在骨之堅，在節之相承；心呂之臣，不顯其力而承其重", concl="呂者，非骨之謂，乃脊之相連"),
272: dict(key="穴", py="xué", xiang="宀下二分", jie="可居", tong="穿 · 空 · 窻 · 竊",
          note="洞者偶然之空，穴者經營之室；空處不值錢，可居的空處才值錢", concl="穴者，非洞之謂，乃土室可居"),
273: dict(key="㝱", py="mèng", xiang="宀下側臥", jie="覺", tong="夢 · 寤",
          note="夢不是「無」，是身止而心行：宀為臥處，疒為倚不能動", concl="㝱者，非寐之謂，乃寐而有覺"),
274: dict(key="疒", py="nè", xiang="人倚於橫", jie="倚", tong="疾 · 痛 · 瘧 · 癢",
          note="病的第一個徵候不是疼，是「靠」；久倚者雖無病象，亦已入疒之形", concl="疒者，非病之謂，乃倚"),
275: dict(key="冖", py="mì", xiang="一橫兩垂", jie="覆", tong="冠 · 冢",
          note="覆的關鍵在兩垂不在中橫：凡覆不垂者，只是懸空一塊板", concl="冖者，非蓋之謂，乃覆而下垂"),
276: dict(key="𠔼", py="mǎo", xiang="內外二覆", jie="重", tong="（不列屬字）",
          note="多一層覆不只是多一層布，是多一層保；能久存者多半有兩層", concl="𠔼者，非覆之謂，乃重覆"),
277: dict(key="冃", py="mào", xiang="冂內二飾", jie="頭衣", tong="冒",
          note="帽的本義是覆首不是飾首；文盛而用亡，冠遂成為禮器", concl="冃者，非帽之謂，乃頭衣"),
278: dict(key="㒳", py="liǎng", xiang="一覆下二人", jie="再", tong="兩",
          note="「兩」不是任意的二，是配得上的二；數可孤，偶不可孤", concl="㒳者，非二之謂，乃再"),
279: dict(key="网", py="wǎng", xiang="冂下交目", jie="結", tong="羅 · 罩 · 罟 · 罪",
          note="网之能在有目不在有線：放過水，留住魚；凡立法者皆當學网", concl="网者，非繩之謂，乃結繩而取"),
280: dict(key="襾", py="yà", xiang="上下俱覆", jie="俱", tong="覆 · 覈",
          note="只覆其下猶通，上下俱覆則內外斷絕；考事必兩面俱到，方稱覈", concl="襾者，非覆之謂，乃上下俱覆"),
281: dict(key="巾", py="jīn", xiang="一覆一系", jie="佩", tong="帥 · 帶 · 幕 · 席 · 幅",
          note="布待裁，巾已系；一物之成不在其質，在有所屬", concl="巾者，非布之謂，乃佩"),
282: dict(key="巿", py="fú", xiang="橫下垂幅", jie="蔽", tong="（韍 · 紱）",
          note="衣之始不是為暖，是為遮；一蔽膝之微，可見文勝質之全程", concl="巿者，非衣之謂，乃蔽前"),
283: dict(key="帛", py="bó", xiang="白下承巾", jie="繒", tong="錦",
          note="帛之貴在素：須繭淨絲勻織密才見本色；文必以質為地", concl="帛者，非絲之謂，乃成幅之繒"),
284: dict(key="白", py="bái", xiang="入合二", jie="陰", tong="皎 · 皙 · 皤",
          note="白在古色系裏不是起點是收斂：萬物色退而歸素，是為白", concl="白者，非色之謂，乃入合二"),
})


FIG2.update({
285: dict(key="㡀", py="bì", xiang="衣中裂", jie="敗", tong="敝",
          note="許慎不立完衣而立敗衣：新衣只見其色，敗衣才見其經緯", concl="㡀者，非衣之謂，乃敗之謂"),
286: dict(key="黹", py="zhǐ", xiang="鍼線入布", jie="紩", tong="黼 · 黻",
          note="繡不是畫，是縫：畫可洗去，繡不可拆，文與質合為一體", concl="黹者，非繡之謂，乃以鍼貫縷而紩之"),
287: dict(key="人", py="rén", xiang="側立之形", jie="形", tong="保 · 仁 · 信",
          note="人的第一筆是側著站：不作正面、不作全身，只取一臂一脛", concl="人者，非萬物之靈之謂，乃臂脛之形"),
288: dict(key="𠤎", py="huà", xiang="人形倒置", jie="變", tong="化",
          note="變之相是倒：不換其人，只換其向，即成別物", concl="𠤎者，非化之謂，乃倒人之謂"),
289: dict(key="匕", py="bǐ", xiang="二形相迎", jie="相向", tong="旨 · 老 · 尼",
          note="比之所以成立，在二人相向而不相背；一律之物，無從比起", concl="匕者，非匙之謂，乃反人之謂"),
290: dict(key="从", py="cóng", xiang="二人同向", jie="聽", tong="從 · 並",
          note="身從而心不聽是貌從，心聽而身不隨是空聽，二者皆不全", concl="从者，非隨之謂，乃相聽"),
291: dict(key="比", py="bǐ", xiang="二人相向", jie="密", tong="皆",
          note="從者同向故相隨，比者相向故相見；欲相親者，先須轉向", concl="比者，非近之謂，乃密"),
292: dict(key="北", py="běi", xiang="二人相背", jie="背", tong="冀",
          note="不和一相是各自朝外：關係之壞不在吵，而在轉身", concl="北者，非方之謂，乃背之謂"),
293: dict(key="丘", py="qiū", xiang="四方高中夾下", jie="非人所為", tong="虛",
          note="人作之臺可毀，天成之丘不可移；尊者多非人力所成", concl="丘者，非山之謂，乃非人所為之高"),
294: dict(key="㐺", py="yín", xiang="三人並立", jie="立", tong="眾",
          note="三人相擠不算眾，三人各立其位才是眾；秩序之始在各有其立", concl="㐺者，非眾之謂，乃眾立"),
295: dict(key="𡈼", py="tǐng", xiang="物出地挺生", jie="挺", tong="望 · 重",
          note="善之相是直：物出土而直上，無倚無曲", concl="𡈼者，非善之謂，乃挺生"),
296: dict(key="重", py="zhòng", xiang="積而厚", jie="厚", tong="量",
          note="重的本義不是沉，是厚：厚則壓手，壓手則覺重", concl="重者，非輕之對之謂，乃厚"),
297: dict(key="臥", py="wò", xiang="人俯伏於地", jie="伏", tong="監",
          note="臥不是躺平，是伏：身低而目下，是有所守的姿態", concl="臥者，非睡之謂，乃伏而休"),
298: dict(key="身", py="shēn", xiang="肩至足之幹", jie="幹", tong="軀",
          note="頭足之外，肩至腰者為身；身者，支點", concl="身者，非體之謂，乃躳"),
299: dict(key="㐆", py="yī", xiang="身反向", jie="歸", tong="殷",
          note="歸的本相是掉頭：身既向前，歸則向後，不改其人只改其向", concl="㐆者，非反身之謂，乃歸"),
300: dict(key="衣", py="yī", xiang="覆二人之形", jie="依", tong="裏 · 袞 · 表 · 裳",
          note="衣之所以為衣，在可依：一人不足見覆，二人乃見其廣", concl="衣者，非布之謂，乃人之所依"),
301: dict(key="裘", py="qiú", xiang="皮衣毛外向", jie="皮", tong="求",
          note="裘之貴在毛尚在：不去毛、不加染，最省工的衣也是最古的衣", concl="裘者，非衣之謂，乃以皮為衣"),
})


FIG2.update({
302: dict(key="老", py="lǎo", xiang="須髮變白", jie="白", tong="考 · 耆 · 耋",
          note="老不是一種狀態，是一個過程走到可見處；年老未必衰", concl="老者，非年之謂，乃須髮變白"),
303: dict(key="毛", py="máo", xiang="三筆斜出末上卷", jie="末", tong="氈 · 毨",
          note="凡物之觸外者皆在末；末不存，則本雖在而無用", concl="毛者，非髮之謂，乃覆體之細"),
304: dict(key="毳", py="cuì", xiang="三毛相疊", jie="細", tong="（不列屬字）",
          note="「三」不是三根，是極；凡以數表極者，其數必虛", concl="毳者，非毛之謂，乃毛之最細"),
305: dict(key="尸", py="shī", xiang="人偃於席", jie="陳", tong="屋 · 居 · 展 · 層",
          note="尸的本義是代表不是遺體：祭時之尸代神而立，臥而不動", concl="尸者，非死之謂，乃陳"),
306: dict(key="尺", py="chǐ", xiang="以手為法", jie="準", tong="咫",
          note="度量的起點不是標準器，是身體；器可壞，法不可壞", concl="尺者，非寸之謂，乃十寸之準"),
307: dict(key="尾", py="wěi", xiang="到毛在尸後", jie="微", tong="屬",
          note="尾不是後面，是末端而仍屬於身；正生為毛，倒生為尾", concl="尾者，非末之謂，乃到毛"),
308: dict(key="履", py="lǚ", xiang="舟形承足", jie="依", tong="屨",
          note="在下而承者，功最大而名最小——履是其一", concl="履者，非鞋之謂，乃足所依"),
309: dict(key="舟", py="zhōu", xiang="刳木中空", jie="浮", tong="船",
          note="舟的本事不是行水，是不沉：先能浮，然後能行", concl="舟者，非船之謂，乃刳木而使浮"),
310: dict(key="方", py="fāng", xiang="二舟相并", jie="并", tong="（舫）",
          note="方的本義是併不是四角：兩舟並則穩，穩則可載重", concl="方者，非圓之對之謂，乃併船"),
311: dict(key="儿", py="rén", xiang="屈身在下", jie="屈", tong="兄 · 皃 · 先",
          note="兒不是小孩，是人之下者：在上者直，在下者屈", concl="儿者，非人之別體之謂，乃人之屈"),
312: dict(key="兄", py="xiōng", xiang="口在儿上", jie="長", tong="（不列屬字）",
          note="兄之為兄在口不在年：年長而無口，只是先出", concl="兄者，非親之謂，乃長"),
313: dict(key="兂", py="zān", xiang="簪貫首側", jie="固", tong="簪",
          note="笄之用不在飾，在固髮；禮之始多是使物不亂的小器", concl="兂者，非簪之謂，乃笄首之器"),
314: dict(key="皃", py="mào", xiang="白象人面", jie="儀", tong="貌",
          note="皃不是臉，是臉所呈之儀：面者肉，儀者度", concl="皃者，非貌之謂，乃頌儀"),
315: dict(key="𠑹", py="gǔ", xiang="左右皆蔽", jie="蔽", tong="（瞽）",
          note="盲不是無目，是有所蔽：目仍在，光不入", concl="𠑹者，非盲之謂，乃蔽"),
316: dict(key="先", py="xiān", xiang="儿在其上", jie="進", tong="兟",
          note="先的本義是走在前面，不是起得早：時之早未必位之先", concl="先者，非早之謂，乃前行"),
317: dict(key="秃", py="tū", xiang="人上禾形", jie="無", tong="（不列屬字）",
          note="秃所取是禾之秀而不實：禾至秋而穗落，落則見稈", concl="秃者，非光之謂，乃無髮"),
318: dict(key="見", py="jiàn", xiang="目加於身", jie="得", tong="視 · 覿 · 觀",
          note="視者舉目，見者入目；視而不見非無目，是目未用", concl="見者，非視之謂，乃目之用"),
})


FIG2.update({
319: dict(key="覞", py="yào", xiang="二目相並", jie="並", tong="（不列屬字）",
          note="共見不是各見兩次，是同一處同一時；各看各的，雖百目亦不相謀", concl="覞者，非視之謂，乃竝視"),
320: dict(key="欠", py="qiàn", xiang="張口氣上出", jie="氣", tong="吹 · 歌 · 歔",
          note="欠不是困，是氣之出而身得舒；疲極而欠，是身體最老實的一次調息", concl="欠者，非張口之謂，乃氣之上出"),
321: dict(key="㱃", py="yǐn", xiang="張口而納", jie="歠", tong="（飲）",
          note="飲的動作是吸不是倒；以食道飲，則嗆", concl="㱃者，非水之謂，乃歠"),
322: dict(key="㳄", py="xián", xiang="口開液下", jie="慕", tong="（羨）",
          note="涎不是分泌，是有所欲而身先應：身比心更早承認", concl="㳄者，非唾之謂，乃慕而出"),
323: dict(key="旡", py="jì", xiang="人反向氣逆", jie="逆", tong="既",
          note="氣的反正就是身之順逆：同一口同一氣，向反則病", concl="旡者，非無之謂，乃氣逆不得息"),
324: dict(key="頁", py="xié", xiang="首在儿上", jie="首", tong="頂 · 顛 · 頌 · 顏",
          note="頁之為部是一切關於頭的部；書葉之頁只是後起借用", concl="頁者，非書葉之謂，乃頭"),
325: dict(key="𦣻", py="shǒu", xiang="頭之輪廓", jie="形", tong="脜",
          note="頭這個字只取輪廓：五官各有所司，頭之為頭是所居之處", concl="𦣻者，非五官之謂，乃頭之形"),
326: dict(key="面", py="miàn", xiang="顏前之框", jie="前", tong="靦 · 靨",
          note="面是朝外的那一面；以面代人，是以所呈者當所是", concl="面者，非臉之謂，乃顏前"),
327: dict(key="丏", py="miǎn", xiang="目上有覆", jie="蔽", tong="（不列屬字）",
          note="不見的原因在有物在中：光被截，非目有缺", concl="丏者，非乞之謂，乃蔽"),
328: dict(key="首", py="shǒu", xiang="頭上有髮", jie="髮", tong="䭬 · 頓首之古文",
          note="首與首之古文是同頭而有髮無髮兩種畫法；寧可重，不肯混", concl="首者，非頭之謂，乃髮所聚"),
329: dict(key="𥄉", py="jiāo", xiang="首倒懸", jie="倒", tong="縣",
          note="到首是以形為義：刑之示眾，正在其倒；殺者止其命，示者警其餘", concl="𥄉者，非梟之謂，乃到首"),
330: dict(key="須", py="xū", xiang="面上之毛", jie="面毛", tong="須之或體",
          note="須不是鬍子，是面上的毛：眉鬚皆在其中", concl="須者，非鬚之謂，乃面毛"),
331: dict(key="彡", py="shān", xiang="三筆平行", jie="飾", tong="形 · 彰",
          note="一物之為飾在有節而不亂：三筆各守其距才是文，亂塗只是污", concl="彡者，非毛之謂，乃毛飾畫文"),
332: dict(key="彣", py="wén", xiang="彡與文合", jie="有", tong="彥",
          note="文者錯畫之形，彣者具此形之貌；同源而兩性", concl="彣者，非文之謂，乃有文之貌"),
333: dict(key="文", py="wén", xiang="二筆交錯", jie="錯", tong="斐",
          note="文的本義是紋不是字：交則有別，錯則成章", concl="文者，非字之謂，乃錯畫"),
334: dict(key="髟", py="biāo", xiang="長上三筆揚", jie="長", tong="髮 · 鬢 · 髻",
          note="髟專為髮立部，是許書對身之一物的鄭重：髟部屬字近百", concl="髟者，非髮之謂，乃長髮猋猋"),
335: dict(key="后", py="hòu", xiang="厂下口與人", jie="繼", tong="（不列屬字）",
          note="后的本義是承不是末：承先君之體，出令於四方", concl="后者，非後之謂，乃繼體之君"),
})


FIG2.update({
336: dict(key="司", py="sī", xiang="反向受事", jie="反", tong="（不列屬字）",
          note="后与司是一枚印的反正：君出令，臣受令，形不动而向相反", concl="司者，非官之謂，乃反后而受事"),
337: dict(key="巵", py="zhī", xiang="圜器下卩", jie="節", tong="（不列屬字）",
          note="圜者不满则倾，满则覆，故曰所以节饮食", concl="巵者，非杯之謂，乃節飲食之圜器"),
338: dict(key="卩", py="jié", xiang="两半相合", jie="合", tong="令 · 卻",
          note="一分为二，各持其半，合之则验；故其形作相合", concl="卩者，非節之謂，乃相合之信"),
339: dict(key="印", py="yìn", xiang="爪持卩下按", jie="按", tong="抑",
          note="印之本训是按不是章；以爪持卩而下按，故其反文为抑", concl="印者，非章之謂，乃以爪持信而下按"),
340: dict(key="色", py="sè", xiang="人上有气", jie="氣", tong="（不列屬字）",
          note="色不是颜色是气：人有所受，气即上于面", concl="色者，非采之謂，乃顏气"),
341: dict(key="𠨍", py="qīng", xiang="二卩相向", jie="制", tong="卿",
          note="许书自注阙者，是不肯以未定之说充数：形既存，音宁标阙", concl="𠨍者，非卿之謂，乃事之制"),
342: dict(key="辟", py="bì", xiang="卩辛与口", jie="法", tong="嬖",
          note="卩主节制，辛主罪，口主宣布；缺一则法不成法", concl="辟者，非刑之謂，乃法"),
343: dict(key="勹", py="bāo", xiang="一笔曲包", jie="裹", tong="匍 · 匊 · 旬",
          note="包行而勹废；一字既废，其形犹存于偏旁", concl="勹者，非包之謂，乃曲形所裹"),
344: dict(key="包", py="bāo", xiang="勹中裹巳", jie="妊", tong="胞 · 匏",
          note="外者为勹，内者为巳；一裹一藏，母子之界分明", concl="包者，非裹之謂，乃褢妊"),
345: dict(key="茍", py="jí", xiang="羊省与口", jie="敕", tong="敬",
          note="敬从茍出：敬不是对人行礼，是先自急敕", concl="茍者，非苟且之謂，乃自急敕"),
346: dict(key="鬼", py="guǐ", xiang="甶下儿与厶", jie="歸", tong="魄 · 魅 · 鬽",
          note="鬼之为言归也：死不是消失，是归", concl="鬼者，非怪之謂，乃人之所歸"),
347: dict(key="甶", py="fú", xiang="鬼头之框", jie="形", tong="（不列屬字）",
          note="许书常以局部立部，故鬼头得自成一部", concl="甶者，非面之謂，乃鬼頭之形"),
348: dict(key="厶", py="sī", xiang="一卷自闭", jie="營", tong="篡 · 㕗",
          note="自营者以一己之利为首，故其形只作一卷，不与人接", concl="厶者，非私之謂，乃自營"),
349: dict(key="嵬", py="wéi", xiang="三峰不平", jie="險", tong="巍",
          note="凡高者少平；不平则难行，故嵬有险意", concl="嵬者，非高之謂，乃高而不平"),
350: dict(key="山", py="shān", xiang="三峰有石", jie="宣", tong="崇 · 岑 · 崩 · 嵒",
          note="许慎以声训立义：山之所以为山，在能宣散地气而生万物", concl="山者，非石之謂，乃宣气而生萬物"),
351: dict(key="屾", py="shēn", xiang="二山并立", jie="並", tong="（不列屬字）",
          note="一山不足以为众，二山并立而势成", concl="屾者，非山之謂，乃二山並立"),
352: dict(key="屵", py="è", xiang="山临厓", jie="界", tong="岸",
          note="岸之所以为岸，在高与界：山临水而陡，故从山从厂", concl="屵者，非岸之謂，乃岸之高"),
})


FIG2.update({
353: dict(key="广", py="yǎn", xiang="一面下之屋", jie="因", tong="庠 · 序 · 庭 · 廚",
          note="只一边下者，故可受众人；屋之广者，非其大，是其一面敞开", concl="广者，非廣之謂，乃因厂爲屋"),
354: dict(key="厂", py="hǎn", xiang="厓岩一面", jie="厓", tong="厓 · 厃 · 仄",
          note="厓者，山石之边；人可居者，非其高，是其内凹可藏", concl="厂者，非岸之謂，乃山石之厓巖"),
355: dict(key="丸", py="wán", xiang="圜而侧转", jie="轉", tong="（不列屬字）",
          note="从反仄：仄者侧也，反侧则转；凡丸皆不能自止", concl="丸者，非圓之謂，乃傾側而轉"),
356: dict(key="危", py="wēi", xiang="人立厓上", jie="懼", tong="（不列屬字）",
          note="危不是险，是在高处而心生惧；惧而后止，止而后安", concl="危者，非險之謂，乃在高而懼"),
357: dict(key="石", py="shí", xiang="厂下之口", jie="堅", tong="碑 · 硯 · 磨 · 碎",
          note="石从厂下口：口者，其块然之形；一石在山，即为山之骨", concl="石者，非塊之謂，乃山石"),
358: dict(key="長", py="cháng", xiang="兀与倒亡", jie="久", tong="肆 · 镸",
          note="长不是量，是久：久则变化，变化而后见其长", concl="長者，非短之對之謂，乃久遠"),
359: dict(key="勿", py="wù", xiang="旗柄三游", jie="趣", tong="旆",
          note="勿本为旗，旗所以趣民；勿勿者，急遽之貌。今「勿」为禁止，是趣之反", concl="勿者，非禁之謂，乃旗以趣民"),
360: dict(key="冄", py="rǎn", xiang="毛弱下垂", jie="弱", tong="（不列屬字）",
          note="冄冄者，毛之细而下垂：柔而非断，故其字无骨", concl="冄者，非毛之謂，乃毛冄冄"),
361: dict(key="而", py="ér", xiang="颊毛下垂", jie="頰", tong="耏 · 耐",
          note="而本为颊毛，借为虚字而其形遂隐；虚字之用，多自实形借来", concl="而者，非虛字之謂，乃頰毛"),
362: dict(key="豕", py="shǐ", xiang="毛足有尾", jie="竭", tong="豬 · 豨 · 豢",
          note="竭其尾故谓之豕：尾垂不尽，正是豕之态；许慎辨豕彘之混，以声为证", concl="豕者，非彘之謂，乃竭其尾之豕"),
363: dict(key="㣇", py="yì", xiang="彑下毛足", jie="豪", tong="（不列屬字）",
          note="修豪兽者，长毛如笔管；此字唯存部首，而其形尚可辨", concl="㣇者，非豕之謂，乃脩豪之獸"),
364: dict(key="彑", py="jì", xiang="豕头之锐", jie="銳", tong="㣇 · 彖",
          note="一头之形而立一部：锐而上见，是豕之所以为豕", concl="彑者，非頭之謂，乃豕頭之銳"),
365: dict(key="豚", py="tún", xiang="小豕", jie="小", tong="（不列屬字）",
          note="豚从彖省而从又持肉：小豕之所以可献，在其小", concl="豚者，非豕之謂，乃小豕"),
366: dict(key="豸", py="zhì", xiang="长脊伏行", jie="伺", tong="豹 · 貍 · 貓",
          note="欲有所司杀形：伏而伺者，不先动；猛兽之德在忍", concl="豸者，非蟲之謂，乃長脊而伺殺"),
367: dict(key="𤉡", py="sì", xiang="野牛之形", jie="野", tong="（不列屬字）",
          note="如野牛而青：一物之形自成一字，不借他字", concl="𤉡者，非牛之謂，乃如野牛而青"),
368: dict(key="易", py="yì", xiang="守宫之形", jie="變", tong="（不列屬字）",
          note="易本为蜥易：善变者莫如守宫，故借为变易之易", concl="易者，非變之謂，乃蜥易"),
369: dict(key="象", py="xiàng", xiang="长鼻牙之兽", jie="形", tong="（不列屬字）",
          note="象之字即是象之形：一兽之巨，足以为「形」之总名", concl="象者，非像之謂，乃長鼻牙之獸"),
})


FIG2.update({
370: dict(key="馬", py="mǎ", xiang="头髦尾四足", jie="武", tong="駒 · 駿 · 騁 · 驕",
          note="马何以训怒？马之行不由人，其性先奋；怒者，其力之未驯", concl="馬者，非畜之謂，乃怒而武者"),
371: dict(key="𢊁", py="zhì", xiang="一角之牛形", jie="直", tong="（不列屬字）",
          note="决讼令触不直：此兽之设，不在能触，在不曲", concl="𢊁者，非獸之謂，乃觸不直者"),
372: dict(key="鹿", py="lù", xiang="头角四足", jie="角", tong="麋 · 麈 · 麛",
          note="鸟鹿足相似故从匕：角者其荣，足者其同", concl="鹿者，非獸之謂，乃頭角之形"),
373: dict(key="麤", py="cū", xiang="三鹿并驰", jie="超", tong="（不列屬字）",
          note="行超远者，三鹿之疾；故粗者非疏，是「一跃而过」", concl="麤者，非粗之謂，乃行超遠"),
374: dict(key="㲋", py="chuò", xiang="兔头鹿足", jie="合", tong="毚",
          note="头与兔同、足与鹿同：一兽而合二形，许书以此见「合」", concl="㲋者，非兔之謂，乃兔頭鹿足"),
375: dict(key="兔", py="tù", xiang="踞而后尾", jie="踞", tong="逸 · 冤 · 婏",
          note="象踞者，兔之常姿；其尾在后，故善逃", concl="兔者，非獸之謂，乃踞而後尾"),
376: dict(key="萈", py="huán", xiang="山羊毛细角", jie="細", tong="（不列屬字）",
          note="角细则不争，故山羊以「细角」为别", concl="萈者，非羊之謂，乃山羊細角"),
377: dict(key="犬", py="quǎn", xiang="垂耳长体", jie="畫", tong="狗 · 獒 · 狡 · 猖",
          note="孔子曰视犬之字如画狗也：此字是画，不是记", concl="犬者，非狗之謂，乃有縣蹏者"),
378: dict(key="㹜", py="yín", xiang="二犬相向", jie="齧", tong="（不列屬字）",
          note="二犬相啮，义见于形；争者不必有辞，其形即是", concl="㹜者，非犬之謂，乃兩犬相齧"),
379: dict(key="鼠", py="shǔ", xiang="穴虫之形", jie="穴", tong="（不列屬字）",
          note="穴虫之总名：一「穴」字，定其全部之居", concl="鼠者，非蟲之謂，乃穴蟲之總名"),
380: dict(key="能", py="néng", xiang="熊属而足似鹿", jie="耐", tong="（不列屬字）",
          note="能本为熊属，借为「能」；力之所及，本于身之耐", concl="能者，非力之謂，乃熊屬"),
381: dict(key="熊", py="xióng", xiang="似豕而山居", jie="蟄", tong="（不列屬字）",
          note="山居冬蛰：一兽之能，在其肯藏", concl="熊者，非猛之謂，乃山居而冬蟄"),
382: dict(key="火", py="huǒ", xiang="炎而上", jie="燬", tong="煇 · 爇 · 炎 · 焱",
          note="火训燬：其德在毁；火之有用，正在其能毁物而成物", concl="火者，非光之謂，乃燬"),
383: dict(key="炎", py="yán", xiang="二火相重", jie="上", tong="（不列屬字）",
          note="火光上也：火之性向上，故其字重火而焰上出", concl="炎者，非熱之謂，乃火光上"),
384: dict(key="黑", py="hēi", xiang="炎上出囱", jie="熏", tong="黔 · 黠 · 黮",
          note="火所熏之色：黑不是色之名，是烟之迹", concl="黑者，非色之謂，乃火所熏"),
385: dict(key="囱", py="chuāng", xiang="屋上之孔", jie="通", tong="窗",
          note="在墙曰牖，在屋曰囱：同一孔，位不同则名不同", concl="囱者，非窗之謂，乃屋上之通"),
386: dict(key="焱", py="yàn", xiang="三火相聚", jie="華", tong="（不列屬字）",
          note="火华者，焰之散而为花；火之盛，不在高而在散", concl="焱者，非火之謂，乃火華"),
})

FIG2.update({
387: dict(key="炙", py="zhì", xiang="肉在火上", jie="炮", tong="（不列屬字）",
          note="炮肉也：炙之为炙，全在「在火上」三字；熟者非其本，近火乃其本", concl="炙者，非肉之謂，乃肉在火上"),
388: dict(key="赤", py="chì", xiang="大而火", jie="南", tong="（不列屬字）",
          note="南方色也：赤不自立为色，须得火而后成；火者其父", concl="赤者，非色之謂，乃南方之火色"),
389: dict(key="大", py="dà", xiang="象人形", jie="人", tong="（部屬眾，見後課）",
          note="天大、地大、人亦大：三才并举而以人形写之，故大字是一人张臂而立", concl="大者，非巨之謂，乃象人形"),
390: dict(key="亦", py="yì", xiang="大而两旁有点", jie="腋", tong="（不列屬字）",
          note="人之臂亦也：亦者腋之本字，今人只知其借义「也」，本义遂亡", concl="亦者，非也之謂，乃人之臂亦"),
391: dict(key="夨", py="zè", xiang="倾头之人", jie="傾", tong="（不列屬字）",
          note="倾头也：一字只写一动作，头偏即义成", concl="夨者，非侧之謂，乃傾頭"),
392: dict(key="夭", py="yāo", xiang="屈身之人", jie="屈", tong="喬 · 幸",
          note="屈也：夭者身屈，故早死者曰夭——屈而不伸，其命亦屈", concl="夭者，非少之謂，乃屈"),
393: dict(key="交", py="jiāo", xiang="二胫相交", jie="交", tong="（不列屬字）",
          note="交胫也：二足相叠，故交者其形先交，其义后交", concl="交者，非会之謂，乃交脛"),
394: dict(key="𡯁", py="wāng", xiang="一足偏曲", jie="跛", tong="（不列屬字）",
          note="曲胫也：一足曲则全身偏，故尢为一切「不顺」之根", concl="𡯁者，非病之謂，乃曲脛"),
395: dict(key="壺", py="hú", xiang="圜器有盖", jie="藏", tong="（不列屬字）",
          note="昆吾圜器：圜者不漏，盖者不入——壶之德在「守」", concl="壺者，非器之謂，乃昆吾圜器"),
396: dict(key="壹", py="yī", xiang="壶中吉", jie="專", tong="（不列屬字）",
          note="专壹也：气在壶中不得泄，故壹者非数，是「不散」", concl="壹者，非數之謂，乃專壹"),
397: dict(key="㚔", py="niè", xiang="大而持干", jie="驚", tong="（不列屬字）",
          note="所以惊人：有大干犯而触罪者，其形可畏，故名", concl="㚔者，非幸之謂，乃所以驚人"),
398: dict(key="奢", py="shē", xiang="大而张", jie="張", tong="奓",
          note="张也：张者施弓弦——奢非富之谓，是「张开过度」", concl="奢者，非富之謂，乃張"),
399: dict(key="亢", py="gāng", xiang="人颈之形", jie="頸", tong="（不列屬字）",
          note="人颈也：颈为身之柱，故亢有「高」「抗」二义——柱立则高，柱挺则抗", concl="亢者，非高之謂，乃人頸"),
400: dict(key="夲", py="tāo", xiang="大而十", jie="進", tong="夲之或體",
          note="进趣也：大十者兼十人之能，故其进疾", concl="夲者，非本之謂，乃進趣"),
401: dict(key="夰", py="gǎo", xiang="大而八分", jie="放", tong="昊 · 昦",
          note="放也：大而八分，故夰为大分之意——放者逐也，散而不收", concl="夰者，非昊之謂，乃放"),
402: dict(key="大", py="dà", xiang="三才之中", jie="兼", tong="（重出，部首以大字領）",
          note="大部重出此课：前课写其形，此课写其在天地之间——上天下地，人立其中，故曰人亦大", concl="大者，非形之謂，乃三才之中"),
403: dict(key="夫", py="fū", xiang="大而加簪", jie="成", tong="（不列屬字）",
          note="丈夫也：一以象簪，冠而后簪，人二十而冠——夫者，成人之谓", concl="夫者，非男之謂，乃冠而成人"),
})

FIG2.update({
404: dict(key="立", py="lì", xiang="大在一上", jie="住", tong="端 · 竢 · 竦",
          note="住也：人立于地上，故立非「起」之对，是「住」之实——一立，则有其位", concl="立者，非起之謂，乃住"),
405: dict(key="竝", py="bìng", xiang="二立相并", jie="併", tong="（不列屬字）",
          note="併也：二立并而不倚，故「并」非合而为一，是「两存而并行」", concl="竝者，非合之謂，乃併"),
406: dict(key="囟", py="xìn", xiang="头骨之顶未合", jie="通", tong="（不列屬字）",
          note="头会脑盖：婴儿颅顶未合，故囟为「未合之处」——人身唯一留隙之地", concl="囟者，非頂之謂，乃頭會匘蓋"),
407: dict(key="思", py="sī", xiang="囟在心之上", jie="容", tong="慮",
          note="容也：思不在脑而在心，囟在上为通，心在下为受——通而后能容", concl="思者，非想之謂，乃容"),
408: dict(key="心", py="xīn", xiang="心之形", jie="藏", tong="性 · 情 · 志 · 忠",
          note="人心土藏：心居身之中，为一身之主；主者不显，而后百骸听命", concl="心者，非思之謂，乃一身之藏"),
409: dict(key="惢", py="suǒ", xiang="三心相叠", jie="疑", tong="（不列屬字）",
          note="心疑也：一心为心，三心为疑——多心则疑，此会意之最直者", concl="惢者，非心之謂，乃心疑"),
410: dict(key="水", py="shuǐ", xiang="众水并流", jie="準", tong="河 · 江 · 海 · 決",
          note="準也：水取其平，平则可为准；北方之行，中有微阳之气", concl="水者，非流之謂，乃準"),
411: dict(key="沝", py="zhuǐ", xiang="二水并流", jie="二", tong="（不列屬字）",
          note="二水也：一水为水，二水为沝——许书以「重」立形，此与炎、焱同法", concl="沝者，非水之謂，乃二水"),
412: dict(key="瀕", py="bīn", xiang="水厓人止", jie="附", tong="（不列屬字）",
          note="水厓，人所宾附：人至水边而止，故濒为「将及未及」之地", concl="瀕者，非岸之謂，乃水厓人所附"),
413: dict(key="𡿨", py="quǎn", xiang="小流涓涓", jie="涓", tong="（不列屬字）",
          note="水小流也：一细流屈曲而下，是沟洫之始，亦即畎之本", concl="𡿨者，非流之謂，乃水小流"),
414: dict(key="巜", py="kuài", xiang="田間三沟", jie="澮", tong="（不列屬字）",
          note="水流浍浍：𡿨小而巜大，同一水之二态；因以名井田之制", concl="巜者，非溝之謂，乃水流澮澮"),
415: dict(key="川", py="chuān", xiang="三流貫通", jie="貫", tong="州",
          note="贯穿通流水也：川者非水之名，是水之「通」——三流并列而相贯", concl="川者，非水之謂，乃貫穿通流"),
416: dict(key="泉", py="quán", xiang="水自穴出", jie="原", tong="（不列屬字）",
          note="水原也：泉为水之始，出而后成川——源者不择地，择其出", concl="泉者，非水之謂，乃水原"),
417: dict(key="灥", py="xún", xiang="三泉并出", jie="聚", tong="（不列屬字）",
          note="三泉也：一泉为泉，三泉为灥——水之始而众，故其字重", concl="灥者，非泉之謂，乃三泉"),
418: dict(key="永", py="yǒng", xiang="水理之长", jie="長", tong="羕",
          note="长也：永取水之经理绵长，故永非久之名，是水之「不尽」", concl="永者，非久之謂，乃水理之長"),
419: dict(key="𠂢", py="pài", xiang="反永之流", jie="別", tong="（不列屬字）",
          note="水之衺流别也：反永则斜出，斜出则别派——一反之，义即由「长」转为「分」", concl="𠂢者，非流之謂，乃水之衺流別"),
420: dict(key="谷", py="gǔ", xiang="两山夹水", jie="通", tong="谿 · 壑",
          note="泉出通川为谷：谷非山之凹，是水之能「出」；两山之间，水得一路而通", concl="谷者，非山之謂，乃泉出通川"),
})

FIG2.update({
421: dict(key="仌", py="bīng", xiang="水凝成纹", jie="凍", tong="冬 · 凜",
          note="冻也：水至寒而不流，其纹裂而不散——冰非水之死，是水之「止而自守」", concl="仌者，非水之謂，乃凍"),
422: dict(key="雨", py="yǔ", xiang="天云之下垂水", jie="澤", tong="雷 · 雪 · 零 · 霽",
          note="一象天，冂象云，水落其间：一雨之字，三层俱在", concl="雨者，非水之謂，乃水從雲下"),
423: dict(key="雲", py="yún", xiang="回旋之气", jie="气", tong="（不列屬字）",
          note="山川气也：云本作气，气聚而后有形；回转者，其形不定", concl="雲者，非天象之謂，乃山川气"),
424: dict(key="魚", py="yú", xiang="鱼形", jie="水蟲", tong="魴 · 鮪 · 鮫 · 鱖",
          note="水虫也：虫非今之昆虫，凡动物之小者皆曰虫——鱼在水中，故为水之虫", concl="魚者，非泳之謂，乃水蟲"),
425: dict(key="𩺰", py="yú", xiang="二鱼并游", jie="二", tong="（不列屬字）",
          note="二鱼也：一鱼为鱼，二鱼为𩺰——许书以「重」立形，鱼亦从之", concl="𩺰者，非魚之謂，乃二魚"),
426: dict(key="燕", py="yàn", xiang="簋口布翅枝尾", jie="玄", tong="（不列屬字）",
          note="玄鸟也：燕以「玄」名，以其色；布翅枝尾，四字画出其飞", concl="燕者，非鳥之謂，乃玄鳥"),
427: dict(key="龍", py="lóng", xiang="鳞虫之长", jie="變", tong="龔",
          note="能幽能明、能细能巨、能短能长：龙之德在一「能」字——能变，故为鳞虫之长", concl="龍者，非獸之謂，乃鱗蟲之長"),
428: dict(key="飛", py="fēi", xiang="鸟举翼", jie="翥", tong="翼",
          note="鸟翥也：翥者，举而高；飞不是行，是「举」", concl="飛者，非行之謂，乃鳥翥"),
429: dict(key="非", py="fēi", xiang="二翅相背", jie="違", tong="靠 · 靡",
          note="违也：取飞下之翅相背——非者不是否定，是「相背而立」", concl="非者，非否之謂，乃違"),
430: dict(key="卂", py="xùn", xiang="疾飞羽不见", jie="疾", tong="（不列屬字）",
          note="疾飞而羽不见：快至极，则形不可见，只余一影——此许书写「疾」之法", concl="卂者，非飛之謂，乃疾飛"),
431: dict(key="𠃉", py="yà", xiang="玄鸟之形", jie="乙", tong="孔",
          note="玄鸟也，齐鲁之间谓之乙，取其鸣自呼：一字之音，取自鸟之鸣", concl="𠃉者，非鳥之謂，乃玄鳥乙"),
432: dict(key="不", py="bù", xiang="鸟上飞不下", jie="上", tong="否",
          note="鸟飞上翔不下来：不之本义是「上去」，一犹天也——故「不」非否定，是「向上而不返」", concl="不者，非否之謂，乃上翔不下"),
433: dict(key="至", py="zhì", xiang="鸟自高至地", jie="下", tong="到 · 臻",
          note="从高下至地也，一犹地也：不上去，而至下来——二字恰成一对上下", concl="至者，非到之謂，乃下至地"),
434: dict(key="西", py="xī", xiang="鸟在巢上", jie="棲", tong="（不列屬字）",
          note="日在西方而鸟栖，故因以为东西之西：方位之名，取自一鸟归巢之时", concl="西者，非方之謂，乃鳥在巢上"),
435: dict(key="鹵", py="lǔ", xiang="盐地之形", jie="鹹", tong="（不列屬字）",
          note="西方咸地也：卤非盐，是生盐之地——地之性，先于物之味", concl="鹵者，非鹽之謂，乃西方鹹地"),
436: dict(key="鹽", py="yán", xiang="卤上加监", jie="煮", tong="（不列屬字）",
          note="咸也，古者宿沙初作煮海盐：盐之字从卤，盐之事从煮——一物之成，必有其人", concl="鹽者，非鹹之謂，乃煮鹵而成"),
437: dict(key="戶", py="hù", xiang="半门", jie="護", tong="扉 · 扇 · 房",
          note="护也，半门曰户：一扇为户，两扇为门——户之德在「护」，不在「闭」", concl="戶者，非門之謂，乃半門而護"),
})

FIG2.update({
438: dict(key="門", py="mén", xiang="二户相合", jie="聞", tong="閭 · 闔 · 閱",
          note="闻也：门何以训「闻」？门开则外内相闻——门之用，在通其声", concl="門者，非閉之謂，乃聞"),
439: dict(key="耳", py="ěr", xiang="耳之形", jie="聽", tong="（部屬眾，見後課）",
          note="主听也：耳之职唯在「受」，不选不听，故曰主听", concl="耳者，非形之謂，乃主聽"),
440: dict(key="𦣞", py="yí", xiang="颐之形", jie="養", tong="（不列屬字）",
          note="頤之古文也，頤者養也：颐者养也，口车动而上，以嚼物养人——一「养」字，尽颐之职", concl="𦣞者，非頰之謂，乃頤而養"),
441: dict(key="手", py="shǒu", xiang="五指之形", jie="拳", tong="（部屬眾，見後課）",
          note="拳也：手之常状为拳，非张——握而后能持，此手之本", concl="手者，非掌之謂，乃拳"),
442: dict(key="𠦬", py="guāi", xiang="背脊与胁肋", jie="背", tong="（不列屬字）",
          note="背吕也，象胁肋形：中一直为脊，旁出者为肋——一身之柱，隐而不见", concl="𠦬者，非背之謂，乃背呂象脅肋"),
443: dict(key="女", py="nǚ", xiang="敛手跪坐", jie="婦", tong="（部屬眾，見後課）",
          note="妇人也：象敛手跪坐之形——静而后能受，此古之女教，亦古之女相", concl="女者，非性之謂，乃婦人"),
444: dict(key="毋", py="wú", xiang="女而加一横", jie="止", tong="（不列屬字）",
          note="止之也，从女有奸之者：一横截之，故毋为「禁」——禁非空言，是一道划下的线", concl="毋者，非無之謂，乃止之"),
445: dict(key="民", py="mín", xiang="目旁有刃", jie="萌", tong="氓",
          note="众萌也：萌者懵懵无知——古人以「未开之识」释民，非贬，是「可教」", concl="民者，非眾之謂，乃眾萌"),
446: dict(key="丿", py="piě", xiang="右戾一笔", jie="戾", tong="（不列屬字）",
          note="右戾也：一撇之所以为一字，因其走向——笔画之向，即是义", concl="丿者，非筆之謂，乃右戾"),
447: dict(key="𠂆", py="yì", xiang="折木衺銳", jie="曳", tong="（不列屬字）",
          note="曳也，象折木衺锐者形：折木之锐，用以曳物——器之形生于其用", concl="𠂆者，非木之謂，乃曳"),
448: dict(key="乁", py="yí", xiang="反丿而流", jie="流", tong="也",
          note="流也，从反厂：反其向则顺，顺则为流——一字之反，戾转为流", concl="乁者，非反之謂，乃流"),
449: dict(key="氏", py="shì", xiang="山岸欲落之石", jie="崩", tong="（不列屬字）",
          note="巴蜀名山岸胁之旁箸欲落者曰氏：一族之号，取自一块将坠之石——危而后有辨", concl="氏者，非姓之謂，乃岸石欲落"),
450: dict(key="氐", py="dǐ", xiang="氏下加一", jie="至", tong="（不列屬字）",
          note="至也，从氏下箸一，一，地也：石落至地，故氐为「到底」——底字从此", concl="氐者，非低之謂，乃至"),
451: dict(key="戈", py="gē", xiang="平头戟", jie="擊", tong="（部屬眾，見後課）",
          note="平头戟也：戈之横刃平而不上翘，故为「平」之兵——兵之形，即其用", concl="戈者，非兵之謂，乃平頭戟"),
452: dict(key="戉", py="yuè", xiang="大斧", jie="斫", tong="（不列屬字）",
          note="大斧也：斧所以斫；戉大于戈，故其用为「断」不为「刺」", concl="戉者，非戈之謂，乃大斧"),
453: dict(key="我", py="wǒ", xiang="戈在手", jie="自", tong="（不列屬字）",
          note="施身自谓也：我之字从戈——自称之词，原是一手持兵之形。此一字，可见上古之「我」为何物", concl="我者，非身之謂，乃施身自謂"),
454: dict(key="亅", py="jué", xiang="一钩", jie="鉤", tong="（不列屬字）",
          note="钩识也：一钩为记，故亅为「识」——最简之记号，亦是最古之字", concl="亅者，非畫之謂，乃鉤識"),
})

FIG2.update({
455: dict(key="珡", py="qín", xiang="琴之形", jie="禁", tong="（部屬二：瑟、琵）",
          note="禁也：琴何以训「禁」？《白虎通》曰「琴，禁也，以禁止淫邪、正人心也」——乐器而司禁，此其德在声不在声", concl="珡者，非樂之謂，乃禁"),
456: dict(key="𠃊", py="yǐn", xiang="迟曲隐蔽", jie="匿", tong="（不列屬字）",
          note="匿也，象迟曲隐蔽形：一横入而曲下，其形即「藏」之状——字之形，先于字之义", concl="𠃊者，非曲之謂，乃匿"),
457: dict(key="亡", py="wáng", xiang="入而曲走", jie="逃", tong="（不列屬字）",
          note="逃也，从入从乚：入而复曲，是无处可归——「亡」之初义为逃，非死", concl="亡者，非死之謂，乃逃"),
458: dict(key="匸", py="xǐ", xiang="有所挟藏", jie="藏", tong="（部屬數，見後課）",
          note="衺徯有所挟藏也：其器半开而偏曲，正为「藏一半露一半」——比匚更隐", concl="匸者，非受之謂，乃有所俠藏"),
459: dict(key="匚", py="fāng", xiang="受物之器", jie="受", tong="（部屬眾，見後課）",
          note="受物之器，象形：右开口以受，故匚为「容」——匡、匣、匠诸字皆从此", concl="匚者，非方之謂，乃受物之器"),
460: dict(key="曲", py="qū", xiang="器曲受物", jie="曲", tong="（不列屬字）",
          note="象器曲受物之形：器不直而能受，故曲非「歪」而是「容」——一曲之器，容物更多", concl="曲者，非枉之謂，乃器曲受物"),
461: dict(key="甾", py="zī", xiang="缶，口大颈细", jie="缶", tong="（不列屬字）",
          note="东楚名缶曰甾：一物而方言异名，许慎存之——五百四十部里，有「方言的化石」", concl="甾者，非草之謂，乃東楚之缶"),
462: dict(key="瓦", py="wǎ", xiang="弧瓦", jie="燒", tong="（部屬眾，見後課）",
          note="土器已烧之总名：瓦非一物，是「烧过的土」之总称——一字括一工艺", concl="瓦者，非片之謂，乃土器已燒之總名"),
463: dict(key="弓", py="gōng", xiang="弧弣两弰", jie="窮遠", tong="（部屬眾，見後課）",
          note="以近穷远：弓之德在「及远」——一身之力，假一曲之木而至百步", concl="弓者，非木之謂，乃以近窮遠"),
464: dict(key="弜", py="jiàng", xiang="二弓相重", jie="彊", tong="（不列屬字）",
          note="强也，从二弓：弓重则力倍，故二弓为「强」——叠而不乱，是为重", concl="弜者，非二之謂，乃彊"),
465: dict(key="弦", py="xián", xiang="弓与丝", jie="弦", tong="（不列屬字）",
          note="弓弦也，从弓，象丝轸之形：弓为体，弦为用——一张一弛，其力在弦不在弓", concl="弦者，非絲之謂，乃弓弦"),
466: dict(key="系", py="xì", xiang="束丝而结", jie="繫", tong="（部屬眾，見後課）",
          note="系也，从糸：一丝而结之，是「连」之初形——今语「系统」「关系」，皆自此一结", concl="系者，非屬之謂，乃繫"),
467: dict(key="糸", py="mì", xiang="束丝", jie="細", tong="（部屬最眾）",
          note="细丝也，象束丝之形：一束而两头分披，故糸为「细」——细非小，是「一缕之微而不断」", concl="糸者，非絲之謂，乃細"),
468: dict(key="素", py="sù", xiang="白缯垂", jie="白", tong="（不列屬字）",
          note="白緻缯也，从糸垂：未染之缯曰素——故素为「本」、为「朴」，非仅色白", concl="素者，非白之謂，乃未染之繒"),
469: dict(key="絲", py="sī", xiang="二糸", jie="蠶吐", tong="（不列屬字）",
          note="蚕所吐也，从二糸：一糸为缕，二糸为丝——倍之而后成「丝」，此蚕事之实", concl="絲者，非線之謂，乃蠶所吐"),
470: dict(key="率", py="shuài", xiang="丝网与竿柄", jie="畢", tong="（不列屬字）",
          note="捕鸟毕也，象丝网上下其竿柄：一网一柄，是「率」之初形——今之「率领」，从「持网而驱」来", concl="率者，非循之謂，乃捕鳥畢"),
471: dict(key="虫", py="huǐ", xiang="蝮蛇卧曲", jie="蝮", tong="（部屬最眾）",
          note="一名蝮，博三寸，首大如擘指，象其卧形：虫为蛇之古文，非今之「昆虫」——一字之义，历千年而移", concl="虫者，非蟲之謂，乃蝮"),
})

FIG2.update({
472: dict(key="䖵", py="kūn", xiang="二虫并", jie="蟲", tong="（不列屬字）",
          note="虫之总名也，从二虫：一虫为蝮，二虫为总名——数一加，义一扩，此「叠形为总」之法", concl="䖵者，非二之謂，乃蟲之總名"),
473: dict(key="蟲", py="chóng", xiang="三虫", jie="有足", tong="（部屬眾）",
          note="有足谓之虫，无足谓之豸：许慎以「足」界二部，不以大小、不以飞爬——一界划得极准", concl="蟲者，非小之謂，乃有足之稱"),
474: dict(key="風", py="fēng", xiang="凡中有虫", jie="八風", tong="（部屬數）",
          note="风动虫生，故虫八日而化：以「虫八日化」说风从虫之故——古人以物候解字形，此为最著一例", concl="風者，非氣之謂，乃八風而動蟲"),
475: dict(key="它", py="tā", xiang="蛇曲垂尾", jie="患", tong="（部屬二：龜、黽）",
          note="上古草居患它，故相问「无它乎」：今人问「无恙」，古人问「无蛇」——一句问候，藏着草居之惧", concl="它者，非他之謂，乃虫而垂尾"),
476: dict(key="龜", py="guī", xiang="背甲四足", jie="舊", tong="（不列屬字）",
          note="龟训「旧」：龟寿长久，故为「旧」——一物之寿，成一时之称，又成「龟卜」之信", concl="龜者，非介之謂，乃舊"),
477: dict(key="黽", py="měng", xiang="蛙鼓腹", jie="鼃", tong="（部屬數）",
          note="黾头与它头同：许书屡言「某头与某头同」，是其「取象同源」之记法——首同则族同", concl="黽者，非蛙之謂，乃鼃黽"),
478: dict(key="卵", py="luǎn", xiang="二卵", jie="生", tong="（部屬一）",
          note="凡物无乳者卵生：以「有乳无乳」界生类，比「胎生卵生」之今语更早——许慎的生物学", concl="卵者，非丸之謂，乃無乳者之生"),
479: dict(key="二", py="èr", xiang="二横相偶", jie="地數", tong="（部屬數）",
          note="地之数也，从偶一：一为天，二为地——数字之部，皆以「天地」立义，非以「计数」立义", concl="二者，非數之謂，乃地之數"),
480: dict(key="土", py="tǔ", xiang="地上出物", jie="吐生", tong="（部屬最眾）",
          note="地之吐生万物者也：不说「土能生」而说「吐生」——一「吐」字，把地写成有口的活物", concl="土者，非壤之謂，乃地之吐生萬物"),
481: dict(key="垚", py="yáo", xiang="三土相叠", jie="高", tong="（不列屬字）",
          note="土高也，从三土：三土为垚，与「三木为森、三水为淼」同法——叠而至极，即为新义", concl="垚者，非土之謂，乃土高"),
482: dict(key="堇", py="jǐn", xiang="土上黃省", jie="黏", tong="（部屬數）",
          note="黏土也：堇为黏土，故「堇」有「胶着」之义——今「仅」「谨」从此，皆取「黏而不散」", concl="堇者，非黃之謂，乃黏土"),
483: dict(key="里", py="lǐ", xiang="田上有土", jie="居", tong="（部屬數）",
          note="居也，从田从土：有田有土而后可居——「里」非里程，是先民「可居之地」的最小单位", concl="里者，非路之謂，乃田土可居"),
484: dict(key="田", py="tián", xiang="阡陌四口十", jie="陳", tong="（部屬眾）",
          note="陈也，树谷曰田：田训「陈」，取谷陈于地之象；「阡陌之制」四字，把井田画进一字", concl="田者，非地之謂，乃樹穀而陳"),
485: dict(key="畕", py="jiāng", xiang="二田相比", jie="比", tong="（不列屬字）",
          note="比田也，从二田：二田相邻曰畕——「疆」字从此，故畕为「界」之初形", concl="畕者，非二之謂，乃比田"),
486: dict(key="黃", py="huáng", xiang="田上出光", jie="地色", tong="（部屬數）",
          note="地之色也，从田从炗：黄为土色，故从田；炗为古文光，故从光——色生于土，而明生于光", concl="黃者，非色之謂，乃地之色"),
487: dict(key="男", py="nán", xiang="田与力", jie="用力於田", tong="（部屬數）",
          note="丈夫也，从田从力，言男用力于田也：一「男」字，是「力」与「田」的合约——性别之义，先在劳作", concl="男者，非性之謂，乃用力於田"),
488: dict(key="力", py="lì", xiang="人筋之形", jie="筋", tong="（部屬眾）",
          note="筋也，象人筋之形：力非抽象之「能」，是身上一条可画的筋——治功曰力，能圉大灾", concl="力者，非能之謂，乃筋"),
})

FIG2.update({
489: dict(key="劦", py="xié", xiang="三力相并", jie="同", tong="（部屬一：協）",
          note="同力也，从三力：三力为劦，二力不为劦——「同」之义，须「众」而后成", concl="劦者，非力之謂，乃同力"),
490: dict(key="金", py="jīn", xiang="金在土中", jie="五色金", tong="（部屬眾）",
          note="五色金也，黄为之长；久薶不生衣，百炼不轻，从革不违——二十二言，是一部「金属志」", concl="金者，非屬之謂，乃五色之金"),
491: dict(key="幵", py="jiān", xiang="二干对构上平", jie="平", tong="（部屬數）",
          note="平也，象二干对构，上平也：二干并立而其顶齐，故为「平」——平不是「不斜」，是「相齐」", concl="幵者，非二之謂，乃上平"),
492: dict(key="勺", py="zhuó", xiang="曲柄有实", jie="挹取", tong="（部屬數）",
          note="挹取也，中有实，与包同意：一器中空而所容为实——与「包」同者，在「含」。", concl="勺者，非器之謂，乃挹取"),
493: dict(key="几", py="jǐ", xiang="面与二足", jie="踞", tong="（部屬二：且）",
          note="踞几也：几非卧具，是「踞」时之凭——古人跪坐而凭几，几之形即其「倚」", concl="几者，非案之謂，乃踞而所憑"),
494: dict(key="且", py="jū", xiang="几上二横", jie="薦", tong="（部屬一）",
          note="荐也，从几，足有二横，一其下地也：上二横为荐物之层，下一横为地——「且」之初义是「荐」，不是「并且」", concl="且者，非又之謂，乃薦"),
495: dict(key="斤", py="jīn", xiang="斫木斧", jie="斫", tong="（部屬眾）",
          note="斫木斧也，象形：斤是斧之一种，柄直而刃横——今「斤两」之斤，是借其重量之名", concl="斤者，非斧之謂，乃斫木之斧"),
496: dict(key="斗", py="dǒu", xiang="器有柄", jie="十升", tong="（部屬眾）",
          note="十升也，象形，有柄：斗为量器，十升为一斗——「北斗」之斗，取其形似，非此器", concl="斗者，非器之謂，乃十升之量"),
497: dict(key="矛", py="máo", xiang="刺与柄", jie="酋矛", tong="（部屬數）",
          note="酋矛也，建于兵车，长二丈：酋者长也——「长兵」之名，其字即其制", concl="矛者，非刺之謂，乃酋矛之長"),
498: dict(key="車", py="chē", xiang="轮与舆", jie="奚仲所造", tong="（部屬最眾）",
          note="舆轮之总名，夏后时奚仲所造：许慎于器必记其始造之人——此「不忘所自」之法，全书屡见", concl="車者，非輪之謂，乃輿輪之總名"),
499: dict(key="𠂤", py="duī", xiang="小阜", jie="小", tong="（部屬數）",
          note="小阜也，象形：阜之大者为山，小者为𠂤——大小之别，即部之别", concl="𠂤者，非丘之謂，乃小阜"),
500: dict(key="𨸏", py="fù", xiang="层叠无石", jie="大陸", tong="（部屬九十二）",
          note="大陆也，山无石者：山有石，阜无石——许慎以「石」界山阜，与今天的地貌学竟合", concl="𨸏者，非山之謂，乃無石之陸"),
501: dict(key="𨺅", py="fù", xiang="二阜之间", jie="間", tong="（部屬四）",
          note="两阜之间也，从二阜：二阜相对而中空，故为「间」——「隙」「隘」之义，皆自此空处来", concl="𨺅者，非二之謂，乃兩阜之間"),
502: dict(key="厽", py="lěi", xiang="累土为墙", jie="絫", tong="（部屬三：壘）",
          note="絫坺土为墙壁，象形：三块土坯相叠，是「垒」之初文——段注辨「厽」为未烧之坯，「垒」为已烧之砖", concl="厽者，非土之謂，乃絫坺為牆"),
503: dict(key="四", py="sì", xiang="四分之形", jie="陰數", tong="（部屬一）",
          note="阴数也，象四分之形：四为阴数之极（二二），故其形四分——数字之义，从「阴阳」立，不从「计数」立", concl="四者，非數之謂，乃陰數"),
504: dict(key="宁", py="zhù", xiang="覆下贮物", jie="辨積", tong="（部屬二）",
          note="辨积物也，象形：宁为贮物之所，辨者分也——积而能辨，是「贮藏」之要；今「贮」字从此", concl="宁者，非安之謂，乃辨積物"),
505: dict(key="叕", py="zhuó", xiang="四线连缀", jie="綴聯", tong="（部屬二：綴）",
          note="缀联也，象形：四线相连而不相属，是「缀」之初形——今「缀」「辍」「掇」皆从此", concl="叕者，非又之謂，乃綴聯"),
})

FIG2.update({
506: dict(key="亞", py="yà", xiang="局背之形", jie="醜", tong="（部屬二）",
          note="丑也，象人局背之形；贾侍中以为次弟——一字而二训，许慎并录，不择一以废一", concl="亞者，非醜之謂，乃局背之形"),
507: dict(key="五", py="wǔ", xiang="天地交午", jie="五行", tong="（部屬一）",
          note="五行也，从二，阴阳在天地间交午也：二为天地，交午为「五」——五不是计数之四，而是天地交错之象", concl="五者，非數之謂，乃天地交午"),
508: dict(key="六", py="liù", xiang="从入从八", jie="陰變", tong="（部屬一）",
          note="易之数，阴变于六，正于八：六为阴之变，八为阴之正——数与卦同体，数字之义从「阴阳之变」立", concl="六者，非數之謂，乃陰之變"),
509: dict(key="七", py="qī", xiang="微陰衺出", jie="陽正", tong="（部屬一）",
          note="阳之正也，从一，微阴从中衺出也：一为阳之正，其下垂者微阴之萌——七的形里藏着一个「渐」字", concl="七者，非數之謂，乃陽之正"),
510: dict(key="九", py="jiǔ", xiang="屈曲究盡", jie="陽變", tong="（部屬二）",
          note="阳之变也，象其屈曲究尽之形：曲而至于尽，是「九」——数字之极不以「多」表，以「曲尽」表", concl="九者，非數之謂，乃陽之變"),
511: dict(key="禸", py="róu", xiang="獸足印地", jie="蹂地", tong="（部屬七：禽、萬、禹）",
          note="兽足蹂地也，象形，九声；《尔雅》曰「其足蹯，其迹禸」——此部之设，为「禽」「萬」「禹」「禼」诸虫兽立迹", concl="禸者，非足之謂，乃獸足蹂地"),
512: dict(key="嘼", py="xù", xiang="耳頭足蹂地", jie="㹌", tong="（部屬二：獸）",
          note="㹌也（段注疑当作「嘼牲也」）；象耳、头、足蹂地之形——象形之注写「足蹂地」，把动态也画进去", concl="嘼者，非畜之謂，乃牲"),
513: dict(key="甲", py="jiǎ", xiang="木戴孚甲", jie="萌動", tong="（部屬一）",
          note="东方之孟，阳气萌动，从木戴孚甲之象；又曰「甲象人头」——一字而兼「种子破壳」与「人之首」，是天干象身之始", concl="甲者，非木之謂，乃戴孚甲"),
514: dict(key="乙", py="yǐ", xiang="冤曲而出", jie="乙乙", tong="（部屬一）",
          note="象春草木冤曲而出，阴气尚强，其出乙乙也；又曰「乙承甲，象人颈」——草木屈曲出地之难，正是「乙乙」", concl="乙者，非次之謂，乃艸木冤曲而出"),
515: dict(key="丙", py="bǐng", xiang="从一入冂", jie="炳然", tong="（部屬一）",
          note="位南方，万物成，炳然；从一入冂，一者阳也；又曰「丙承乙，象人肩」——炳然者，火之明", concl="丙者，非位之謂，乃炳然"),
516: dict(key="丁", py="dīng", xiang="丁實之形", jie="丁實", tong="（部屬一）",
          note="夏时万物皆丁实，象形；又曰「丁承丙，象人心」——丁者当也，万物至夏而结实当当然", concl="丁者，非釘之謂，乃萬物丁實"),
517: dict(key="戊", py="wù", xiang="拘絞之紋", jie="中宮", tong="（部屬一）",
          note="中宫也，象六甲五龙相拘绞也；又曰「戊承丁，象人胁」——以「龙相拘绞」写中央之土，汉代术数之影极重", concl="戊者，非干之謂，乃六甲五龍相拘絞"),
518: dict(key="己", py="jǐ", xiang="辟藏詘形", jie="中宮", tong="（部屬一）",
          note="中宫也，象万物辟藏诎形也；又曰「己承戊，象人腹」——诎者屈也，万物至土而藏，故其形屈", concl="己者，非己身之謂，乃萬物辟藏詘形"),
519: dict(key="巴", py="bā", xiang="食象之蛇", jie="蟲", tong="（部屬一）",
          note="虫也，或曰食象蛇，象形——「巴蛇吞象」之说，许慎以「或曰」存之，不以为定", concl="巴者，非地之謂，乃食象之蛇"),
520: dict(key="庚", py="gēng", xiang="穗垂有實", jie="庚庚", tong="（部屬一）",
          note="位西方，象秋时万物庚庚有实也；又曰「庚承己，象人脐」——庚庚者，成实之貌，段注引服虔「横貌」并存二说", concl="庚者，非更之謂，乃庚庚有實"),
521: dict(key="辛", py="xīn", xiang="从一从䇂", jie="辠", tong="（部屬二：辡）",
          note="秋时物成而孰；金刚，味辛；从一从䇂，䇂者罪也；辛承庚，象人股——以「罪」为辛之形", concl="辛者，非味之謂，乃辠"),
522: dict(key="辡", py="biǎn", xiang="二辛并列", jie="訟", tong="（部屬二）",
          note="罪人相与讼也，从二辛：二辛相对，是二人对讼之形——今「辩」「辨」皆从此，讼而后有辩", concl="辡者，非二辛之謂，乃辠人相與訟"),
})

FIG2.update({
523: dict(key="壬", py="rén", xiang="褢任之形", jie="陰極陽生", tong="（部屬一）",
          note="位北方也，阴极阳生；象人褢任之形（褢任即怀妊）；壬承辛，象人胫——胫者任体，负一身之重", concl="壬者，非任之謂，乃褢任之形"),
524: dict(key="癸", py="guǐ", xiang="四方流入地中", jie="揆度", tong="（部屬一）",
          note="冬时水土平，可揆度也；象水从四方流入地中之形；癸承壬，象人足——十干象身至此而足，一具人形完", concl="癸者，非水之謂，乃可揆度"),
525: dict(key="子", py="zǐ", xiang="萬物滋", jie="滋", tong="（部屬二：孨）",
          note="十一月，阳气动，万物滋，人以为偁；象形——子为孳生之象，其形画一婴儿：首大、二臂上举", concl="子者，非兒之謂，乃萬物之滋"),
526: dict(key="了", py="liǎo", xiang="無臂之子", jie="尦", tong="（部屬一）",
          note="尦也；从子无臂，象形——尦者曲胫也：子而无臂，其体一曲，是「了结」之了", concl="了者，非終之謂，乃尦"),
527: dict(key="孨", py="zhuǎn", xiang="三子并列", jie="謹", tong="（部屬一）",
          note="谨也，从三子：三子相并，是「谨」——众子相处，须谨。此部仅一，其设专为「孨」族", concl="孨者，非多之謂，乃謹"),
528: dict(key="𠫓", py="tū", xiang="到子", jie="不順忽出", tong="（部屬一）",
          note="不顺忽出也，从到子（到即倒）；《易》曰「突如其来如」——不孝之子突出，不容于内，故其形倒", concl="𠫓者，非倒之謂，乃不順忽出"),
529: dict(key="丑", py="chǒu", xiang="手之形", jie="紐", tong="（部屬一）",
          note="纽也，十二月，万物动，用事；象手之形；时加丑，亦举手时也——十二月农事将起，举手待作", concl="丑者，非醜之謂，乃紐"),
530: dict(key="寅", py="yín", xiang="宀不達", jie="髕", tong="（部屬一）",
          note="髕也（段注谓「髕」为「濥」之误，当作水行地中濥濥）；正月阳气动，去黄泉欲上出，阴尚强，如宀覆其上而不达", concl="寅者，非敬之謂，乃陽欲上出"),
531: dict(key="卯", py="mǎo", xiang="開門之形", jie="冒", tong="（部屬一）",
          note="冒也，二月，万物冒地而出；象开门之形，故二月为天门——门开而后物出，是「卯」为天之门", concl="卯者，非門之謂，乃冒地而出"),
532: dict(key="辰", py="chén", xiang="从乙匕象芒達", jie="震", tong="（部屬一）",
          note="震也，三月，阳气动，雷电振，民农时也，物皆生；从乙、匕，象芒达——芒者草之尖，达者破土", concl="辰者，非時之謂，乃震"),
533: dict(key="巳", py="sì", xiang="它之形", jie="萬物見", tong="（部屬一）",
          note="巳也，四月，阳气巳出，阴气巳藏，万物见，成文章；故巳为它，象形——「它」即蛇，蛇出而物见", concl="巳者，非止之謂，乃萬物之見"),
534: dict(key="午", py="wǔ", xiang="阴啎逆阳", jie="啎", tong="（部屬一）",
          note="啎也，五月，阴气啎逆阳，冒地而出——啎者相逆：阴不肯退，阳不肯止，二者相抵", concl="午者，非時之謂，乃啎"),
535: dict(key="未", py="wèi", xiang="木重枝葉", jie="味", tong="（部屬一）",
          note="味也，六月，滋味也；五行，木老于未；象木重枝叶也——木至六月而老，枝叶重叠，是「味」之时", concl="未者，非未然之謂，乃味"),
536: dict(key="申", py="shēn", xiang="从臼自持", jie="神", tong="（部屬一）",
          note="神也，七月，阴气成，体自申束；从臼，自持也——申者伸也，阴气成形而自约束，是「神」之训", concl="申者，非伸之謂，乃神"),
537: dict(key="酉", py="yǒu", xiang="酒器之形", jie="就", tong="（部屬二：酋）",
          note="就也，八月，黍成，可为酌酒；象古文酉之形——黍熟则酿，酿成曰就：物之成就，取酒为象", concl="酉者，非酒之謂，乃就"),
538: dict(key="酋", py="qiú", xiang="酉上水半見", jie="繹酒", tong="（部屬一）",
          note="绎酒也，从酉，水半见于上；《礼》有大酋，掌酒官也——绎者陈而抽之，酒之精者上浮", concl="酋者，非長之謂，乃繹酒"),
539: dict(key="戌", py="xū", xiang="从戊含一", jie="滅", tong="（部屬一）",
          note="灭也，九月，阳气微，万物毕成，阳下入地也；五行，土生于戊，盛于戌；从戊含一——一者阳，入于戊中即「灭」", concl="戌者，非時之謂，乃滅"),
540: dict(key="亥", py="hài", xiang="二首六身", jie="荄", tong="（部屬一）",
          note="荄也，十月，微阳起，接盛阴；从二，二为古文上；一人男，一人女，从乙象褢子咳咳之形——《春秋传》曰「亥有二首六身」", concl="亥者，非終之謂，乃荄"),
})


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
    svg = SVG.format(no=cn_no(n), **FIG2[n])
    if FIG2[n]["key"] in GLYPH_IMG:
        import base64
        gp = os.path.join(ROOT, "docs/assets/glyph", GLYPH_IMG[FIG2[n]["key"]])
        gi = Image.open(gp).convert("RGBA")
        bb = gi.getbbox()
        if bb:
            gi = gi.crop(bb)
            pad = int(max(gi.size) * 0.10)
            canvas = Image.new("RGBA", (gi.width + pad * 2, gi.height + pad * 2), (0, 0, 0, 0))
            canvas.paste(gi, (pad, pad), gi)
            gi = canvas
        gi.thumbnail((160, 160), Image.LANCZOS)
        buf = io.BytesIO()
        gi.save(buf, format="PNG", optimize=True)
        b64 = base64.b64encode(buf.getvalue()).decode()
        uri = "data:image/png;base64," + b64
        lines = svg.split("\n")
        py = FIG2[n]["py"]
        for i, ln in enumerate(lines):
            if 'y="66"' in ln:
                tot = 52 + 8 + 20 * len(py)
                left = 380 - tot / 2.0
                lines[i] = ('<image x="%.0f" y="12" width="52" height="52" preserveAspectRatio="xMidYMid meet" xlink:href="%s"/>'
                            '<text x="%.0f" y="52" font-family="Noto Serif SC,serif" '
                            'font-size="20" fill="#25211D" letter-spacing="1">%s</text>'
                            % (left, uri, left + 60, py))
                break
        concl = FIG2[n]["concl"]
        if concl.startswith(FIG2[n]["key"]):
            rest = concl[len(FIG2[n]["key"]):]
            w_t = 17.6 * len(rest)
            tot = 24 + 4 + w_t
            left = 380 - tot / 2.0
            for i, ln in enumerate(lines):
                if 'y="300"' in ln:
                    lines[i] = ('<image x="%.0f" y="282" width="24" height="24" xlink:href="%s"/>'
                                '<text x="%.0f" y="300" font-family="Noto Serif SC,serif" '
                                'font-size="17" fill="#994433" letter-spacing="2">%s</text>'
                                % (left, uri, left + 28, rest))
                    break
        svg = ("\n".join(lines)).replace('<svg xmlns="http://www.w3.org/2000/svg"',
                                        '<svg xmlns="http://www.w3.org/2000/svg" '
                                        'xmlns:xlink="http://www.w3.org/1999/xlink"', 1)
    open(os.path.join(F2, "%03d.svg" % n), "w", encoding="utf-8").write(svg)


if __name__ == "__main__":
    ns = [int(a) for a in sys.argv[1:]] or sorted(SCENES)
    for n in ns:
        build(n); print("built", n)
