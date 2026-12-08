# 说文解字 APK 交付审计 · v0.1.0

包：`dist/daokedao-shuowen-v0.1.0.apk`　SHA-256 `ad7273178e6e0d9769c44d8d1eec8b4c1a4866543a323356273662256622d8cf`　44,166,351 B（42.1 MiB）

## 五门

1. 清单：`package: name='com.runze.daokedaoshuowen' versionCode='1000' versionName='0.1.0' platformBuildVersionName='15' platformBuildVersionCode='35' compileSd`；minSdk 21、targetSdk 35、label「道可道之说文解字」、launchable `com.runze.daokedaoshuowen.MainActivity`；Manifest 无 `<uses-permission>`（零权限）。
2. 签名：v1 true / v2 true / v3 true；证书 SHA-256 `ab46bead699bce9a355b4b989f8c1ec0b78f5ba13d36f802c9b1facfc74f84ea`（runze-release，与系列同证）；`zipalign -c -v 4` Verification succesful。
3. 断链：解包 571 个 html（课页 540＋首页／前言／总目／待补 4 页），逐条 href/src 内部路径 os.path.exists，**0 处断链**；软链白名单（sitemap 等）不计。
4. 字体：`assets/fonts/serif-400.woff2` 1,018,324 B、`serif-700.woff2` 1,073,532 B（Noto Serif SC 子集，3759 字，家族名沿用页面 CSS 的"Noto Serif SC"）；Chromium 渲染 328 课，正文确为宋体，非黑体。
5. 体积与内容：`unzip -l` 中 `assets/k/` 计 **540** 页；assets 43.9 MB（图一 540 张、图二 540 帧、田字格 540 张、定形 52 张）；dex 5,424 B，含 `Lcom/runze/daokedaoshuowen/MainActivity;` 与两个匿名类，非占位。

## 线上

- 包：https://q1z2q3-debug.github.io/daokedao-shuowen/dl/daokedao-shuowen-v0.1.0.apk（HTTP 200，content-length 44,166,351，与本地同长）
- 校核：`docs/dl/SHA256SUMS.txt` 与本地 sha256sum 一致
- 首页下载块已挂（`<!-- apk-dl:start -->` 包住，灌包时剥除，包内无死链）

## 已知边界

- 本环境 Chromium headless 禁 `file://` 子资源，页面内嵌 glyph 图与图一图二在桌面上不显（显示为 alt 文本）；真机 WebView 读 `file:///android_asset/` 不受此限，系列既有包（论语／礼记）同机制已验。
- 未挂总站 `docs/apk` 与二维码：总站仓在本机有四个并列副本，主本未定，不虚设入口。
