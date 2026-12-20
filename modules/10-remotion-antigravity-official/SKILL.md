---
name: remotion-antigravity-official
description: 官方 Google Antigravity × Remotion 插件与 Agent Skills 一键底座配置（0 → 60 分）+ 告别 PPT 的起手主指令规范。
---

# 模块 10：官方 Remotion × Google Antigravity 插件底座

## 解决什么问题？
以前让 AI 写 Remotion 代码剪视频，需要自己手写大量文档教它如何创建 Composition、写弹性动画、处理字幕高亮与音频避让。现在 **Remotion 官方已直接推出 Antigravity 插件与 Agent Skills**：装上官方底座，零基础即可直接站上 **60 分及格线**。

## 一键安装
```bash
bash install_official_remotion.sh
```
核心两条官方命令：
1. 安装 Antigravity 官方插件：
   ```bash
   agy plugin install https://github.com/remotion-dev/antigravity-plugin
   agy plugin list
   ```
2. 给 Remotion 项目挂载官方技能包（`remotion-dev/skills`）：
   ```bash
   npx create-video@latest --skills
   # 已有项目直接跑：
   npx remotion skills add
   ```

## 起手防 PPT 黄金指令模板（直接丢给 AI）
```text
不要凭空口嗨“加炫酷特效”。请严格按以下 3 条硬约束编写 Remotion 竖屏视频（1080x1920 @ 30fps）：
1. 【节奏死锁】单镜头 <= 6 秒；先读取 word_timeline.json，把关键重音字锁死到转场/弹窗/音效的精确 30fps 单帧上。
2. 【真画面打底】真实录屏、实机演示或产品画面 >= 65%（网页类用 objectFit: 'contain' 完整无裁切），动效库组件仅做 3D 景深、高亮聚焦与丝滑转场包装，严禁死黑底横条套壳。
3. 【先验样片】先只渲染前 20 秒预览样片确认画风、字幕居中和动量，确认过关再渲染全片；局部修错字优先使用模块 12 的帧区间补帧脚本。
```

## 配合哪些模块直接冲 95 分？
- 模块 `11`：1,226 个免费可商用开源动效速查库（让 AI 按台词点菜组装，不再自己瞎写土味特效）
- 模块 `12`：15 秒外科手术级局部补帧（改 1 个错字不重渲整片）
- 模块 `13`：反 PPT 帧差活跃度安检 + 一页纸剪辑品味红线本
