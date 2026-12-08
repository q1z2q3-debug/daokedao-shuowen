# -*- coding: utf-8 -*-
"""构建《说文解字》站点：book/*.md -> docs/k/NNN.html + docs/index.html"""
import os, re, json, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BOOK = os.path.join(ROOT, "book")
DOCS = os.path.join(ROOT, "docs")
K = os.path.join(DOCS, "k")
SITE = "https://q1z2q3-debug.github.io/daokedao-shuowen"
CN = "〇一二三四五六七八九十"
CNF = {1:"一",2:"二",3:"三",4:"四",5:"五",6:"六",7:"七",8:"八"}


def cn_num(n):
    if n < 10:
        return CN[n]
    if n < 20:
        return "十" + (CN[n % 10] if n % 10 else "")
    if n < 100:
        return CN[n // 10] + "十" + (CN[n % 10] if n % 10 else "")
    h, r = divmod(n, 100)
    out = CN[h] + "百"
    if r == 0:
        return out
    if r < 10:
        return out + "零" + CN[r]
    return out + cn_num(r)
VER = open(os.path.join(ROOT, "VERSION")).read().strip()

CSS = """
:root{--paper:#F7F4EE;--ink:#25211D;--red:#994433;--brown:#7C6D5C;--line:#DCD5C8;}
*{box-sizing:border-box}
html,body{margin:0;background:var(--paper);color:var(--ink);overflow-x:hidden}
body{font-family:"Noto Serif SC","Songti SC","Source Han Serif SC",serif;font-size:17px;line-height:1.95;
 max-width:760px;margin:0 auto;padding:48px 28px 96px}
h1{font-size:28px;letter-spacing:3px;text-align:center;margin:6px 0 4px;font-weight:700}
h2{font-size:19px;margin:44px 0 12px;letter-spacing:2px;border-left:3px solid var(--red);padding-left:10px;font-weight:700}
p{margin:0 0 14px;text-align:justify}
blockquote{border-left:2px solid var(--line);margin:14px 0;padding:4px 0 4px 16px;color:#3B352F;font-size:15.5px;background:#FCFAF6}
blockquote p{letter-spacing:1.2px}
figure{margin:26px 0;text-align:center}
figure img{width:100%;max-width:760px;border:1px solid var(--line);background:#F7F4EE}
figcaption{color:var(--brown);font-size:12.5px;letter-spacing:1px;margin-top:8px}
hr{border:none;border-top:1px solid var(--line);margin:36px 0}
.foot{color:var(--brown);font-size:12px;text-align:center;margin-top:60px;letter-spacing:1px}
a{color:var(--red);text-decoration:none}
.toc{columns:2;column-gap:28px;font-size:15px}
.toc p{margin:0 0 8px;text-align:left}
details.prompt{border-left:2px solid var(--line);padding:8px 14px;margin:10px 0 20px;color:#4A453F;font-size:14px}
"""

SHELL = """<!doctype html><html lang="zh-Hans"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}"><style>{css}</style></head><body>
{body}
<div class="foot">{foot}</div></body></html>
"""


def conv(md):
    """极简 md 转换：标题、段、引用、图、details。"""
    out = []
    for blk in re.split(r"\n{2,}", md.strip()):
        b = blk.strip()
        if b.startswith("### "):
            out.append("<h3>%s</h3>" % H.escape(b[4:]))
        elif b.startswith("## "):
            out.append("<h2>%s</h2>" % H.escape(b[3:]))
        elif b.startswith("# "):
            out.append("<h1>%s</h1>" % H.escape(b[2:]))
        elif b.startswith("> "):
            lines = [re.sub(r"^>\s?", "", l) for l in b.split("\n")]
            out.append("<blockquote>%s</blockquote>" % "".join("<p>%s</p>" % H.escape(l) for l in lines if l.strip()))
        elif b.startswith("<details"):
            out.append(b)
        else:
            paras = []
            for line in b.split("\n"):
                line = line.strip()
                if not line:
                    continue
                line = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", H.escape(line))
                line = re.sub(r"^\s*[-—]\s*", "· ", line)
                paras.append("<p>%s</p>" % line)
            out.append("".join(paras))
    return "\n".join(out)


def main():
    chs = json.load(open(os.path.join(BOOK, "chapters.json"), encoding="utf-8"))["chapters"]
    os.makedirs(K, exist_ok=True)
    built = 0
    for c in chs:
        f = os.path.join(BOOK, c["file"])
        if not os.path.exists(f):
            continue
        md = open(f, encoding="utf-8").read()
        n = c["no"]
        figs = ""
        f1 = os.path.join(DOCS, "assets/fig1/%03da-tu1.jpg" % n)
        f2 = os.path.join(DOCS, "assets/fig2/%03d.svg" % n)
        if os.path.exists(f1):
            figs += '<figure><img src="../assets/fig1/%03da-tu1.jpg" alt="图一"><figcaption>图一 纸本</figcaption></figure>' % n
        if os.path.exists(f2):
            figs += ('<figure><div style="border:1px solid var(--line);background:#FCFAF6;padding:6px">'
                     '<img src="../assets/fig2/%03d.svg" alt="图二" style="border:0"></div>'
                     '<figcaption>图二 义理</figcaption></figure>') % n
        body = conv(md)
        # 田字格：字形段之前，一格一字
        gt = os.path.join(DOCS, "assets/tian/%03d.png" % n)
        if os.path.exists(gt):
            zheng = {"丄": "上", "玨": "珏", "𧮫": "（篆意定形）", "𠦃": "（篆意定形）", "䇂": "（篆意定形）", "𠬞": "（篆意定形）", "𠬜": "（篆意定形）", "䢅": "（篆意定形）", "䰜": "（篆意定形）"}.get(c["key"], c["key"])
            gfig = ('<figure style="margin:22px 0 26px"><img src="../assets/tian/%03d.png" alt="田字格" '
                    'style="width:180px;max-width:180px;border:0;background:none">'
                    '<figcaption>田字格 正字「%s」</figcaption></figure>') % (n, zheng)
            if "</blockquote>" in body:
                body = body.replace("</blockquote>", "</blockquote>" + gfig, 1)
            else:
                body = gfig + body
        # 字库无楷形之字：正文内嵌定形图，避免豆腐块
        TITLE_ALT = {"𨺅": "二阜之闲（fù）"}
        GLYPH_INLINE = {"𨺅": "../assets/glyph/fu5.png","䖵": "../assets/glyph/kun2.png","菐": "../assets/glyph/bo.png","𠂆": "../assets/glyph/yi6.png", "乁": "../assets/glyph/yi7.png","𩔞": "../assets/glyph/yi5.png", "𡐦": "../assets/glyph/duo2.png", "𠄒": "../assets/glyph/chui3.png","𦣞": "../assets/glyph/yi4.png", "𠦬": "../assets/glyph/guai.png","𠃉": "../assets/glyph/ya4.png","沝": "../assets/glyph/shui2.png",
            "㓞": "../assets/glyph/qia.png",
            "𠦒": "../assets/glyph/pan2.png",
            "𢆶": "../assets/glyph/you2.png",
            "𠬪": "../assets/glyph/piao.png",
            "𣦼": "../assets/glyph/can2.png",
            "叀": "../assets/glyph/zhuan.png",
            "𠘧": "../assets/glyph/shu2.png",
            "𥄎": "../assets/glyph/xue.png",
            "𦫳": "../assets/glyph/guai.png",
            "𥄕": "../assets/glyph/mo.png",
            "𧮫": "../assets/glyph/kuo.png",
            "𠦃": "../assets/glyph/sa.png",
            "䇂": "../assets/glyph/qian.png",
            "𠬞": "../assets/glyph/gong.png",
            "𠬜": "../assets/glyph/pan.png",
            "䢅": "../assets/glyph/chen.png",
            "䰜": "../assets/glyph/li2.png",
            "㫃": "../assets/glyph/yan.png",
            "𢎘": "../assets/glyph/han.png",
            "𣐺": "../assets/glyph/han2.png",
            "𠧪": "../assets/glyph/tiao.png",
            "𠀠": "../assets/glyph/ji.png",
            "𠑹": "../assets/glyph/gu2.png",
            "𦣻": "../assets/glyph/shou2.png",
            "𥄉": "../assets/glyph/jiao2.png",
            "𠨍": "../assets/glyph/qing.png",
            "𤉡": "../assets/glyph/si2.png",
            "㣇": "../assets/glyph/yi3.png",
            "𢊁": "../assets/glyph/zhi3.png",
            "𠂹": "../assets/glyph/chui.png",
            "𠌶": "../assets/glyph/hua.png",
            "𠙴": "../assets/glyph/xu2.png",
            "𡕒": "../assets/glyph/kua.png",
            "𣆪": "../assets/glyph/hou.png",
            "𣎵": "../assets/glyph/bie.png",
            "𣥂": "../assets/glyph/bo3.png",
            "𥝌": "../assets/glyph/qu3.png",
            "𨛜": "../assets/glyph/xiang.png",
            "𩫏": "../assets/glyph/guo.png",
            "𣎳": "../assets/glyph/pin.png",
            "𠔼": "../assets/glyph/mao2.png",
        }
        for k_, v_ in GLYPH_INLINE.items():
            body = body.replace(k_, '<img src="%s" alt="%s" '
                              'style="height:1.28em;vertical-align:-0.22em;border:0;background:none">'
                              % (v_, k_))
        if figs:
            body = body + "<hr>" + figs
        prev_n, next_n = n - 1, n + 1
        pv = ('<a href="%03d.html">上一课</a>' % prev_n) if prev_n >= 1 else '<span>上一课</span>'
        nx = ('<a href="%03d.html">下一课</a>' % next_n) if next_n <= len(chs) else '<span>下一课</span>'
        body = body + ('<hr><p style="text-align:center;font-size:15px">%s · <a href="index.html">目录</a> · %s</p>'
                       % (pv, nx))
        page = SHELL.format(
            title="第%03d课 %s · 润泽说 道可道之说文解字" % (n, TITLE_ALT.get(c["key"], c["key"])),
            desc="《说文》第五百四十部首之第%d部" % n,
            canonical="%s/k/%03d.html" % (SITE, n), css=CSS, body=body,
            foot="润泽说 道可道之说文解字 · 弟%s篇第%s部 · v%s" % (CNF.get(c["pian"], str(c["pian"])) if c["pian"] < 10 else cn_num(c["pian"]), cn_num(n), VER))
        open(os.path.join(K, "%03d.html" % n), "w", encoding="utf-8").write(page)
        built += 1

    # 总目
    def _kh(c):
        k = c["key"]
        if k in GLYPH_INLINE:
            fn = os.path.basename(GLYPH_INLINE[k])
            return ('<img src="assets/glyph/%s" alt="%s" '
                    'style="height:1.24em;vertical-align:-0.22em;border:0;background:none">') % (fn, k)
        return k
    items = "".join('<p><a href="k/%03d.html">第%03d课 %s</a></p>' % (c["no"], c["no"], _kh(c)) for c in chs)
    _a, _b = chs[0], chs[-1]
    _scope = ("弟%s篇至弟%s篇 · 共 %d 部" % (cn_num(_a["pian"]), cn_num(_b["pian"]), len(chs))
              if _a["pian"] != _b["pian"] else "弟%s篇 · 共 %d 部" % (cn_num(_a["pian"]), len(chs)))
    mulu = '<h1>五百四十部总目</h1><p style="text-align:center;color:#7C6D5C;font-size:13px">%s · v%s</p><hr><div class="toc">%s</div>' % (_scope, VER, items)
    open(os.path.join(DOCS, "mulu.html"), "w", encoding="utf-8").write(
        SHELL.format(title="总目 · 说文解字", desc="五百四十部总目", canonical=SITE + "/mulu.html",
                     css=CSS, body=mulu, foot="润泽说 道可道之说文解字 · v" + VER))

    # 前言
    intro = os.path.join(BOOK, "叙.md")
    if os.path.exists(intro):
        body = conv(open(intro, encoding="utf-8").read())
        open(os.path.join(DOCS, "intro.html"), "w", encoding="utf-8").write(
            SHELL.format(title="前言 · 说文解字", desc="为什么从「一」讲起", canonical=SITE + "/intro.html",
                         css=CSS, body=body, foot="润泽说 道可道之说文解字 · 前言 · v" + VER))

    # 待补
    _all = json.load(open(os.path.join(BOOK, "540.json"), encoding="utf-8"))["items"]
    pend = [c for c in _all if not os.path.exists(os.path.join(K, "%03d.html" % int(c["no"])))]
    if pend:
        PENDING_GLYPH = set()   # 两体俱缺、尚未造定形者，待补页以「□」出之，不硬凑异形
        lst = "".join('<p>第%03d课 %s <span style="color:#8A7C6A">弟%s篇</span></p>'
                      % (int(c["no"]), ("□" if c["char"] in PENDING_GLYPH else c["char"]), c["pian"]) for c in pend)
        dbody = ('<h1>待补之课</h1><p style="text-align:center;color:#7C6D5C">'
                 '已落 %d 部 · 尚待 %d 部（总五百四十部）</p><hr>%s'
                 % (540 - len(pend), len(pend), lst))
    else:
        dbody = ('<h1>全部落齐</h1><p style="text-align:center;color:#7C6D5C">五百四十部已全部落盘 · 始一终亥</p>'
                 '<p style="text-align:center;color:#7C6D5C;font-size:13px">亥而生子，复从一起</p>')

    open(os.path.join(DOCS, "daihu.html"), "w", encoding="utf-8").write(
        SHELL.format(title="待补 · 说文解字", desc="待补之课", canonical=SITE + "/daihu.html",
                     css=CSS, body=dbody, foot="润泽说 道可道之说文解字 · v" + VER))

    # 首页
    recent = "".join('<p><a href="k/%03d.html">第%03d课 %s</a></p>' % (c["no"], c["no"], _kh(c))
                     for c in chs if os.path.exists(os.path.join(K, "%03d.html" % c["no"])))
    body = ('<h1>道可道之说文解字</h1>'
            '<div style="text-align:center;color:#7C6D5C;font-size:13px;letter-spacing:1.5px">'
            '润泽说 · 五百四十部 · 始一终亥 · v%s</div>'
            '<p style="text-align:center;font-size:14px"><a href="intro.html">前言</a> · '
            '<a href="mulu.html">五百四十部总目</a> · <a href="daihu.html">待补</a> · '
            '已落 <em>%d</em> 课</p>%s<hr><div class="toc">%s</div>') % (VER, built, apk_block(VER), recent)
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(
        SHELL.format(title="润泽说 道可道之说文解字", desc="五百四十部逐部读：字形、说解、字群、义理",
                     canonical=SITE + "/", css=CSS, body=body,
                     foot="润泽说 道可道之说文解字 · v%s · CC BY-NC-SA 4.0" % VER))
    print("built %d ke; version %s" % (built, VER))


def apk_block(ver):
    """首页下载块：包在才出块（<!-- apk-dl:start --> 包住，灌 APK 资产时剥除）。"""
    name = "daokedao-shuowen-v%s.apk" % ver
    path = os.path.join(DOCS, "dl", name)
    if not os.path.exists(path):
        return ""
    size = "%.1f MB" % (os.path.getsize(path) / 1048576.0)
    return ('<!-- apk-dl:start --><p style="text-align:center;font-size:14px;margin:10px 0">'
            '安卓版：<a href="dl/%s">下载 APK（%s，离线可读 · 零权限）</a></p><!-- apk-dl:end -->'
            % (name, size))


if __name__ == "__main__":
    main()
