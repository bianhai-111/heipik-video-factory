# HeipiK-VideoFactory · 模块化 AI 视频自动化技能库（v2.0 极速按需选装目录）

> **设计理念**：不捆绑笨重整套工作流、**不包含任何私人声音/声纹模型、私有频道栏目、Cookie 或 API Key**。每个模块都是完全独立的 **Agent Skill + 通用本地脚本**，把本仓库丢给你的 AI（Antigravity / Cursor / Claude Code），让 AI 读取下表后**只安装你需要的那几个模块**！
>
> 致敬灵感原点：`@leaf_sanren` 百万浏览 Antigravity + Gemini 4 自动化剪辑架构思路。本库专注把 **Google AI 订阅全套隐藏权益（Antigravity + Flow 视频 + Flow Music 原创配乐 + Drive + Colab）** 与 **工业级极速工程积木（30FPS 单帧锁词 + JPEG-96 极速渲染 + 15 秒外科局部补帧 + 零空转诊断）** 拆成开箱即用的独立模块。

---

## ⚡ v2.0 极速升级亮点（彻底解决慢渲染与误报空转）
1. **3× 极速渲染 + 16GB 跨窗防爆锁**（模块 `06`）：放弃龟速 PNG 管道，全面改用 `--image-format=jpeg --jpeg-quality=96 --gl=angle --concurrency=3` + `fcntl` 跨窗口独占锁，多开 AI 窗口也不爆内存。
2. **15 秒外科手术局部补帧**（模块 `06`）：改 2 秒画面或修 1–2 帧花屏**严禁整片重渲 15 分钟**，用 `fast_render_patch.py patch` 仅重渲改动区间并帧级无损回嵌（原音轨 `-c:a copy`）。
3. **零误杀防空转质检**（模块 `05`）：大渲前 0.1 秒静态拦截字幕与合规词；渲染后按需诊断、配合 15 秒补帧，彻底告别 AI 因白闪误报陷入死循环重渲。
4. **新增 Google Flow Music（`Lyria 3.5`）免费原创配乐**（模块 `02`）：Pro 每月白送 `10,000` 积分（约 2,000 首）、Ultra `30,000` 积分（约 6,000 首），支持 48kHz 无损 WAV 与分轨无限下载，彻底告别商用 BGM 版权焦虑。
5. **100% 通用去私有化**：移除全部私有路径与硬编码栏目名，所有脚本支持环境变量与自定义分类目录，开箱即跑。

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
| **`01`** | **30FPS 毫秒级逐字对齐与错词体检** | 本地 Whisper Metal 单遍听检错词 + 导出精确到 30fps 单帧的 `word_timeline.json`，实现红章/音效死卡某一个字；**适配任意配音（真人录音 / 任意 TTS），不含任何私人声纹** | [`modules/01-whisper-word-lock/SKILL.md`](modules/01-whisper-word-lock/SKILL.md) | `whisper-cli` + `ffmpeg` + Python 3（峰值 ~500MB RAM） |
| **`02`** | **Google Flow 免费视频批量出片 + Flow Music 原创配乐** | 20MB 零轮询脚本直连持久化 Chrome 静默批量消耗 **Flow 视频点数**（Pro `1k` / Ultra `1万–2.5万`）+ **Google Flow Music (`Lyria 3.5`)** 免费无损 WAV/分轨原创 BGM 实战指南 | [`modules/02-google-flow-batch/SKILL.md`](modules/02-google-flow-batch/SKILL.md) | Node.js + Chrome 远程调试端口 + Google AI Pro/Ultra |
| **`03`** | **Google Drive 72h 自动归档 + 0.3KB 清硬盘** | 成片留本地 72h 方便多平台分发，满 3 天自动按自定义分类一键传上 Google One 云盘（Pro `5 TB` · Ultra `20–30 TB`），字节校验后清空大文件、原位留 **`0.3 KB .webloc`** 双击秒开 | [`modules/03-google-drive-archive/SKILL.md`](modules/03-google-drive-archive/SKILL.md) | Python 3 + `gdrive` CLI / rclone + Google One |
| **`04`** | **Google Colab 云端 GPU 免费算力工具包** | 榨干会员附赠 **Colab 算力点**（Pro `200 CU/月` · Ultra `2,000 CU/月` 挂 L4/A100）：含零月租开源对口型数字人（LatentSync）4 步清单 + 4K 超分 / ComfyUI / 大模型 / 音频分离实战与防空挂提醒 | [`modules/04-colab-gpu-starter/SKILL.md`](modules/04-colab-gpu-starter/SKILL.md) | Google AI Pro / Ultra 会员（含 Colab 算力） |
| **`05`** | **视频成片零空转诊断与合规预检** | 渲染前 0.1s 拦下字幕孤字换行与平台敏感词；渲染后按需诊断静态秒与孤立坏帧（定位精确帧号交模块 `06` 15 秒局修，杜绝误报死循环重渲） | [`modules/05-triple-green-audit/SKILL.md`](modules/05-triple-green-audit/SKILL.md) | Python 3 + `ffmpeg` + OpenCV/PIL |
| **`06`** | **Remotion 极速渲染、15 秒局部补帧与竖屏安全区起手包** | **`fast_render_patch.py`**（JPEG-96 极速渲染 + 跨窗 16GB 互斥锁 + 15 秒外科补帧免整片重渲）+ 16 帧安全区红框联系表 + 动态光晕防模板背景 `StudioAmbientBackdrop.tsx` | [`modules/06-remotion-safe-starter/SKILL.md`](modules/06-remotion-safe-starter/SKILL.md) | Node.js + Remotion 4 + `ffmpeg` + Python 3 |

---

## 💡 Google AI 订阅 2026 核心隐藏权益速查（Pro vs Ultra）

| 订阅档位 | Flow 视频点数 | Flow Music 原创音乐 | Google One 云盘 | Colab 云端 GPU 算力 | 其他亮点 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Google AI Pro** (`$19.99/月`) | **1,000 点 / 月**（叠每日额度） | **10,000 积分 / 月**（≈ 2,000 首，无损 WAV+分轨） | **5 TB**（6 人共享） | **200 Compute Units / 月**（约 25–30h L4/A100） | Gemini 4 + Antigravity + Workspace |
| **Google AI Ultra** (`5x $99.99` / `20x $199.99`) | **10,000 – 25,000 点 / 月** | **30,000 积分 / 月**（≈ 6,000 首，无损 WAV+分轨） | **20 TB – 30 TB** | **2,000 Compute Units / 月**（90 天结转 + 24h A100） | 顶配额度 + API 赠金 + YouTube Premium |

---

## 🔒 开源安全与隐私边界声明
- 本仓库 **MIT License** 完全开源，仅提供通用工程脚本、Agent Skill 规范与模块化起手代码。
- **零私人声纹 / 零私有栏目 / 零密钥 / 零绑定**：不包含任何个人声音克隆音频、模型权重、私人频道栏目配置、API Key 或浏览器 Cookie，所有路径均通过环境变量或命令行参数注入。
