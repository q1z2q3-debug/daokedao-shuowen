# -*- coding: utf-8 -*-
"""田字格：每课一字，楷书正字入格，置于「字形」段之前。

产物：docs/assets/tian/NNN.png（300×300，纸底，外框实线、内十字虚线）
用法：python3 scripts/fig/make_grid.py [课号 ...]
"""
import os, sys, json
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "docs/assets/tian")
S = 300
PAPER = (252, 250, 246)
INK = (37, 33, 29)
FRAME = (186, 178, 162)
DASH = (206, 198, 182)
KAI = "/usr/share/fonts/truetype/arphic/ukai.ttc"
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"

# 上古字形的通行正字（页面上写正字，篆形另见正文）
ZHENG = {"丄": "上", "丨": "丨", "屮": "屮", "艸": "艸", "蓐": "蓐", "茻": "茻", "玨": "珏"}


def dash_line(d, p0, p1, dash=14, gap=10, col=DASH, w=2):
    x0, y0 = p0; x1, y1 = p1
    L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    n = int(L // (dash + gap)) + 1
    for i in range(n):
        t0 = i * (dash + gap) / L
        t1 = min(1, (i * (dash + gap) + dash) / L)
        d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0),
                (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=col, width=w)


def build(no, ch, py=""):
    os.makedirs(OUT, exist_ok=True)
    img = Image.new("RGB", (S, S), PAPER)
    d = ImageDraw.Draw(img)
    m = 46
    d.rectangle([m, m, S - m, S - m], outline=FRAME, width=2)
    cx = cy = S // 2
    dash_line(d, (m, cy), (S - m, cy))
    dash_line(d, (cx, m), (cx, S - m))
    ch0 = ZHENG.get(ch, ch)
    GLYPH = {"𨺅": "fu5.png","䖵": "kun2.png","𠂆": "yi6.png", "乁": "yi7.png","𩔞": "yi5.png", "𡐦": "duo2.png", "𠄒": "chui3.png","𦣞": "yi4.png", "𠦬": "guai.png","𠃉": "ya4.png","沝": "shui2.png","㓞": "qia.png", "𠦒": "pan2.png", "𢆶": "you2.png", "𠬪": "piao.png", "𣦼": "can2.png", "叀": "zhuan.png",
         "𠘧": "shu2.png", "𥄎": "xue.png", "𦫳": "guai.png", "𥄕": "mo.png", "𧮫": "kuo.png", "𠦃": "sa.png", "䇂": "qian.png",
             "菐": "bo.png", "𠬞": "gong.png", "𠬜": "pan.png",
             "䢅": "chen.png", "䰜": "li2.png", "㫃": "yan.png", "𢎘": "han.png", "𣐺": "han2.png", "𠧪": "tiao.png", "𠙴": "xu2.png", "𣆪": "hou.png", "𣎵": "bie.png", "𠂹": "chui.png", "𠌶": "hua.png", "𥝌": "qu3.png", "𨛜": "xiang.png", "𩫏": "guo.png", "𣎳": "pin.png", "𠔼": "mao2.png", "𠀠": "ji.png", "𣥂": "bo3.png", "𡕒": "kua.png", "𠑹": "gu2.png", "𦣻": "shou2.png", "𥄉": "jiao2.png", "𠨍": "qing.png", "𤉡": "si2.png", "㣇": "yi3.png", "𢊁": "zhi3.png"}
    if ch in GLYPH:
        g = Image.open(os.path.join(ROOT, "docs/assets/glyph", GLYPH[ch]).replace("tian", "glyph"))
        g = g.convert("RGBA").resize((int(S * 0.66), int(S * 0.66)), Image.LANCZOS)
        img = img.convert("RGBA")
        img.paste(g, (int((S - g.width) / 2), int((S - g.height) / 2)), g)
        img.convert("RGB").save(os.path.join(OUT, "%03d.png" % no), optimize=True)
        return ch
    # 字号按字宽自适应：一、三之类窄字略放大
    size = 196
    path = KAI
    try:
        from fontTools.ttLib import TTCollection
        if ord(ch0) not in TTCollection(KAI).fonts[0].getBestCmap():
            path = SERIF
    except Exception:
        pass
    f = ImageFont.truetype(path, size, index=0)
    bb = d.textbbox((0, 0), ch0, font=f)
    w = bb[2] - bb[0]; h = bb[3] - bb[1]
    if w and w < size * 0.55:
        size = int(size * min(1.25, size * 0.66 / max(w, 1)))
        f = ImageFont.truetype(path, size, index=0)
    d.text((cx, cy + size * 0.06), ch0, font=f, fill=INK, anchor="mm")
    img.save(os.path.join(OUT, "%03d.png" % no), optimize=True)
    return ch0


if __name__ == "__main__":
    chs = json.load(open(os.path.join(ROOT, "book/chapters.json"), encoding="utf-8"))["chapters"]
    want = [int(a) for a in sys.argv[1:]]
    for c in chs:
        if want and c["no"] not in want:
            continue
        print(c["no"], build(c["no"], c["key"], c.get("py", "")))
