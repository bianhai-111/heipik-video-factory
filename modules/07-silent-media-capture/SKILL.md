---
name: silent-media-capture
description: 零弹窗静默素材抓取与 100% 不可见无头网页录屏模块（v3.0 新增）。用单并发防 429 的 yt-dlp CLI 静默切取 YouTube/B站/X/Reddit 公开 B-roll，并用 `--headless=new` 隐身 Chrome 录制网页交互演示与高清截图，彻底杜绝 AI 劫持前台可见浏览器弹窗打断工作！
---

# 模块 07：零弹窗静默抓视频 & 100% 不可见无头网页录屏（v3.0 新增）

## 解决哪两大常见翻车？
1. **并发裸刷 `yt-dlp` 触发 YouTube 429 限流** → AI 慌乱中把你正在用的可见 Chrome 强行拉到电脑最前面打开 YouTube 录屏，疯狂弹窗打断工作！
2. **需要录制软件官网/产品 Demo 交互时直接抢前台窗口** → 鼠标焦点和桌面全被霸占。

## 三条「零弹窗静默抓取」架构铁律
1. **命令行优先（CLI-First）**：抓 YouTube / B站 / X / Reddit / 公开新闻视频切片，一律优先走 `scripts/fetch_real_media.py video`（内置 `--sleep-requests 1.5` 单并发礼貌限速防 429 + `android_vr/ios/web` 多客户端自动兜底），严禁多进程并发猛刷 `yt-dlp`。
2. **网页录屏/截图一律走完全不可见的 `--headless=new` 临时 Chrome**：调用 `scripts/capture_web_headless.mjs` 启动独立隐身无头进程，跑完自动销毁进程与临时目录，**零弹窗、绝不碰你常驻的登录态 Chrome**！
3. **操作已登录 Chrome（如模块 02 的 Flow）严禁抢焦点**：绝不调用 `Page.bringToFront`、`Target.activateTarget` 或不带 `background: true` 的 `Target.createTarget`，macOS 启动一律加 `open -g` 后台拉起。

## 核心脚本
- `scripts/fetch_real_media.py`：
  - `video`：抗 429 静默 `yt-dlp` 精准切段下载并归一化为 30fps H.264 无声 B-roll MP4（直插 Remotion `<OffthreadVideo>`）；
  - `photo` / `multi-photo`：从 Wikimedia Commons 批量抓取同一主题/人物的多张不同场景高清实景照（杜绝全片反复用同一张脸）；
  - `portrait`：拉取 Wikipedia 高清人物主照。
- `scripts/capture_web_headless.mjs`：
  - 100% 不可见 `--headless=new` Chrome 网页平滑滚动录屏（输出 30fps H.264 MP4）或 2x 高清截图（PNG）。

## 快速用法
```bash
# 1. 静默切取公开视频 6 秒高清无声 B-roll（单并发抗 429，不弹任何窗口）
python3 scripts/fetch_real_media.py video "https://www.youtube.com/watch?v=VIDEO_ID" -o ./assets/broll_01.mp4 --start 15 --duration 6

# 2. 批量拉取同一人物/主题 5 张不同场景高清真照
python3 scripts/fetch_real_media.py multi-photo "Artificial intelligence data center" --out-dir ./assets/dc_pack --count 5

# 3. 100% 不可见无头 Chrome 录制官网 8 秒平滑滚动演示（零弹窗！）
REMOTION_PKG_JSON=./motion-engine/package.json \
  node scripts/capture_web_headless.mjs --url "https://example.com" --out ./assets/web_demo.mp4 --duration 8 --scroll

# 4. 100% 不可见无头 Chrome 抓 2x 高清网页截图
REMOTION_PKG_JSON=./motion-engine/package.json \
  node scripts/capture_web_headless.mjs --url "https://example.com" --screenshot ./assets/web_hero.png --width 1280 --height 800
```
