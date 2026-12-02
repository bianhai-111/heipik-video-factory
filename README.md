# HeipiK Video Factory (黑皮K全自动视频工厂 · 6.0-Apex)

> **100% Automated AI Video Editing & Operations Architecture for Short-Form Creators (Douyin / YouTube Shorts / X / TikTok)**
> Built on **Google Antigravity + Gemini 4 + Remotion + Local TTS/Whisper + Google Flow + Google Drive** — engineered for **16GB Apple Silicon Macs**, zero extra API burn, 30fps word-level millisecond sync, and industrial triple-green quality gates.

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Stack: Antigravity + Remotion](https://img.shields.io/badge/Stack-Antigravity%20%2B%20Remotion-blueviolet)]()
[![RAM Safe: 16GB](https://img.shields.io/badge/RAM%20Safe-16GB%20Unified-brightgreen)]()

---

## 🙌 Inspiration & Credit

This open-source framework was inspired by [@leaf_sanren](https://x.com/leaf_sanren)'s brilliant viral workflow on **Antigravity + Gemini 4 automated video editing** (native multimodal video understanding + code-driven timelines + multi-cursor agent editing).

Building respectfully on top of that foundation, **HeipiK Video Factory** pushes daily commercial creator operations even further — squeezing every drop out of an existing **Google AI Ultra / Pro subscription** (zero extra third-party video API costs), adding **30fps single-frame word locking**, **anti-template bespoke motion graphics**, **triple-green automated quality audits**, and **72h Google Drive auto-archiving** down to a `0.3 KB` `.webloc` shortcut.

---

## ⚡ One-Shot Setup (直接丢给你的 AI 一键搭建！)

You don't have to manually configure anything. Copy the prompt below and send it straight to **Antigravity**, **Claude Code**, or **Cursor**:

```text
请读取这个开源项目仓库：https://github.com/bianhai-111/heipik-video-factory
先完整阅读 README.md、ARCHITECTURE.md、AGENTS.template.md 和 skills/ 目录。
然后帮我在本地按这套 6.0 架构初始化属于我自己的全自动视频工厂目录：
1. 生成我专属的全局规则 AGENTS.md 和栏目规范；
2. 配置 scripts/ 下的音频质检词轴、联系表、网点贴纸、Flow 免费批量出片、云盘归档与三重审计脚本；
3. 初始化 Remotion 动效底座并接入 remotion-starter/；
4. 完成后给我一份精简的启动自检清单（标注哪些可选本地依赖需要安装）。
```

For advanced customization prompts (custom voice, custom brand palette, custom cloud folder), see [`QUICKSTART_PROMPT.md`](./QUICKSTART_PROMPT.md).

---

## 🏗️ Core Architecture (6-Step Full-Auto Pipeline)

```mermaid
flowchart LR
  A["1. Topic Radar & Dedup<br/>(check_dup.py)"] --> B["2. Live-Soul Script<br/>(script_av.json)"]
  B --> C["3. Local Voice + Single-Pass Whisper<br/>(30fps word_timeline.json · 16GB Mutex)"]
  C --> D["4. Free Google Flow B-Roll<br/>(10,050 Ultra Credits · Zero Polling)"]
  D --> E["5. Topic-Pure Remotion Motion<br/>(PNG + ANGLE + 2D Canvas Pseudo-3D)"]
  E --> F["6. Triple-Green Audits + AI Eye-Watch<br/>(Motion / Glitch / Anti-Template)"]
  F --> G["7. 72h Desktop -> Google Drive<br/>(Auto-Archive to 0.3KB .webloc)"]
```

---

## ✨ 5 Key Engineering Upgrades

| # | Module | What It Solves | Included Script / Component |
|---|---|---|---|
| **01** | **Single-Frame 30fps Word Lock & 16GB RAM Mutex** | Synthesizes studio voice locally, releases ~6.5GB RAM via `.local_mlx_tts.lock`, then runs Metal `whisper-cli -ojf` in a single pass to catch mispronunciations AND emit millisecond/frame-exact `word_timeline.json`. | [`scripts/produce_episode.py`](./scripts/produce_episode.py), [`scripts/qa_voice_auto.py`](./scripts/qa_voice_auto.py) |
| **02** | **Anti-Template Bespoke Motion & `<15MB` Pseudo-3D** | Eliminates boring "audiobook PPT" static cards; provides 10 open-source Shot DNA remix blueprints, pure 2D Canvas `<15MB` RAM pseudo-3D rings, and 0.5s 3-color Risograph halftone IP stickers. | [`remotion-starter/StudioOrderKit.tsx`](./remotion-starter/StudioOrderKit.tsx), [`remotion-starter/ShotDnaRemix.tsx`](./remotion-starter/ShotDnaRemix.tsx), [`scripts/make_heipik_halftone.py`](./scripts/make_heipik_halftone.py) |
| **03** | **Zero-Extra-Cost Google Flow Batch Runner** | Connects via local CDP (`~20MB` RAM) to your logged-in Chrome profile to silently batch-generate cinematic B-roll using your monthly Google Ultra **10,050 free credits** with zero polling token waste. | [`scripts/run_google_flow_batch.mjs`](./scripts/run_google_flow_batch.mjs), [`scripts/ensure_chrome_ops.sh`](./scripts/ensure_chrome_ops.sh) |
| **04** | **72h Google Drive Auto-Archive (`0.3 KB` Shortcut)** | Keeps finished videos on Desktop for 72h for multi-platform publishing, then auto-uploads final videos + covers to categorized Google Drive folders, verifies size/hash, deletes large local MP4s, and leaves a clickable **`0.3 KB` `.webloc`** shortcut. | [`scripts/gdrive_archive_queue.py`](./scripts/gdrive_archive_queue.py), [`scripts/gdrive_archive_sync.py`](./scripts/gdrive_archive_sync.py) |
| **05** | **Triple-Green Audits + Stage 2 AI Eye-Watch Gate** | Automated Python audits verify high motion density (`motion_diff_audit.py`), zero GPU flash/tile glitches (`glitch_frame_audit.py`), anti-template variety (`anti_template_audit.py`), and subtitle/compliance linting (`lint_subtitles.py`), followed by mandatory AI video eye-watch on the 20s preview before full render. | [`scripts/motion_diff_audit.py`](./scripts/motion_diff_audit.py), [`scripts/glitch_frame_audit.py`](./scripts/glitch_frame_audit.py), [`scripts/anti_template_audit.py`](./scripts/anti_template_audit.py), [`scripts/lint_subtitles.py`](./scripts/lint_subtitles.py) |

---

## 📂 Repository Structure

```text
heipik-video-factory/
├── README.md                        # Overview & 1-shot AI bootstrap prompt
├── QUICKSTART_PROMPT.md             # Copy-paste prompts for Antigravity / Cursor / Claude Code
├── ARCHITECTURE.md                  # Deep-dive engineering blueprint & stage gates
├── AGENTS.template.md               # Global AI director constitution template
├── skills/                          # 6 modular agent skills (Radar -> Retro)
│   ├── heipik-radar/SKILL.md
│   ├── heipik-script/SKILL.md
│   ├── heipik-media-hunter/SKILL.md
│   ├── heipik-motion-director/SKILL.md
│   ├── heipik-visual-cover/SKILL.md
│   └── heipik-growth-retro/SKILL.md
├── references/                      # On-demand specs (loaded per stage to save 60%+ tokens)
│   ├── audio_voice_spec.md
│   ├── visual_motion_spec.md
│   ├── shot_dna_library.md
│   └── compliance_and_archive_spec.md
├── scripts/                         # Production-tested Python & Node.js CLI toolchain
├── remotion-starter/                # Reusable Remotion kinetic & subtitle primitives
└── examples/
    └── script_av.example.json       # Sample episode AV script with trigger keywords
```

---

## 🔒 Privacy & Configuration

All personal paths, account IDs, voice weights, browser cookies, and cloud folder IDs have been completely removed. Set your own paths via environment variables:

```bash
export HEIPIK_STUDIO_ROOT="$HOME/heipik-studio"
export HEIPIK_DESKTOP_OUT="$HOME/Desktop/VideoOps"
export CHROME_OPS_PROFILE="$HOME/.chrome-ops-profile"
```

---

## 📄 License

MIT License — free to study, remix, and build your own automated creator studio. Attribution appreciated!
