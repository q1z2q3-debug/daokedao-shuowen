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
    build_bo()
    build_gong()
    build_pan()
    build_chen()
    build_li2()
    build_shu2()
    build_xue()
    build_guai()
    build_yi5()
    build_duo2()
    build_chui3()
    build_yi6()
    build_yi7()
    build_kun2()
    build_fu5()
    build_mo()
    build_pan2()
    build_you2()
    build_piao()
    build_can2()
    build_zhuan()
    build_qia()
    build_yan()
    build_han()
    build_han2()
    build_tiao()
    build_ji()
    build_chui()
    build_hua()
    build_xu2()
    build_kua()
    build_hou()
    build_bie()
    build_bo3()
    build_qu3()
    build_xiang()
    build_guo()
    build_pin()
    build_mao2()
    build_gu2()
    build_shou2()
    build_jiao2()
    build_qing()
    build_si2()
    build_yi3()
    build_zhi3()
    build_shui2()
    build_ya4()
    build_yi4()
    build_guai()
    build_yi5()
    build_duo2()
    build_chui3()
    build_yi6()
    build_yi7()
    build_kun2()
    build_fu5()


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



def _leaf(d, x, ybase, h, lean, w):
    pts = []
    for i in range(9):
        t = i / 8.0
        pts.append(((x + lean * (t ** 1.5)) * S4 / 400.0, (ybase - h * t) * S4 / 400.0))
    for a, b in zip(pts, pts[1:]):
        d.line([a, b], fill=INK, width=w)


def bezpts(p0, p1, p2, n=24):
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return pts


def stroke(d, pts, w0, w1, k):
    """一笔带锋：宽度自 w0 递减至 w1，关节补圆，端收。"""
    n = len(pts) - 1
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        ww = (w0 + (w1 - w0) * (i / float(n))) * k
        d.line([(a[0] * k, a[1] * k), (b[0] * k, b[1] * k)], fill=INK, width=max(1, int(ww)))
        r = ww / 2.0
        d.ellipse([a[0] * k - r, a[1] * k - r, a[0] * k + r, a[1] * k + r], fill=INK)
    b = pts[-1]
    r = w1 * k / 2.0
    d.ellipse([b[0] * k - r, b[1] * k - r, b[0] * k + r, b[1] * k + r], fill=INK)


def hand(d, x, y, s=1.0, flip=1, k=1.0):
    """一手：腕在上，掌弧向下向外，三指自掌端张开上伸。x,y 为腕点。"""
    P = (x + flip * 8 * s, y - 54 * s)
    stroke(d, bezpts((x, y), (x + flip * 14 * s, y - 30 * s), P), 9 * s, 7 * s, k)
    for i in range(3):
        bx = P[0] + flip * (i - 1) * 7 * s
        tip = (P[0] + flip * (i - 1) * 9 * s + flip * 4 * s, y - 96 * s)
        stroke(d, bezpts((bx, P[1] + 2 * s), ((bx + tip[0]) / 2 + flip * 2 * s, (P[1] + tip[1]) / 2), tip),
               7 * s, 2.6 * s, k)


def build_bo():
    """菐：上为丵（众草并出），下为廾（两手承之）。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    for i, x in enumerate((152, 176, 200, 224, 248)):
        h = 92 + (i % 3) * 12
        stroke(d, bezpts((x, 252), (x + (i - 2) * 4, 200), (x + (i - 2) * 13, 252 - h)), 7.6, 2.2, k)
    hand(d, 136, 372, 1.22, 1, k)
    hand(d, 264, 372, 1.22, -1, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "bo.png"), optimize=True)
    print("glyph bo.png saved")


def build_gong():
    """𠬞（廾）：竦手——两手相拱，掌向内，指端相向而上。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    hand(d, 116, 348, 1.62, 1, k)
    hand(d, 284, 348, 1.62, -1, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "gong.png"), optimize=True)
    print("glyph gong.png saved")


def build_pan():
    """𠬜（攀）：从反廾——两掌反张向外，作引而上之势。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    hand(d, 172, 348, 1.62, -1, k)
    hand(d, 228, 348, 1.62, 1, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "pan.png"), optimize=True)
    print("glyph pan.png saved")



def build_chen():
    """䢅（晨）：上为叉手（𦥑），下为辰。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    hand(d, 156, 214, 1.15, 1, k)
    hand(d, 244, 214, 1.15, -1, k)
    d.line([(44 * k, 252 * k), (356 * k, 252 * k)], fill=INK, width=int(13 * k))
    d.line([(58 * k, 252 * k), (22 * k, 348 * k)], fill=INK, width=int(11 * k))
    d.line([(200 * k, 260 * k), (200 * k, 360 * k)], fill=INK, width=int(12 * k))
    d.line([(112 * k, 318 * k), (288 * k, 318 * k)], fill=INK, width=int(10 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "chen.png"), optimize=True)
    print("glyph chen.png saved")


def build_li2():
    """䰜：上叉手，下鬲（三足器）。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    hand(d, 158, 160, 0.78, 1, k)
    hand(d, 242, 160, 0.78, -1, k)
    d.line([(64 * k, 196 * k), (336 * k, 196 * k)], fill=INK, width=int(12 * k))
    stroke(d, bezpts((66, 196), (40, 256), (104, 296), n=40), 11, 11, k)
    stroke(d, bezpts((334, 196), (360, 256), (296, 296), n=40), 11, 11, k)
    d.line([(104 * k, 296 * k), (296 * k, 296 * k)], fill=INK, width=int(9 * k))
    d.line([(112 * k, 298 * k), (96 * k, 352 * k)], fill=INK, width=int(9 * k))
    d.line([(200 * k, 298 * k), (200 * k, 356 * k)], fill=INK, width=int(9 * k))
    d.line([(288 * k, 298 * k), (304 * k, 352 * k)], fill=INK, width=int(9 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "li2.png"), optimize=True)
    print("glyph li2.png saved")

def build_shu2():
    """𠘧：鸟之短羽——两笔短撇相背而下，端收锋，如未举之翼。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    stroke(d, bezpts((196, 128), (164, 168), (104, 244)), 12, 3, k)
    stroke(d, bezpts((204, 128), (236, 168), (296, 244)), 12, 3, k)
    stroke(d, bezpts((150, 262), (200, 276), (250, 262)), 6, 2, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "shu2.png"), optimize=True)
    print("glyph shu2.png saved")


def build_xue():
    """𥄎：从攴从目——目在下，短杖斜举其上。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.rectangle([76 * k, 196 * k, 324 * k, 300 * k], outline=INK, width=int(11 * k))
    for px in (160, 240):
        d.ellipse([(px - 26) * k, 222 * k, (px + 26) * k, 274 * k], outline=INK, width=int(9 * k))
    stroke(d, bezpts((342, 92), (240, 108), (110, 138)), 13, 8, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "xue.png"), optimize=True)
    print("glyph xue.png saved")


def build_guai():
    """𦫳：羊角——两笔自下分张，向外上弯，端收锋。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    stroke(d, bezpts((196, 330), (150, 240), (86, 128)), 13, 4, k)
    stroke(d, bezpts((204, 330), (250, 240), (314, 128)), 13, 4, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "guai.png"), optimize=True)
    print("glyph guai.png saved")


def build_mo():
    """𥄕：目少精——横目雙瞳，目上覆一短畫。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.rectangle([64 * k, 168 * k, 336 * k, 292 * k], outline=INK, width=int(11 * k))
    for px in (150, 250):
        d.ellipse([(px - 26) * k, 204 * k, (px + 26) * k, 256 * k], outline=INK, width=int(9 * k))
    stroke(d, bezpts((104, 132), (200, 112), (300, 128)), 12, 6, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "mo.png"), optimize=True)
    print("glyph mo.png saved")


def build_pan2():
    """𠦒：箕属——上口开，腹浅，下二足，前出舌。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(52 * k, 156 * k), (300 * k, 156 * k)], fill=INK, width=int(12 * k))
    stroke(d, bezpts((52, 156), (60, 236), (110, 288)), 11, 9, k)
    stroke(d, bezpts((300, 156), (296, 236), (250, 288)), 11, 9, k)
    d.line([(110 * k, 288 * k), (250 * k, 288 * k)], fill=INK, width=int(10 * k))
    d.line([(300 * k, 156 * k), (356 * k, 178 * k)], fill=INK, width=int(9 * k))
    d.line([(128 * k, 288 * k), (122 * k, 350 * k)], fill=INK, width=int(9 * k))
    d.line([(232 * k, 288 * k), (238 * k, 350 * k)], fill=INK, width=int(9 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "pan2.png"), optimize=True)
    print("glyph pan2.png saved")


def build_you2():
    """𢆶：微也——两笔回曲相并。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    stroke(d, bezpts((150, 74), (74, 170), (150, 250)) + bezpts((150, 250), (226, 320), (150, 386)),
           12, 6, k)
    stroke(d, bezpts((252, 74), (176, 170), (252, 250)) + bezpts((252, 250), (328, 320), (252, 386)),
           12, 6, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "you2.png"), optimize=True)
    print("glyph you2.png saved")


def build_piao():
    """𠬪：上下相付——上手张而下垂，下手承而上接。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    hand(d, 200, 96, 1.0, 1, k)          # 上手（腕在下，指上出）→ 旋作下垂之感，取张势
    d.line([(200 * k, 128 * k), (200 * k, 236 * k)], fill=INK, width=int(8 * k))
    hand(d, 200, 386, 1.05, 1, k)        # 下手承之
    d.line([(130 * k, 250 * k), (270 * k, 250 * k)], fill=INK, width=int(11 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "piao.png"), optimize=True)
    print("glyph piao.png saved")


def build_can2():
    """𣦼：残穿——残骨有缺，手自缺处穿出。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(70 * k, 120 * k), (250 * k, 120 * k)], fill=INK, width=int(11 * k))
    d.line([(70 * k, 120 * k), (70 * k, 290 * k)], fill=INK, width=int(11 * k))
    d.line([(70 * k, 290 * k), (250 * k, 290 * k)], fill=INK, width=int(11 * k))
    d.line([(250 * k, 120 * k), (250 * k, 180 * k)], fill=INK, width=int(11 * k))
    d.line([(250 * k, 240 * k), (250 * k, 290 * k)], fill=INK, width=int(11 * k))
    hand(d, 300, 240, 0.9, -1, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "can2.png"), optimize=True)
    print("glyph can2.png saved")


def build_zhuan():
    """叀：小谨——草叶二三道，细丝自草根出而只露其端。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    stroke(d, bezpts((196, 380), (150, 300), (110, 210)), 12, 5, k)
    stroke(d, bezpts((204, 380), (250, 300), (292, 210)), 12, 5, k)
    stroke(d, bezpts((200, 380), (200, 300), (200, 236)), 10, 5, k)
    d.line([(96 * k, 140 * k), (168 * k, 140 * k)], fill=INK, width=int(10 * k))
    stroke(d, bezpts((168, 140), (200, 168), (232, 140)), 9, 7, k)
    d.line([(232 * k, 140 * k), (304 * k, 140 * k)], fill=INK, width=int(10 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "zhuan.png"), optimize=True)
    print("glyph zhuan.png saved")


def build_qia():
    """㓞：刻也——左为散草（丯），右为刀直入其間。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    for i in range(4):
        x = 48 + i * 34
        stroke(d, bezpts((x, 344), (x + 16, 240), (x + 30 + i * 4, 126 + i * 12)), 10, 3, k)
    stroke(d, bezpts((300, 92), (292, 200), (268, 300)), 13, 8, k)
    d.line([(268 * k, 300 * k), (330 * k, 318 * k)], fill=INK, width=int(12 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "qia.png"), optimize=True)
    print("glyph qia.png saved")


def build_yan():
    """㫃：旌旗之游——一杆直立，上端曲垂二游，端略外摆。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(150 * k, 66 * k), (150 * k, 350 * k)], fill=INK, width=int(12 * k))
    d.line([(150 * k, 72 * k), (300 * k, 72 * k)], fill=INK, width=int(10 * k))
    stroke(d, bezpts((286, 78), (306, 170), (286, 268)), 12, 5, k)
    stroke(d, bezpts((256, 78), (272, 160), (252, 232)), 10, 4, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "yan.png"), optimize=True)
    print("glyph yan.png saved")


def build_han():
    """𢎘：華未發——囊形含苞，中一笔直立未出。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    stroke(d, bezpts((150, 106), (86, 200), (150, 300)), 12, 7, k)
    stroke(d, bezpts((250, 106), (314, 200), (250, 300)), 12, 7, k)
    stroke(d, bezpts((150, 106), (200, 88), (250, 106)), 11, 4, k)
    d.line([(200 * k, 130 * k), (200 * k, 286 * k)], fill=INK, width=int(9 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "han.png"), optimize=True)
    print("glyph han.png saved")


def build_han2():
    """𣐺：草木𣐺盛——苞腹外鼓而口未启，中一短笔。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    stroke(d, bezpts((150, 96), (72, 200), (150, 314)), 12, 7, k)
    stroke(d, bezpts((250, 96), (328, 200), (250, 314)), 12, 7, k)
    stroke(d, bezpts((150, 96), (200, 76), (250, 96)), 11, 4, k)
    d.ellipse([(178 * k), 176 * k, (222 * k), 262 * k], outline=INK, width=int(10 * k))
    d.line([(200 * k, 118 * k), (200 * k, 168 * k)], fill=INK, width=int(7 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "han2.png"), optimize=True)
    print("glyph han2.png saved")


def build_tiao():
    """𠧪：艸木實下垂——一横为莖，下悬三實。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(70 * k, 110 * k), (330 * k, 100 * k)], fill=INK, width=int(12 * k))
    for x, dx in ((116, -10), (200, 0), (284, 10)):
        d.line([(x * k, 108 * k), ((x + dx) * k, 178 * k)], fill=INK, width=int(7 * k))
        d.ellipse([((x + dx - 30)) * k, 176 * k, ((x + dx + 30)) * k, 268 * k], outline=INK, width=int(11 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "tiao.png"), optimize=True)
    print("glyph tiao.png saved")


def build_ji():
    """𠀠：箕之器身——口开于前，壁斜而腹浅，前出舌。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(104 * k, 116 * k), (300 * k, 116 * k)], fill=INK, width=int(12 * k))
    stroke(d, bezpts((104, 116), (96, 220), (150, 300)), 11, 8, k)
    stroke(d, bezpts((300, 116), (300, 220), (250, 300)), 11, 8, k)
    stroke(d, bezpts((150, 300), (200, 312), (250, 300)), 10, 6, k)
    d.line([(300 * k, 116 * k), (346 * k, 92 * k)], fill=INK, width=int(10 * k))
    for x in (172, 200, 228):
        d.line([(x * k, 150 * k), (x * k, 262 * k)], fill=INK, width=int(5 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "ji.png"), optimize=True)
    print("glyph ji.png saved")


def build_chui():
    """𠂹：華葉下垂——横枝一，枝端三五葉向下。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(86 * k, 120 * k), (300 * k, 112 * k)], fill=INK, width=int(11 * k))
    for x, dx in ((176, -10), (216, 0), (256, 8), (292, 14)):
        stroke(d, bezpts((x, 118), (x + dx, 200), (x + dx * 1.6, 296)), 9, 3, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "chui.png"), optimize=True)
    print("glyph chui.png saved")


def build_hua():
    """𠌶：華葉上出——与𠂹同形而反向，葉末上挑。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(86 * k, 288 * k), (300 * k, 296 * k)], fill=INK, width=int(11 * k))
    for x, dx in ((176, -10), (216, 0), (256, 8), (292, 14)):
        stroke(d, bezpts((x, 290), (x + dx, 208), (x + dx * 1.6, 112)), 9, 3, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "hua.png"), optimize=True)
    print("glyph hua.png saved")


def build_xu2():
    """𠙴：器之虛——口開而腹圓，下無所承。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(122 * k, 96 * k), (122 * k, 150 * k)], fill=INK, width=int(10 * k))
    d.line([(278 * k, 96 * k), (278 * k, 150 * k)], fill=INK, width=int(10 * k))
    stroke(d, bezpts((122, 150), (100, 240), (170, 300)), 11, 8, k)
    stroke(d, bezpts((278, 150), (300, 240), (230, 300)), 11, 8, k)
    stroke(d, bezpts((170, 300), (200, 314), (230, 300)), 10, 7, k)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "xu2.png"), optimize=True)
    print("glyph xu2.png saved")


def build_kua():
    """𡕒：跨步之反——一足外張而向左，與夊相背。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(302 * k, 88 * k), (288 * k, 158 * k)], fill=INK, width=int(12 * k))
    stroke(d, bezpts((288, 158), (250, 210), (208, 252)), 11, 7, k)
    stroke(d, bezpts((208, 252), (150, 280), (84, 300)), 9, 6, k)
    d.line([(84 * k, 300 * k), (52 * k, 306 * k)], fill=INK, width=int(9 * k))
    d.line([(56 * k, 304 * k), (40 * k, 336 * k)], fill=INK, width=int(7 * k))
    d.line([(72 * k, 302 * k), (66 * k, 332 * k)], fill=INK, width=int(7 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "kua.png"), optimize=True)
    print("glyph kua.png saved")


def build_hou():
    """𣆪：反亯——亯倒置，腹在上，口在下。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(150 * k, 84 * k), (250 * k, 84 * k)], fill=INK, width=int(10 * k))
    stroke(d, bezpts((150, 84), (140, 150), (176, 196)), 10, 7, k)
    stroke(d, bezpts((250, 84), (260, 150), (224, 196)), 10, 7, k)
    stroke(d, bezpts((176, 196), (200, 206), (224, 196)), 9, 6, k)
    d.line([(140 * k, 246 * k), (260 * k, 246 * k)], fill=INK, width=int(11 * k))
    d.line([(140 * k, 246 * k), (152 * k, 300 * k)], fill=INK, width=int(9 * k))
    d.line([(260 * k, 246 * k), (248 * k, 300 * k)], fill=INK, width=int(9 * k))
    d.line([(152 * k, 300 * k), (248 * k, 300 * k)], fill=INK, width=int(9 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "hou.png"), optimize=True)
    print("glyph hou.png saved")


def build_bie():
    """𣎵：木之别生——一干直立，其旁另出一枝。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(170 * k, 76 * k), (170 * k, 340 * k)], fill=INK, width=int(12 * k))
    stroke(d, bezpts((206, 232), (266, 196), (326, 230)), 11, 4, k)
    stroke(d, bezpts((206, 300), (256, 282), (300, 300)), 9, 3, k)
    d.line([(170 * k, 340 * k), (150 * k, 366 * k)], fill=INK, width=int(8 * k))
    d.line([(170 * k, 340 * k), (190 * k, 366 * k)], fill=INK, width=int(8 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "bie.png"), optimize=True)
    print("glyph bie.png saved")


def build_bo3():
    """𣥂：止之反——一足趾向左，与止相背。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(272 * k, 84 * k), (272 * k, 272 * k)], fill=INK, width=int(12 * k))
    d.line([(196 * k, 272 * k), (334 * k, 272 * k)], fill=INK, width=int(10 * k))
    d.line([(196 * k, 272 * k), (178 * k, 232 * k)], fill=INK, width=int(8 * k))
    d.line([(216 * k, 272 * k), (204 * k, 234 * k)], fill=INK, width=int(7 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "bo3.png"), optimize=True)
    print("glyph bo3.png saved")


def build_qu3():
    """𥝌：木之曲頭——干長至頂，其頭曲而下垂。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(170 * k, 344 * k), (170 * k, 130 * k)], fill=INK, width=int(12 * k))
    stroke(d, bezpts((170, 130), (196, 84), (270, 104)), 11, 5, k)
    stroke(d, bezpts((270, 104), (296, 152), (274, 208)), 9, 3, k)
    d.line([(170 * k, 344 * k), (150 * k, 368 * k)], fill=INK, width=int(8 * k))
    d.line([(170 * k, 344 * k), (190 * k, 368 * k)], fill=INK, width=int(8 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "qu3.png"), optimize=True)
    print("glyph qu3.png saved")


def build_xiang():
    """𨛜：鄰道——二邑相并，中一道為路。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    for x0 in (70, 232):
        d.rectangle([(x0) * k, 186 * k, (x0 + 76) * k, 300 * k], outline=INK, width=int(9 * k))
        d.line([((x0 + 76) * k, 96 * k), ((x0 + 60) * k, 120 * k)], fill=INK, width=int(8 * k))
        stroke(d, bezpts((x0 + 76, 96), (x0 + 66, 140), (x0 + 72, 186)), 8, 6, k)
    d.line([(196 * k, 120 * k), (196 * k, 340 * k)], fill=INK, width=int(6 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "xiang.png"), optimize=True)
    print("glyph xiang.png saved")


def build_guo():
    """𩫏：城郭之重——外回內回，上兩亭相對。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.rectangle([68 * k, 160 * k, 332 * k, 340 * k], outline=INK, width=int(11 * k))
    d.rectangle([136 * k, 218 * k, 264 * k, 340 * k], outline=INK, width=int(9 * k))
    for x in (72, 264):
        d.rectangle([x * k, 108 * k, (x + 56) * k, 160 * k], outline=INK, width=int(8 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "guo.png"), optimize=True)
    print("glyph guo.png saved")


def build_pin():
    """𣎳：分枲莖皮——一莖在上，其下二分，皮自莖剝開。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(200 * k, 84 * k), (200 * k, 210 * k)], fill=INK, width=int(12 * k))
    stroke(d, bezpts((200, 210), (150, 286), (108, 344)), 12, 6, k)
    stroke(d, bezpts((200, 210), (250, 286), (292, 344)), 12, 6, k)
    d.line([(108 * k, 344 * k), (94 * k, 312 * k)], fill=INK, width=int(8 * k))
    d.line([(292 * k, 344 * k), (306 * k, 312 * k)], fill=INK, width=int(8 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "pin.png"), optimize=True)
    print("glyph pin.png saved")


def build_mao2():
    """𠔼：重覆——外冂在上，内一横，覆而又覆。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(76 * k, 116 * k), (324 * k, 116 * k)], fill=INK, width=int(13 * k))
    d.line([(76 * k, 116 * k), (76 * k, 306 * k)], fill=INK, width=int(11 * k))
    d.line([(324 * k, 116 * k), (324 * k, 306 * k)], fill=INK, width=int(11 * k))
    d.line([(120 * k, 212 * k), (280 * k, 212 * k)], fill=INK, width=int(11 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "mao2.png"), optimize=True)
    print("glyph mao2.png saved")


def build_gu2():
    """𠑹：廱蔽——中一儿形，左右各一蔽，目在而光不入。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    # 左蔽（匚，开口向右）
    d.line([(86 * k, 140 * k), (150 * k, 140 * k)], fill=INK, width=int(10 * k))
    d.line([(86 * k, 140 * k), (86 * k, 312 * k)], fill=INK, width=int(11 * k))
    d.line([(86 * k, 312 * k), (150 * k, 312 * k)], fill=INK, width=int(10 * k))
    # 右蔽（匚，开口向左）
    d.line([(314 * k, 140 * k), (250 * k, 140 * k)], fill=INK, width=int(10 * k))
    d.line([(314 * k, 140 * k), (314 * k, 312 * k)], fill=INK, width=int(11 * k))
    d.line([(314 * k, 312 * k), (250 * k, 312 * k)], fill=INK, width=int(10 * k))
    # 中儿
    stroke(d, bezpts((216, 190), (200, 250), (186, 306)), 11, 6, k)
    d.line([(216 * k, 306 * k), (216 * k, 190 * k)], fill=INK, width=int(11 * k))
    d.line([(216 * k, 190 * k), (240 * k, 178 * k)], fill=INK, width=int(9 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "gu2.png"), optimize=True)
    print("glyph gu2.png saved")


def build_shou2():
    """𦣻：頭也——上横为顶，其下为面之框。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(66 * k, 96 * k), (340 * k, 96 * k)], fill=INK, width=int(15 * k))
    d.line([(80 * k, 96 * k), (80 * k, 316 * k)], fill=INK, width=int(13 * k))
    d.line([(326 * k, 96 * k), (326 * k, 316 * k)], fill=INK, width=int(13 * k))
    d.line([(80 * k, 316 * k), (326 * k, 316 * k)], fill=INK, width=int(14 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "shou2.png"), optimize=True)
    print("glyph shou2.png saved")


def build_jiao2():
    """𥄉：到首——首倒悬，发向下垂。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    # 倒首之框（下为面，上为顶）
    d.line([(72 * k, 100 * k), (330 * k, 100 * k)], fill=INK, width=int(13 * k))
    d.line([(72 * k, 100 * k), (72 * k, 288 * k)], fill=INK, width=int(12 * k))
    d.line([(330 * k, 100 * k), (330 * k, 288 * k)], fill=INK, width=int(12 * k))
    d.line([(72 * k, 288 * k), (330 * k, 288 * k)], fill=INK, width=int(16 * k))
    # 倒首之顶在下方，发自顶下垂
    for x0 in (122, 201, 280):
        d.line([(x0 * k, 288 * k), (x0 * k, 366 * k)], fill=INK, width=int(11 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "jiao2.png"), optimize=True)
    print("glyph jiao2.png saved")


def build_qing():
    """𠨍：事之制也——二卩相向，各屈其一膝。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    # 左卩：竖下折向右
    d.line([(120 * k, 70 * k), (120 * k, 200 * k)], fill=INK, width=int(13 * k))
    d.line([(120 * k, 200 * k), (196 * k, 218 * k)], fill=INK, width=int(13 * k))
    # 右卩：竖下折向左
    d.line([(280 * k, 70 * k), (280 * k, 200 * k)], fill=INK, width=int(13 * k))
    d.line([(280 * k, 200 * k), (204 * k, 218 * k)], fill=INK, width=int(13 * k))
    # 下承一横
    d.line([(96 * k, 300 * k), (304 * k, 300 * k)], fill=INK, width=int(15 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "qing.png"), optimize=True)
    print("glyph qing.png saved")


def build_si2():
    """𤉡：如野牛而青——牛之侧形：脊、角、四足。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    # 脊一横
    # 脊
    d.line([(104 * k, 150 * k), (330 * k, 140 * k)], fill=INK, width=int(16 * k))
    # 头
    d.line([(104 * k, 150 * k), (72 * k, 196 * k)], fill=INK, width=int(14 * k))
    d.line([(72 * k, 196 * k), (78 * k, 232 * k)], fill=INK, width=int(12 * k))
    # 一角
    d.line([(84 * k, 166 * k), (46 * k, 96 * k)], fill=INK, width=int(11 * k))
    d.line([(46 * k, 96 * k), (76 * k, 112 * k)], fill=INK, width=int(9 * k))
    # 四足
    for x0 in (124, 190, 256, 322):
        d.line([(x0 * k, 156 * k), (x0 * k, 322 * k)], fill=INK, width=int(12 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "si2.png"), optimize=True)
    print("glyph si2.png saved")


def build_yi3():
    """㣇：脩豪獸——彑头在上，下为毛与足。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    # 彑头：尖顶
    d.line([(200 * k, 62 * k), (128 * k, 132 * k)], fill=INK, width=int(13 * k))
    d.line([(200 * k, 62 * k), (272 * k, 132 * k)], fill=INK, width=int(13 * k))
    d.line([(128 * k, 132 * k), (272 * k, 132 * k)], fill=INK, width=int(13 * k))
    # 身
    d.line([(176 * k, 132 * k), (176 * k, 250 * k)], fill=INK, width=int(12 * k))
    # 毛：三笔斜垂
    for i in range(3):
        y = 170 + i * 24
        d.line([(200 * k, y * k), (268 * k, (y + 26) * k)], fill=INK, width=int(9 * k))
    # 足
    d.line([(150 * k, 322 * k), (150 * k, 262 * k)], fill=INK, width=int(10 * k))
    d.line([(214 * k, 322 * k), (214 * k, 262 * k)], fill=INK, width=int(10 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "yi3.png"), optimize=True)
    print("glyph yi3.png saved")


def build_zhi3():
    """𢊁：解廌——牛形而一角，角出于顶。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    # 脊背
    d.line([(110 * k, 180 * k), (330 * k, 168 * k)], fill=INK, width=int(16 * k))
    # 头
    d.line([(110 * k, 180 * k), (78 * k, 226 * k)], fill=INK, width=int(13 * k))
    d.line([(78 * k, 226 * k), (86 * k, 262 * k)], fill=INK, width=int(12 * k))
    # 一角：直出于顶
    d.line([(96 * k, 172 * k), (84 * k, 92 * k)], fill=INK, width=int(12 * k))
    # 四足
    for x0 in (128, 194, 258, 322):
        d.line([(x0 * k, 190 * k), (x0 * k, 336 * k)], fill=INK, width=int(12 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "zhi3.png"), optimize=True)
    print("glyph zhi3.png saved")



def build_shui2():
    """沝：二水并流——篆意二水相并，宋体误作「林」故造。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    for cx in (120, 280):
        pts = [(cx * k, 82 * k), ((cx + 20) * k, 152 * k),
               ((cx - 6) * k, 226 * k), ((cx + 12) * k, 322 * k)]
        d.line(pts, fill=INK, width=int(13 * k), joint="curve")
        # 傍出之二点
        d.line([((cx + 40) * k, 116 * k), ((cx + 30) * k, 168 * k)], fill=INK, width=int(10 * k))
        d.line([((cx - 36) * k, 214 * k), ((cx - 26) * k, 264 * k)], fill=INK, width=int(10 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "shui2.png"), optimize=True)
    print("glyph shui2.png saved")


def build_ya4():
    """𠃉：玄鸟（乙）——象形，形如一乙之屈，楷宋俱缺故造。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(112 * k, 96 * k), (268 * k, 128 * k)], fill=INK, width=int(15 * k))
    d.line([(268 * k, 128 * k), (196 * k, 246 * k)], fill=INK, width=int(15 * k))
    d.line([(196 * k, 246 * k), (150 * k, 314 * k)], fill=INK, width=int(15 * k))
    d.line([(150 * k, 314 * k), (292 * k, 292 * k)], fill=INK, width=int(15 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "ya4.png"), optimize=True)
    print("glyph ya4.png saved")




def build_yi4():
    """𦣞：颐之古文——上唇一横，下为颊弧，楷宋俱缺故造。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(96 * k, 120 * k), (304 * k, 120 * k)], fill=INK, width=int(14 * k))
    d.line([(96 * k, 120 * k), (104 * k, 268 * k)], fill=INK, width=int(13 * k))
    d.line([(304 * k, 120 * k), (296 * k, 268 * k)], fill=INK, width=int(13 * k))
    d.line([(104 * k, 268 * k), (200 * k, 316 * k)], fill=INK, width=int(13 * k))
    d.line([(296 * k, 268 * k), (200 * k, 316 * k)], fill=INK, width=int(13 * k))
    d.line([(140 * k, 186 * k), (260 * k, 186 * k)], fill=INK, width=int(11 * k))
    d.line([(140 * k, 238 * k), (260 * k, 238 * k)], fill=INK, width=int(11 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "yi4.png"), optimize=True)
    print("glyph yi4.png saved")


def build_guai():
    """𠦬：背吕——中一直为脊，旁出者为胁肋，楷宋俱缺故造。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(200 * k, 60 * k), (200 * k, 348 * k)], fill=INK, width=int(15 * k))
    for y in (150, 210):
        d.line([(120 * k, y * k), (280 * k, y * k)], fill=INK, width=int(11 * k))
    for y in (150, 210):
        d.line([(120 * k, (y + 40) * k), (182 * k, (y + 52) * k)], fill=INK, width=int(10 * k))
        d.line([(280 * k, (y + 40) * k), (218 * k, (y + 52) * k)], fill=INK, width=int(10 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "guai.png"), optimize=True)
    print("glyph guai.png saved")




def build_yi5():
    """𩔞：頤之或体——頁旁加頤形，篆意定形。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(84 * k, 118 * k), (236 * k, 118 * k)], fill=INK, width=int(12 * k))
    d.line([(84 * k, 118 * k), (90 * k, 240 * k)], fill=INK, width=int(12 * k))
    d.line([(236 * k, 118 * k), (230 * k, 240 * k)], fill=INK, width=int(12 * k))
    d.line([(90 * k, 240 * k), (162 * k, 282 * k)], fill=INK, width=int(12 * k))
    d.line([(230 * k, 240 * k), (162 * k, 282 * k)], fill=INK, width=int(12 * k))
    d.line([(118 * k, 170 * k), (206 * k, 170 * k)], fill=INK, width=int(10 * k))
    d.line([(250 * k, 96 * k), (318 * k, 96 * k)], fill=INK, width=int(12 * k))
    d.line([(284 * k, 96 * k), (284 * k, 180 * k)], fill=INK, width=int(12 * k))
    d.line([(250 * k, 214 * k), (318 * k, 214 * k)], fill=INK, width=int(12 * k))
    d.line([(284 * k, 180 * k), (284 * k, 300 * k)], fill=INK, width=int(12 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "yi5.png"), optimize=True)
    print("glyph yi5.png saved")


def build_duo2():
    """𡐦：阜旁从墮——土石下坠之形，篆意定形。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    for i in range(3):
        y = (110 + i * 52) * k
        d.line([(92 * k, y), (92 * k, y + 40 * k)], fill=INK, width=int(12 * k))
        d.line([(92 * k, y), (120 * k, y)], fill=INK, width=int(11 * k))
    d.line([(160 * k, 96 * k), (300 * k, 96 * k)], fill=INK, width=int(11 * k))
    d.line([(196 * k, 132 * k), (282 * k, 132 * k)], fill=INK, width=int(11 * k))
    d.line([(272 * k, 132 * k), (272 * k, 300 * k)], fill=INK, width=int(12 * k))
    d.line([(272 * k, 300 * k), (206 * k, 300 * k)], fill=INK, width=int(12 * k))
    d.line([(206 * k, 300 * k), (206 * k, 210 * k)], fill=INK, width=int(11 * k))
    d.line([(206 * k, 210 * k), (240 * k, 210 * k)], fill=INK, width=int(10 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "duo2.png"), optimize=True)
    print("glyph duo2.png saved")


def build_chui3():
    """𠄒：垂之古文——中竖贯二横，末垂三歧，篆意定形。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(200 * k, 80 * k), (200 * k, 240 * k)], fill=INK, width=int(14 * k))
    d.line([(120 * k, 140 * k), (280 * k, 140 * k)], fill=INK, width=int(11 * k))
    d.line([(140 * k, 210 * k), (260 * k, 210 * k)], fill=INK, width=int(11 * k))
    d.line([(200 * k, 240 * k), (150 * k, 320 * k)], fill=INK, width=int(11 * k))
    d.line([(200 * k, 240 * k), (200 * k, 328 * k)], fill=INK, width=int(11 * k))
    d.line([(200 * k, 240 * k), (250 * k, 320 * k)], fill=INK, width=int(11 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "chui3.png"), optimize=True)
    print("glyph chui3.png saved")




def build_yi6():
    """𠂆：折木衺銳而挂物——字体误作「厂」，故造定形。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(150 * k, 70 * k), (258 * k, 300 * k)], fill=INK, width=int(16 * k))
    d.line([(258 * k, 300 * k), (150 * k, 336 * k)], fill=INK, width=int(14 * k))
    d.line([(150 * k, 336 * k), (132 * k, 292 * k)], fill=INK, width=int(12 * k))
    d.line([(258 * k, 300 * k), (300 * k, 246 * k)], fill=INK, width=int(11 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "yi6.png"), optimize=True)
    print("glyph yi6.png saved")


def build_yi7():
    """乁：反𠂆为流——一笔顺下，篆意定形。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    d.line([(286 * k, 72 * k), (206 * k, 198 * k)], fill=INK, width=int(16 * k))
    d.line([(206 * k, 198 * k), (128 * k, 322 * k)], fill=INK, width=int(15 * k))
    d.line([(128 * k, 322 * k), (172 * k, 336 * k)], fill=INK, width=int(13 * k))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "yi7.png"), optimize=True)
    print("glyph yi7.png saved")




def build_kun2():
    """䖵：二虫并——宋体误作「蚳」形，属「不能显示得对」，故造定形。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    def bw(v):
        return int(v * k)
    for cx in (130, 270):
        box = [bw(cx - 30), bw(104), bw(cx + 30), bw(168)]
        d.rectangle(box, outline=INK, width=bw(10))
        d.line([bw(cx), bw(168), bw(cx), bw(292)], fill=INK, width=bw(11))
        d.line([bw(cx), bw(292), bw(cx - 34), bw(322)], fill=INK, width=bw(11))
        d.line([bw(cx), bw(292), bw(cx + 34), bw(322)], fill=INK, width=bw(11))
        d.ellipse([bw(cx - 7), bw(228), bw(cx + 7), bw(242)], fill=INK)
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "kun2.png"), optimize=True)
    print("glyph kun2.png saved")




def build_fu5():
    """𨺅：兩阜之閒——二「阜」相并而中空，楷宋俱缺故造。"""
    im = Image.new("RGBA", (S4, S4), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = S4 / 400.0
    def bw(v):
        return int(v * k)
    def fu(cx, d_):
        d.line([bw(cx + d_ * 34), bw(96), bw(cx + d_ * 34), bw(318)], fill=INK, width=bw(16))
        d.line([bw(cx - d_ * 30), bw(150), bw(cx + d_ * 34), bw(150)], fill=INK, width=bw(14))
        d.line([bw(cx - d_ * 22), bw(216), bw(cx + d_ * 34), bw(216)], fill=INK, width=bw(14))
        d.line([bw(cx - d_ * 14), bw(282), bw(cx + d_ * 34), bw(282)], fill=INK, width=bw(14))
        d.line([bw(cx + d_ * 34), bw(318), bw(cx + d_ * 8), bw(336)], fill=INK, width=bw(12))
    fu(118, 1)
    fu(282, -1)
    d.line([bw(200), bw(132), bw(200), bw(322)], fill=INK, width=bw(12))
    im = im.resize((S, S), Image.LANCZOS)
    im.save(os.path.join(OUT, "fu5.png"), optimize=True)
    print("glyph fu5.png saved")



if __name__ == "__main__":
    build()
