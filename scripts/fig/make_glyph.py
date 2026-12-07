# -*- coding: utf-8 -*-
"""为字库无楷形之字造一「定形」字图（篆意，透明底），供格内与正文内嵌。

本课所造：𧮫（口上阿）——上为纹理四道，下为口。
产物：docs/assets/glyph/kuo.png（400×400，透明）
"""
import os
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs/assets/glyph")
S = 400
S4 = S * 4                      # 4 倍超采，再缩回，笔画才圆润
INK = (37, 33, 29, 255)


def curve(d, p0, p1, p2, w, n=40, col=INK):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    for a, b in zip(pts, pts[1:]):
        d.line([a, b], fill=col, width=w)


def build():
    os.makedirs(OUT, exist_ok=True)
    build_kuo()
    build_sa()
    build_qian()


def build_kuo():
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    # 口：方而圆转，占下方三分之二
    L, R, T, B = 54 * k, 346 * k, 92 * k, 348 * k
    w = int(11 * k)
    d.rectangle([L, T, R, B], outline=INK, width=w)
    # 上阿四道纹理：自左下向右上，微弯，渐淡
    for i in range(4):
        y = (128 + i * 52) * k
        alpha = 255 - i * 30
        col = (37, 33, 29, alpha)
        curve(d, (84 * k, y), (200 * k, y + 16 * k), (316 * k, y), int(9 * k), n=60, col=col)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "kuo.png"), optimize=True)
    print("glyph kuo.png saved")


def build_sa():
    """𠦃（三十并也）：一横贯之，三竖下垂，即楷书「卅」之形。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    w = int(11 * k)
    d.line([(58 * k, 172 * k), (342 * k, 172 * k)], fill=INK, width=w)
    for x in (120, 200, 280):
        d.line([(x * k, 92 * k), (x * k, 316 * k)], fill=INK, width=w)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "sa.png"), optimize=True)
    print("glyph sa.png saved")


def build_qian():
    """䇂：上为古文「上」之二横，下为干（一横一竖一横）。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    w = int(11 * k)
    d.line([(128 * k, 76 * k), (272 * k, 76 * k)], fill=INK, width=w)
    d.line([(112 * k, 116 * k), (288 * k, 116 * k)], fill=INK, width=w)
    d.line([(62 * k, 186 * k), (338 * k, 186 * k)], fill=INK, width=int(13 * k))
    d.line([(200 * k, 186 * k), (200 * k, 336 * k)], fill=INK, width=int(13 * k))
    d.line([(96 * k, 254 * k), (304 * k, 254 * k)], fill=INK, width=int(12 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "qian.png"), optimize=True)
    print("glyph qian.png saved")


if __name__ == "__main__":
    build()
