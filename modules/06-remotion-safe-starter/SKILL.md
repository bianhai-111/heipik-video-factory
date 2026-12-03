---
name: remotion-safe-starter
description: Remotion 4 极速渲染（JPEG-96 + 16GB跨窗防爆锁）、15秒外科局部补帧（免整片重渲）、竖屏 9:16 安全区与动态光晕起手工具包。
---

# 模块 06：Remotion 极速渲染、15 秒外科补帧与竖屏安全区起手包

## 解决什么痛点（v2.0 极速防空转升级）
- **告别龟速 PNG 渲染**：改用 `--image-format=jpeg --jpeg-quality=96 --gl=angle --concurrency=3`，实测比传统 PNG 管道快 **2.5–3 倍**，在 `yuv420p` H.264 成片下肉眼无差，且跨窗口加 `fcntl` 互斥锁防止 16GB 电脑并发爆 Swap。
- **告别“改 2 秒重渲 15 分钟”**：内置 `fast_render_patch.py patch`，无论改局部画面还是修 1–2 帧花屏，仅重渲改动区间并帧级无损拼回原片（原音轨 `-c:a copy` 零损），**15 秒搞定局部返工**。
- **告别竖屏裁切/按钮遮挡与素材冻帧**：提供 16 帧安全区红框预检联系表与 `<OffthreadVideo>` 零冻帧规范。

## 核心文件
- `scripts/fast_render_patch.py`：跨窗 16GB 互斥锁极速渲染（`render`）+ 15 秒外科局部补帧（`patch`）。
- `scripts/preflight_stills.mjs`：10 秒抽 16 帧叠加竖屏按钮安全区红框并拼成 4×4 联系表，大渲前一眼排雷。
- `scripts/make_contact_sheet.py`：任意图片/视频素材目录一键拼 4×4 编号联系表，让 AI 1 张图看完全部素材大幅省 Token。
- `src/StudioAmbientBackdrop.tsx`：瓷白 / 钛金暗黑 / 暖白三种 Apple Keynote 级缓慢流动光晕底，彻底消灭外围死静画框。

## 快速用法
```bash
# 1. 大渲前 10 秒安全区预检（16 帧拼 1 张图）
node scripts/preflight_stills.mjs MyVideo ./preflight 0,45,90,180,300 --safe-zone

# 2. 极速渲染正片（JPEG-96 + ANGLE + 跨窗锁，比 PNG 快 3×）
python3 scripts/fast_render_patch.py render --project ./motion-engine --comp MyVideo --out ./output/final.mp4

# 3. 局部修改 / 坏帧 15 秒外科补帧（严禁整片重渲！）
python3 scripts/fast_render_patch.py patch --project ./motion-engine --comp MyVideo --base ./output/final.mp4 --start-frame 1570 --end-frame 1580
```

## `<OffthreadVideo>` 零冻帧铁律
凡在条件分支（`if (frame >= X)`）内挂载短视频素材，**必须外包独立 `<Sequence from={X}>`** 让视频从局部第 `0` 帧起播（严禁吃父组件高帧号冻死在最后一帧）；若片段长于素材原时长，再包一层 `<Loop durationInFrames={素材帧数}>`。
