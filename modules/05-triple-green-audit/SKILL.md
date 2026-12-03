---
name: triple-green-audit
description: 视频成片工业级三重代码审计门禁：高动态审计（motion_diff_audit）+ 零花屏黑闪审计（glitch_frame_audit）+ 反固定模板审计（anti_template_audit）+ 字幕宽度合规检查。
---

# 模块 05：视频成片三重工业级代码审计门禁

## 解决什么痛点
AI 自动写代码剪片最容易翻车的 3 类硬伤：**① 静态 PPT 听书感**、**② Chromium GPU 并发渲染导致的 1–2 帧花屏/黑闪**、**③ 外围固定画框触发平台低质模板判重**。上线前串跑这 4 个本地脚本，几秒钟全部自动拦下！

## 核心脚本
- `scripts/motion_diff_audit.py`：逐秒检测画面像素动态差异，揪出任何连续静态秒。
- `scripts/glitch_frame_audit.py`：逐帧检测黑帧闪断与 1–2 帧 GPU 瓷砖花屏。
- `scripts/anti_template_audit.py`：检测外围静止画框占比与宏观大换景频率，杜绝固定边框 PPT。
- `scripts/lint_subtitles.py`：检查字幕行宽孤字换行与常见平台敏感极限词。

## 快速用法
```bash
python3 scripts/motion_diff_audit.py ./output/final.mp4
python3 scripts/glitch_frame_audit.py ./output/final.mp4
python3 scripts/anti_template_audit.py ./output/final.mp4
python3 scripts/lint_subtitles.py --tsx ./src/MyVideo.tsx --title "你的视频标题"
```
