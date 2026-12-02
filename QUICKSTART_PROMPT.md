# 一键投喂 AI 搭建指南（Quickstart Prompts）

直接复制下面任意一段提示词发给 **Google Antigravity**、**Cursor** 或 **Claude Code**，AI 会自动读完本仓库架构并帮你一次性落地整套全自动视频工厂。

---

## 模式 A：完整 6 步工厂一键初始化（推荐）

```text
请先克隆或读取 https://github.com/bianhai-111/heipik-video-factory 仓库，完整阅读 README.md、ARCHITECTURE.md、AGENTS.template.md 与 skills/ 下所有 SKILL.md。

请帮我在本地目录 ~/my-video-factory 按这套架构完成初始化：
1. 根据我的频道定位【填入你的赛道，例如：AI 工具评测 / 独立开发 / 科技商业】生成定制版 AGENTS.md 与栏目规范；
2. 复制并配置 scripts/ 中的核心自动化脚本（音频单遍听检词轴、联系表、三色网点贴纸、Google Flow 静默批量出片、72h Google Drive 归档、三重质量审计）；
3. 初始化 Remotion 工程并引入 remotion-starter/ 组件；
4. 检查本机 Python3 / Node.js / ffmpeg / whisper-cli / Chrome 环境，列出缺失项并帮我一键补齐；
5. 最后跑一遍示例脚本 examples/script_av.example.json 验证全链路畅通。
```

---

## 模式 B：仅接入「30帧词轴 + 三重质检审计 + 云盘 0.3KB 归档」到现有 Remotion 项目

```text
请参考 https://github.com/bianhai-111/heipik-video-factory 的 scripts/ 与 references/audio_voice_spec.md：
把我现有的 Remotion 视频项目接入以下 4 个模块：
1. qa_voice_auto.py（Metal 单遍语音自检 + 30fps word_timeline.json 逐字帧号对齐）；
2. motion_diff_audit.py + glitch_frame_audit.py + anti_template_audit.py（渲染后自动三绿质检）；
3. run_google_flow_batch.mjs（直连本地持久化 Chrome 零轮询批量调用 Google Flow 免费额度）；
4. gdrive_archive_queue.py + gdrive_archive_sync.py（成片桌面留存 72 小时后自动传 Google Drive，本地只留 0.3KB .webloc 快捷方式）。
```
