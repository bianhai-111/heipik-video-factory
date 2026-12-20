---
name: anti-ppt-gate-and-slim-taste
description: 反“虎头蛇尾 PPT 病”双重自动安检（beat_density_lint.py + motion_diff_audit.py）与一页纸精炼剪辑审美红线本模板（拒绝几万字规则把 AI 塞傻）。
---

# 模块 13：反 PPT 帧差安检 + 一页纸审美红线本

## 解决什么痛点？
1. **AI 剪长片虎头蛇尾**：前 20 秒像电影，中后段偷懒变成静止听书 PPT。
2. **规则越写越厚 AI 越变傻**：把提示词硬堆成两万字后，规则自己打架、塞爆窗口，上次骂过的土味毛病下次照犯。

## 两个 1 秒自动门禁脚本
```bash
# 1. 渲染前源码层检查（单镜 <= 6.5s、真实视频密度、反黑底/亮底双框套壳垄断）
python3 beat_density_lint.py --tsx ./src/MyVideo.tsx

# 2. 渲染后像素帧差活跃度检查（前 5s 均动量 >= 11.0、全片 >= 11.5、封杀死黑空洞）
python3 motion_diff_audit.py --video ./out/preview_20s.mp4 --save-sheet ./out/sheet.jpg
```

## 一页纸审美红线本（`taste_redlines_template.md`）
直接复制并填上你最讨厌的 5 条土味毛病，每次开新片先让 AI 读这 **1 页纸**（控制 `<= 1,500` 字，定期做减法合并，绝不堆流水账）。
