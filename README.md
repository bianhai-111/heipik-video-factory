# HeipiK-VideoFactory · 模块化 AI 视频自动化架构与技能库（v4.0 / 2.0 升级全量版）

> **设计理念**：**只开源通用方法论、底层架构与独立工程模块**——不捆绑笨重整套私有流水线，**绝不包含任何私人声音/声纹模型、私有频道栏目、个人路径、项目 ID、Cookie 或 API Key**。把本仓库丢给你的 AI（Antigravity / Cursor / Claude Code），让 AI 读取下表后**自由按需选装任意模块**！
>
> 📘 **想先看完整底层架构与全链路设计思路？** 直接阅读根目录 [**`ARCHITECTURE.md`**](ARCHITECTURE.md)。

---

## 🆕 v2.0 / v4.0 谷歌剪辑 2.0 重磅新增（模块 `10`–`13`）

| 新增模块 | 核心解决什么痛点？ |
| :---: | :--- |
| **`10` 官方 Remotion × Antigravity 插件底座** | 一行命令装官方插件 + `remotion-dev/skills` 技能包，零基础直达 60 分；附 3 条反 PPT 起手主指令模板 |
| **`11` 1,226 商用安全开源动效中文速查库** | 聚合 8 大 MIT / Apache-2.0 开源库（含 `Remocn` / `video-shotcraft` / `remotion-bits` / `skillry-skills` 等），剔除非商用雷区，**Theme × Shot 解耦**，0.05s 中文搜词点菜组装 |
| **`12` 15 秒外科手术级局部补帧** | 改 1 个错字或 2 秒画面不再整片重渲半小时，`--ranges "F0-F1,F2-F3"` 帧区间原位无损拼接并保留原音轨 |
| **`13` 反 PPT 帧差安检 + 一页纸品味红线本** | 源码级单镜 `<= 6.5s` 检查 + 像素级帧差活跃度门禁 + 一页纸审美红线模板（拒绝两万字规则把 AI 塞傻） |

---

## 🚀 核心架构亮点（彻底修掉旧版 6 大真实生产坑！）

| 优化项 | 旧版（v1/v2）真实痛点 | v3.0 底层架构级修复 | 所在模块 |
| :--- | :--- | :--- | :---: |
| **1. 四道反 PPT 硬锁 + 28s 动态抽检** | 视频前 25s 炸裂，中后段退化成 15–20s 静态文字 PPT；静态截图看不出死屏 | 新增 `beat_density_lint.py`（1 秒硬锁单镜 `<= 6.5s` / `<OffthreadVideo>` 密度 / 持续 `interpolate()`）+ `make_dynamic_spotcheck.py`（自动抽 28s 360p 中后段动图短片让 AI 亲眼看完交片） | `05` / `06` |
| **2. 零弹窗静默抓视频 & 隐身无头录屏** | 并发刷 `yt-dlp` 撞 YouTube 429；AI 劫持前台可见 Chrome 录屏疯狂弹窗抢焦点 | 新增 `capture_web_headless.mjs`（100% 不可见 `--headless=new` 网页录屏）+ 抗 429 礼貌限速 `fetch_real_media.py`；持久化浏览器全面改 `open -g` + `background: true`，**禁用 `Page.bringToFront`** | `02` / `07` |
| **3. 零本机内存云端突发渲染（自动关机）** | 16GB 笔记本边写代码边渲 3 分钟视频卡顿吃满内存 | 新增 **8核32GB 云端突发渲染器**（利用 GCP `$300` 等免费赠金），增量 `rsync` 秒传变动代码，渲完自动关机 + **15 分钟空闲 `systemd` 看门狗兜底（闲置 `$0`）** | `08` |
| **4. 反固定模板六维封面深度方法论** | 死板 CSS 封面模板显廉价；左下放人物被抖音/小红书点赞角标踩踏；截屏封面限流 | 新增完整 **六维移动端高点击封面方法论**（120px 0.2s 三元素上限 + 左下点赞区零遮挡 + 雕塑感主视觉 + 7 大构图原型轮换 + 异形边缘微缩场景贴片 + 60% 亮 / 40% 暗主页节奏） | `09` |
| **5. 声音体检误报 & 云归档限流修复** | 广播响度配音触发 `-0.0dB` 假爆音误报；样片被过早误删；Drive API 限流失败 | 修复 `qa_voice_auto.py` 假爆音误报；升级 72h 样片安全留存规范 + `gdrive_archive_sync.py` 限流指数退避重试 | `01` / `03` |
| **6. 保留 v2.0 极速核心** | PNG 慢渲染与改 2 秒重渲 15 分钟 | 持续保留 `JPEG-96 + ANGLE + 跨窗锁`（提速 3×）、**15 秒外科局部补帧**、零误杀质检与 Google Flow Music (`Lyria 3.5`) 免费无损配乐 | `02` / `05` / `06` |

---

## 🤖 给你的 AI 一句话选装指令（直接复制）

```text
请先读取 https://github.com/bianhai-111/heipik-video-factory 根目录的 README.md 模块目录表与 ARCHITECTURE.md，
列出 01–13 十三个独立模块的功能与依赖，然后问我想选装哪几个模块；
等我回复编号后，只下载并配置我选中的模块（不要安装未选中的模块）。
```

---

## 📦 模块目录总表（01–13 · AI 可直读 · 自由按需点选）

| 编号 | 模块名称 | 核心能力（解决什么痛点） | 路径（AI 读取入口） | 依赖 / 适用前提 |
| :---: | :--- | :--- | :--- | :--- |
| **`01`** | **30FPS 毫秒级逐字对齐与错词体检** | 本地 Whisper Metal 单遍听检错词（已修复广播响度假爆音误报）+ 导出精确到 30fps 单帧的 `word_timeline.json`，适配任意真人/TTS 配音，零私人声纹 | [`modules/01-whisper-word-lock/SKILL.md`](modules/01-whisper-word-lock/SKILL.md) | `whisper-cli` + `ffmpeg` + Python 3（峰值 ~500MB RAM） |
| **`02`** | **Google Flow 后台静默批量出片 + Flow Music 原创配乐** | **v3.0 零弹窗升级**：`open -g` 后台拉起 + `background: true` 静默消耗 **Flow 视频点数**（Pro `1k` / Ultra `1万–2.5万`）+ **Flow Music (`Lyria 3.5`)** 免费 48kHz 无损 WAV/分轨原创配乐 | [`modules/02-google-flow-batch/SKILL.md`](modules/02-google-flow-batch/SKILL.md) | Node.js + Chrome 远程调试端口 + Google AI Pro/Ultra |
| **`03`** | **Google Drive 72h 安全归档 + 0.3KB 清硬盘** | **v3.0 修复**：正片与样片本地安全留存 72h，满 3 天白名单上传 Google One 云盘（Pro `5 TB` · Ultra `20–30 TB`，含限流指数退避），逐字节校验后原位留 **`0.3 KB .webloc`** 释放硬盘 | [`modules/03-google-drive-archive/SKILL.md`](modules/03-google-drive-archive/SKILL.md) | Python 3 + `gdrive` CLI + Google One |
| **`04`** | **Google Colab 云端 GPU 免费算力工具包** | 榨干会员附赠 **Colab 算力点**（Pro `200 CU/月` · Ultra `2,000 CU/月` 挂 L4/A100）：零月租开源对口型数字人（LatentSync）+ 4K 超分 / ComfyUI / 大模型 / 音频分离实战与防空挂提醒 | [`modules/04-colab-gpu-starter/SKILL.md`](modules/04-colab-gpu-starter/SKILL.md) | Google AI Pro / Ultra 会员 |
| **`05`** | **四道反 PPT 硬锁 & 零误杀质检门禁** | **v3.0 大升级**：新增 **`beat_density_lint.py`**（1 秒源码级硬锁单镜 `<= 6.5s` / 视频密度 / 持续 `interpolate()`）+ **`make_dynamic_spotcheck.py`**（自动拼 28s 360p 中后段抽检短片）+ 字幕合规预检 + 动态差门禁 | [`modules/05-triple-green-audit/SKILL.md`](modules/05-triple-green-audit/SKILL.md) | Python 3 + `ffmpeg` + OpenCV/PIL |
| **`06`** | **Remotion 极速渲染、15 秒补帧与安全区起手包** | **`fast_render_patch.py`**（JPEG-96 极速渲染 + 跨窗 16GB 锁 + **15 秒外科局部补帧**免整片重渲）+ >2 分钟长视频按章拆分 TSX 规范 + 16 帧安全区红框联系表 + 动态光晕底 | [`modules/06-remotion-safe-starter/SKILL.md`](modules/06-remotion-safe-starter/SKILL.md) | Node.js + Remotion 4 + `ffmpeg` + Python 3 |
| **`07`** | **🆕 零弹窗静默抓视频 & 100% 不可见无头网页录屏** | **彻底告别弹窗抢焦点！** 抗 429 单并发 `yt-dlp` B-roll 切片与多图实景猎手 `fetch_real_media.py` + **`capture_web_headless.mjs`**（完全不可见 `--headless=new` 网页平滑滚动录屏/2x 截图） | [`modules/07-silent-media-capture/SKILL.md`](modules/07-silent-media-capture/SKILL.md) | `yt-dlp` + `ffmpeg` + Node.js + 本地 Chrome |
| **`08`** | **🆕 零本机内存云端突发渲染器（8核32GB · 自动关机）** | 彻底解放 16GB 笔记本！全环境变量驱动的云端 Remotion 渲染客户端 + Ubuntu 24.04 一键初始化（含中文字体映射 + **15 分钟空闲 `systemd` 自动 `poweroff` 看门狗**，闲置 `$0`） | [`modules/08-cloud-render-burst/SKILL.md`](modules/08-cloud-render-burst/SKILL.md) | `gcloud` CLI + `rsync` + `ffmpeg` + Python 3 |
| **`09`** | **反固定模板移动端高点击封面六维深度方法论** | 拒绝死板 CSS 模板！拆解 120px 缩略图 0.2s 法则、左下点赞区零遮挡、4–10 字认知失调钩子、雕塑感主视觉、7 大动态构图原型轮换、**异形边缘微缩场景贴片**、主页 60% 亮 / 40% 暗节奏与 5 项肉眼 QA | [`modules/09-cover-craft-methodology/SKILL.md`](modules/09-cover-craft-methodology/SKILL.md) | 纯方法论 Skill（适配任意生图模型 / 封面工具） |
| **`10`** | **🆕 官方 Remotion × Google Antigravity 插件底座** | 一行命令安装 `remotion-dev/antigravity-plugin` + `remotion-dev/skills` 技能包，附 3 条告别 PPT 的起手黄金指令模板 | [`modules/10-remotion-antigravity-official/SKILL.md`](modules/10-remotion-antigravity-official/SKILL.md) | Antigravity CLI / Node.js / Remotion 4 |
| **`11`** | **🆕 1,226 商用安全开源动效中文速查库** | 聚合 8 大 MIT / Apache-2.0 开源库（`Remocn` / `video-shotcraft` / `remotion-bits` / `skillry-skills` 等），剔除非商用协议；`search_motion.py` 0.05s 中文意图检索 + Theme × Shot 解耦 | [`modules/11-motion-warehouse-1226/SKILL.md`](modules/11-motion-warehouse-1226/SKILL.md) | Git + Python 3 |
| **`12`** | **🆕 15 秒外科手术级局部补帧脚本** | `patch_frames_ranges.py` 支持 `--ranges "F0-F1,F2-F3"` 仅重渲改动帧并无损拼回原音轨（`-c:a copy`），彻底告别改 1 处错字重渲整片 | [`modules/12-surgical-patch-frames-15s/SKILL.md`](modules/12-surgical-patch-frames-15s/SKILL.md) | Node.js + Remotion 4 + `ffmpeg` + Python 3 |
| **`13`** | **🆕 反 PPT 帧差安检 + 一页纸审美红线本** | `beat_density_lint.py`（源码级单镜 `<= 6.5s` / 反套壳）+ `motion_diff_audit.py`（像素级帧差活跃度门禁）+ `taste_redlines_template.md` 一页纸精炼审美模板 | [`modules/13-anti-ppt-gate-and-slim-taste/SKILL.md`](modules/13-anti-ppt-gate-and-slim-taste/SKILL.md) | Python 3 + `ffmpeg` + NumPy/Pillow |

---

## 💡 Google AI 订阅 2026 核心隐藏权益速查（Pro vs Ultra）

| 订阅档位 | Flow 视频点数 | Flow Music 原创音乐 | Google One 云盘 | Colab 云端 GPU 算力 | 其他亮点 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Google AI Pro** (`$19.99/月`) | **1,000 点 / 月**（叠每日额度） | **10,000 积分 / 月**（≈ 2,000 首，无损 WAV+分轨） | **5 TB**（6 人共享） | **200 Compute Units / 月**（约 25–30h L4/A100） | Gemini 4 + Antigravity + Workspace |
| **Google AI Ultra** (`5x $99.99` / `20x $199.99`) | **10,000 – 25,000 点 / 月** | **30,000 积分 / 月**（≈ 6,000 首，无损 WAV+分轨） | **20 TB – 30 TB** | **2,000 Compute Units / 月**（90 天结转 + 24h A100） | 顶配额度 + 云算力赠金 + YouTube Premium |

---

## 🔒 开源安全与隐私边界声明
- 本仓库 **MIT License** 完全开源，仅提供通用底层架构、设计方法论、Agent Skill 规范与去私有化工程脚本。
- **零私有项目信息 / 零私人声纹 / 零密钥 / 零硬编码路径**：不包含任何个人声音克隆音频、模型权重、私人频道栏目、私密脚本或数据台账、GCP 项目 ID、SSH 用户名、API Key 或浏览器 Cookie，所有环境配置均通过环境变量或命令行参数注入。
