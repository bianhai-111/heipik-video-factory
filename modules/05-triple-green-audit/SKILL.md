---
name: triple-green-audit
description: 视频成片轻量质检与零误杀防空转诊断工具：字幕行宽与合规静态预检 + 高动态诊断 + 孤立坏帧定位（配合 15 秒外科补帧，杜绝 AI 陷入无效循环重渲）。
---

# 模块 05：视频成片防翻车诊断与零空转质检门禁（v2.0）

## 解决什么痛点（v2.0 拒绝误杀空转）
早期把所有脚本设为“失败即打回整片重渲”时，正常的白色转场闪切或极简边框容易触发误报，导致 AI 陷入**反复空转重渲、白白耗掉几十分钟**。

本模块升级为 **「大渲前硬拦 + 渲染后快速诊断 + 15 秒外科定点修补」** 三原则：
1. **渲染前必跑（0.1 秒）**：`lint_subtitles.py` 提前拦下字幕孤字换行、超长标题与平台敏感词，零成本免返工。
2. **渲染后按需诊断（不设盲目死循环硬拦截）**：
   - `motion_diff_audit.py`：快速扫描是否有连续静态 PPT 听书秒；
   - `glitch_frame_audit.py`：定位偶发 GPU 撕裂/黑闪坏帧——**若只报个别帧（如 `frame=1574`），严禁整片重渲！直接配合模块 `06` 的 `fast_render_patch.py patch` 15 秒局部补帧**（如果是自己写的正常白闪转场，直接放行即可，绝不空转）；
   - `anti_template_audit.py`：辅助评估外围画框活度与大换景次数，作为排版参考而非死循环拦截器。

## 核心脚本
- `scripts/lint_subtitles.py`：0.1 秒检查字幕行宽孤字换行、标题字数与常见敏感词。
- `scripts/motion_diff_audit.py`：逐秒检测像素动态差异，找出静态听书段。
- `scripts/glitch_frame_audit.py`：逐帧定位黑帧闪断或孤立 1–2 帧 GPU 撕裂（输出精确帧号供 15 秒补帧）。
- `scripts/anti_template_audit.py`：评估外围静止画框比例与整屏大换景次数。

## 快速用法
```bash
# 渲染前 0.1 秒静态排雷
python3 scripts/lint_subtitles.py --tsx ./src/MyVideo.tsx --title "你的视频标题"

# 渲染后按需诊断（仅在发现真实坏帧时用 patch 15秒局修，绝不整片死循环重渲！）
python3 scripts/motion_diff_audit.py ./output/final.mp4
python3 scripts/glitch_frame_audit.py ./output/final.mp4
python3 scripts/anti_template_audit.py ./output/final.mp4
```
