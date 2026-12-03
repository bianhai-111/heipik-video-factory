---
name: remotion-safe-starter
description: Remotion 4 竖屏（9:16）安全区字幕、流动光晕防模板背景与 16 帧联系表极速预检起手工具包。
---

# 模块 06：Remotion 竖屏安全区与动态背景起手模板

## 核心文件
- `src/StudioAmbientBackdrop.tsx`：瓷白 / 钛金暗黑 / 暖白三种 Apple Keynote 级缓慢流动光晕底，彻底消灭外围死静画框，助力通过反模板审计。
- `scripts/preflight_stills.mjs`：10 秒内抽取 16 个关键帧叠加竖屏按钮安全区红框并合成一张 4×4 联系表，大渲前一眼看清所有遮挡与排版问题。
- `scripts/make_contact_sheet.py`：任意图片/视频素材目录一键拼 4×4 编号联系表，让 AI 一张图看完全部素材，大幅节省 Token。

## 渲染防花屏与零冻帧 2 条铁律
1. **16GB Apple Silicon 推荐渲染参数**：`--image-format=png --gl=angle --concurrency=2`（实测比 4 并发更快且 0 GPU 花屏）。
2. **`<OffthreadVideo>` 零冻帧法则**：凡在条件分支中挂载短视频素材，必须外包独立 `<Sequence from={...}>` 让视频从局部第 `0` 帧起播；若段长大于素材原时长，再包一层 `<Loop durationInFrames={素材帧数}>`。
