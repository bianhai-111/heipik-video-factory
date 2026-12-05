---
name: triple-green-audit
description: 视频成片四道反 PPT 硬锁与零误杀诊断工具（v3.0）：渲染前 1 秒源码级防 PPT 分镜密度门禁（beat_density_lint）+ 字幕合规预检；渲染后动态差硬门禁 + 28s 360p 中后段动态抽检短片自审 + 坏帧定位配合 15 秒补帧。
---

# 模块 05：四道反 PPT 硬锁与零误杀质检门禁（v3.0）

## 解决哪两大真实工程痛点？
1. **痛点 A（v2.0 解决）：误杀死循环空转** —— 把易误杀白闪/边框的 `glitch_frame` / `anti_template` 从“自动打回整片重渲”降级为按需诊断，发现孤立坏帧直接交模块 `06` 做 **15 秒外科补帧**。
2. **痛点 B（v3.0 彻底根治）：「前 25 秒炸裂、中后段退化成 15–20 秒静态文字 PPT」** —— 过去只在渲染前看 16 帧静态联系表，AI 根本看不出中后段是不是“弹完 0.4s `spring` 后死静 15 秒”。v3.0 上线 **四道反 PPT 硬锁**：
   - **锁 ① 源码级节奏密度门禁（`beat_density_lint.py`，渲染前 1 秒零 Token 拦截）**：硬锁任意叶子分镜 **`<= 6.5s`（`195` 帧）**、每 25s 至少 1 处真实 `<OffthreadVideo>`、每 8s 至少 1 处持续 `interpolate()` 运动层（彻底封杀“弹完 `spring` 就死静”的伪动态卡）！
   - **锁 ② 字幕与平台合规预检（`lint_subtitles.py`，渲染前 0.1 秒）**：提前拦下字幕孤字换行、超长标题与常见违禁词。
   - **锁 ③ 动态像素差硬门禁（`motion_diff_audit.py`，渲染后）**：拦截全片连续 `>= 2s` 静态死屏。
   - **锁 ④ 28s 360p 中后段动态抽检短片（`make_dynamic_spotcheck.py`，渲染后必看！）**：自动在全片 `14%–94%` 区间均匀抽 10 段 × 2.8s 拼成仅 `~1.5 MB` 的 `_dynamic_spotcheck_360p.mp4`，让多模态 AI 亲眼看完中后段真实动态，彻底消灭“靠静态截图蒙混交片”的盲区！

## 核心脚本
- `scripts/beat_density_lint.py`：**[v3.0 新增]** 1 秒源码级防 PPT 硬门禁（单镜 `<= 6.5s` + 视频密度 + 持续 `interpolate()` 下限）。
- `scripts/make_dynamic_spotcheck.py`：**[v3.0 新增]** 一键生成全片中后段 28s 360p 动态抽检短片（`~1.5 MB`）。
- `scripts/lint_subtitles.py`：0.1 秒检查字幕行宽孤字换行、标题字数与常见敏感词。
- `scripts/motion_diff_audit.py`：逐秒检测像素动态差异，拦截静态 PPT 听书段。
- `scripts/glitch_frame_audit.py`：按需定位孤立 1–2 帧 GPU 撕裂（输出精确帧号交模块 `06` 15 秒局部补帧）。
- `scripts/anti_template_audit.py`：按需评估外围静止画框比例与大换景次数。

## 快速用法
```bash
# 1. 渲染前 1 秒双静态硬拦（字幕合规 + 反 PPT 节奏密度）
python3 scripts/lint_subtitles.py --tsx ./src/MyVideo.tsx --title "你的视频标题"
python3 scripts/beat_density_lint.py --files ./src/MyVideo.tsx ./src/Act2.tsx ./src/Act3.tsx --total-sec 180

# 2. 渲染后硬门禁 + 自动生成 28s 360p 中后段动态抽检短片（让 AI 亲眼看完再交片！）
python3 scripts/motion_diff_audit.py ./output/final.mp4
python3 scripts/make_dynamic_spotcheck.py --in ./output/final.mp4

# 3. 按需坏帧诊断（检出孤立帧直接调模块 06 做 15 秒补帧，绝不整片死循环重渲！）
python3 scripts/glitch_frame_audit.py ./output/final.mp4
```
