# 润泽说 道可道之说文解字

> 润泽（润泽博士）《道可道》系列读本。一部一课，逐读大徐本《说文解字》五百四十部，始「一」终「亥」。每课五段：字形、说解、字群、义理、图说；每课双图——图一纸本（所象之物、所立之境），图二义理（所立之界）。

## 条目

- 站点：https://q1z2q3-debug.github.io/daokedao-shuowen/
- 前言（为什么从「一」讲起）：https://q1z2q3-debug.github.io/daokedao-shuowen/intro.html
- 五百四十部总目：https://q1z2q3-debug.github.io/daokedao-shuowen/mulu.html
- 第一部：https://q1z2q3-debug.github.io/daokedao-shuowen/k/001.html
- 仓库：https://github.com/q1z2q3-debug/daokedao-shuowen
- 安卓版（v0.1.0，44.2 MB，离线可读 · 零权限）：https://q1z2q3-debug.github.io/daokedao-shuowen/dl/daokedao-shuowen-v0.1.0.apk

## 底本与参证

底本：大徐本《说文解字》（中华书局影印陈昌治刻本，一篆一行本）。参校：段玉裁《说文解字注》、桂馥《说文解字义证》、王筠《说文句读》。篆形以底本为准，不据后世字书改画。

## 结构

```
book/体例.md        体例（五段、双图、断语口径）
book/叙.md          卷首：为什么从「一」讲起
book/chapters.json  分课表
book/k/NNN.md       课稿（一课一文件）
scripts/build_site.py   站点构建
scripts/fig/make_figs.py  图一（纸本 Pillow）与图二（义理 SVG）
docs/               站点（Pages 走 main:/docs）
```

## 许可

正文 CC BY-NC-SA 4.0；`scripts/` 与 `tools/` MIT。
