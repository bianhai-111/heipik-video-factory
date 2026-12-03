---
name: google-flow-batch
description: 榨干 Google AI Pro/Ultra 订阅自带的免费视频与音乐权益：Google Flow 网页端零轮询批量出电影空镜（20MB 极低内存直连 Chrome）+ Google Flow Music (Lyria 3.5) 免费无损 WAV/分轨原创配乐实战。
---

# 模块 02：Google Flow 免费视频批量出片 + Flow Music 原创无损配乐（v2.0）

## 订阅自带免费额度速查（2026 实测）
| 权益项 | Google AI Pro (`$19.99/月`) | Google AI Ultra | 核心亮点 |
| :--- | :--- | :--- | :--- |
| **Google Flow 视频（Veo 3.1）** | **1,000 点 / 月**（叠每日免费额度） | **10,000 – 25,000 点 / 月** | 零额外 API 扣费，直出 1080p/4K 电影级 B-roll |
| **Google Flow Music（Lyria 3.5）** | **10,000 积分 / 月**（≈ **2,000 首歌**） | **30,000 积分 / 月**（≈ **6,000 首歌**） | 含在订阅内免费送；支持 **48kHz 无损 WAV + 分轨无限下载**，谷歌不主张原创版权 |

---

## 一、Google Flow 网页端零轮询批量出视频
直接通过 Chrome DevTools Protocol（CDP）直连本机已登录的持久化 Chrome，内存仅 `~20 MB`，无需反复用大模型截图轮询烧 Token：
- `scripts/ensure_chrome_ops.sh`：一键启动并保活带远程调试端口（默认 `9322`）的独立 Chrome（首次请手动登录一次你的 Google 账号）。
- `scripts/run_google_flow_batch.mjs`：读取 `ai_video_shots.json`，批量提交提示词并静默下载视频到本地。

```bash
# 1. 启动/检查持久化 Chrome 调试端口
bash scripts/ensure_chrome_ops.sh

# 2. 按分镜 JSON 静默批量生成并下载电影空镜
node scripts/run_google_flow_batch.mjs --shots ./ai_video_shots.example.json --out-dir ./flow_clips
```

---

## 二、Google Flow Music（`Lyria 3.5`）免费生成无版权 BGM 实战
1. 在已登录 Google 账号的 Chrome 中打开 **[flowmusic.app](https://www.flowmusic.app/)**（自动识别你的 Pro/Ultra 免费积分池）。
2. 点开右侧 **Compose** 面板，务必打开 **`Instrumental`（纯伴奏开关）**，确保零人声干扰口播。
3. 在 **Sound** 栏按目标 BPM / 调性 / 乐器结构输入英文提示词，例如励志科技短视频常用 128 BPM 纯电音模板：
   ```text
   Uplifting melodic progressive electro-house instrumental, 128 BPM, F minor, bright catchy plucky synth lead melody, sunlit acoustic guitar strums layered with euphoric festival supersaw chords, punchy four-on-the-floor kick drum, crisp claps and rolling hi-hats, clean energetic EDM bassline with light sidechain pump, studio mastered, strictly instrumental, no vocals, energetic drop starting immediately
   ```
4. 约 40 秒生成完整 ~3 分钟音轨后，点歌曲右侧 **`... → Download → WAV`** 下载 48kHz 无损立体声母带（也可点 `Split stems` 拿分轨），直接进 FFmpeg 混音，彻底告别商用 BGM 版权焦虑。
