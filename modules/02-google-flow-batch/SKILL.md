---
name: google-flow-batch
description: Google Flow 网页端免费视频点数零轮询批量生成脚本（20MB 极低内存直连持久化 Chrome，Pro 1,000 点/月与 Ultra 10,000–25,000 点/月通用）。
---

# 模块 02：Google Flow 网页端免费点数批量出片

## 适用场景
- 已经开通 **Google AI Pro（1,000 点/月）** 或 **Google AI Ultra（10,000–25,000 点/月）**，希望用零额外 API 费用静默批量生成电影级 B-roll 空镜。
- 直接通过 Chrome DevTools Protocol（CDP）连接你本机已登录的持久化 Chrome，内存仅 `~20 MB`，无需反复用大模型视觉轮询烧 Token。

## 核心文件
- `scripts/ensure_chrome_ops.sh`：一键启动并保活带远程调试端口（默认 `9322`）的独立 Chrome 窗口（请手动登录一次你的 Google 账号）。
- `scripts/run_google_flow_batch.mjs`：读取 `ai_video_shots.json`，批量提交提示词并自动下载生成的视频到本地。

## 快速用法
```bash
# 1. 启动/检查持久化 Chrome 调试端口
bash scripts/ensure_chrome_ops.sh

# 2. 按分镜 JSON 静默批量生成并下载空镜
node scripts/run_google_flow_batch.mjs --shots ./ai_video_shots.example.json --out-dir ./flow_clips
```
