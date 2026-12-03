# HeipiK-VideoFactory · 模块化 AI 视频自动化技能库（按需选装目录）

> **设计理念**：不捆绑整套笨重工作流、**不包含任何私人声音/声纹模型文件**。每个模块都是完全独立的 **Agent Skill + 本地脚本**，把本仓库丢给你的 AI（Antigravity / Cursor / Claude Code），让 AI 读取下表后**只安装你需要的那几个模块**！
>
> 致敬灵感原点：`@leaf_sanren` 百万浏览 Antigravity + Gemini 4 自动化剪辑架构思路。本库专注把 **Google AI 订阅权益（Antigravity + Flow + Drive + Colab）** 与 **工业级工程细节（30FPS 单帧锁词 + 三重防翻车审计）** 拆成开箱即用的独立积木。

---

## 🤖 给你的 AI 一句话选装指令（直接复制）

```text
请先读取 https://github.com/bianhai-111/heipik-video-factory 根目录的 README.md 模块目录表，
列出 01–06 六个独立模块的功能与依赖，然后问我想选装哪几个模块；
等我回复编号后，只下载并配置我选中的模块（不要安装未选中的模块）。
```

---

## 📦 模块目录总表（AI 可直读 · 自由按需点选）

| 编号 | 模块名称 | 核心能力（解决什么痛点） | 路径（AI 读取入口） | 依赖 / 适用前提 |
| :---: | :--- | :--- | :--- | :--- |
| **`01`** | **30FPS 毫秒级逐字对齐与错词体检** | 本地 Whisper Metal 单遍听检错词 + 导出精确到 30fps 单帧的 `word_timeline.json`，实现红章/音效死卡某一个字；**适配任意配音来源（真人录音 / 任意 TTS），不含任何个人声纹** | [`modules/01-whisper-word-lock/SKILL.md`](modules/01-whisper-word-lock/SKILL.md) | `whisper-cli` + `ffmpeg` + Python 3（峰值仅 ~500MB RAM） |
| **`02`** | **Google Flow 网页端免费点数批量出片** | 20MB 零轮询本地脚本直连持久化 Chrome，静默批量消耗 Google AI 订阅自带的 **Flow 免费视频点数**（Pro `1,000 点/月` · Ultra `10,000–25,000 点/月`） | [`modules/02-google-flow-batch/SKILL.md`](modules/02-google-flow-batch/SKILL.md) | Node.js + Chrome 远程调试端口 + Google AI Pro/Ultra |
| **`03`** | **Google Drive 72h 自动归档清硬盘** | 成片桌面留 72h 方便多平台分发，满 3 天自动按栏目一键传上 Google One 云盘（Pro `5 TB` · Ultra `20–30 TB`），校验无误后清空本地大文件、仅留 **`0.3 KB .webloc`** 双击秒开 | [`modules/03-google-drive-archive/SKILL.md`](modules/03-google-drive-archive/SKILL.md) | Python 3 + `gdrive` CLI / rclone + Google One |
| **`04`** | **Google Colab 云端 GPU 免费算力工具包** | 榨干 Google AI 订阅附赠的 **Colab 算力点**（Pro `200 CU/月` · Ultra `2,000 CU/月` 挂载 L4/A100）：含零月租开源对口型数字人（LatentSync）4 步清单 + 4K 超分 / ComfyUI / 大模型 / 音频分离实战与自动防空挂提醒 | [`modules/04-colab-gpu-starter/SKILL.md`](modules/04-colab-gpu-starter/SKILL.md) | Google AI Pro / Ultra 会员（含 Colab 算力） |
| **`05`** | **视频成片三重工业级代码审计门禁** | 渲染完自动串跑 **高动态审计**（防 PPT 听书）+ **零花屏审计**（防 GPU 撕裂/黑闪）+ **反固定模板审计**（防平台判重）+ 字幕宽度与合规校验 | [`modules/05-triple-green-audit/SKILL.md`](modules/05-triple-green-audit/SKILL.md) | Python 3 + `ffmpeg` + OpenCV/PIL |
| **`06`** | **Remotion 竖屏安全区与动态背景起手模板** | 9:16 竖屏防按钮遮挡安全区规范 + 高级光晕流动画布组件 `StudioAmbientBackdrop.tsx` + 16 帧联系表一键预检工具 | [`modules/06-remotion-safe-starter/SKILL.md`](modules/06-remotion-safe-starter/SKILL.md) | Node.js + Remotion 4 |

---

## 💡 Google AI 订阅 2026 核心隐藏权益速查（Pro vs Ultra）

| 订阅档位 | Flow 视频点数 | Google One 云盘 | Colab 云端 GPU 算力 | 其他亮点 |
| :--- | :--- | :--- | :--- | :--- |
| **Google AI Pro** (`$19.99/月`) | **1,000 点 / 月**（叠加每日免费额度） | **5 TB**（6 人共享） | **200 Compute Units / 月**（约 25–30h L4/A100） | Gemini 4 + Antigravity + Workspace |
| **Google AI Ultra** (`5x $99.99` / `20x $199.99`) | **10,000 – 25,000 点 / 月** | **20 TB – 30 TB** | **2,000 Compute Units / 月**（90 天结转 + 24h 后台运行 A100） | 5x/20x 顶配额度 + API 赠金 + YouTube Premium |

---

## 🔒 开源安全与隐私边界声明
- 本仓库 **MIT License** 完全开源，仅提供通用工程脚本、Agent Skill 规范与模块化起手代码。
- **零私人声纹 / 零密钥 / 零绑定**：不包含任何个人声音克隆音频、模型权重、API Key、Cookie 或私有频道商业配置，请使用你自己的声音或任意合法 TTS 引擎接入模块 `01`。
