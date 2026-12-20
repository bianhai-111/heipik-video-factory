---
name: surgical-patch-frames-15s
description: 15 秒外科手术级 Remotion 局部帧区间补帧脚本（支持 --ranges 批量修多段，原音轨无损保留 -c:a copy，绝不整片重渲）。
---

# 模块 12：15 秒外科手术级局部补帧（告别改 1 个错字整片重渲）

## 适用场景
- 2 分钟成片已经渲染完毕，突然发现第 48 秒有个错字或某 2 秒动效想换一下。
- 传统做法：整片重渲 15–30 分钟。
- 本模块做法：**只重渲指定帧区间 `--ranges "1410-1490"`**，再用 `ffmpeg` 原位无损拼回并保留原音轨，**约 15 秒修完、不碰其余 99% 画面**！

## 用法
```bash
python3 patch_frames_ranges.py \
  --comp MyComposition \
  --base ./out/full_master.mp4 \
  --ranges "1410-1490,2100-2160" \
  --out ./out/full_master_patched.mp4 \
  --fps 30
```

> **最佳实践（先验 20 秒样片）**：新片永远先用 `--frames 0-599` 渲染前 20 秒样片确认画风、字幕居中和节奏，过关后再跑全片；局部小修一律走本脚本，绝不从头重渲。
