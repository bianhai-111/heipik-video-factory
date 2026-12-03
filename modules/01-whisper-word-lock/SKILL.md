---
name: whisper-word-lock
description: 30FPS 毫秒级逐字对齐与错词自检模块（适配任意配音/真人录音，零个人声纹绑定）。单遍 Metal Whisper 推理同时产出错词审计报告与精确到单帧的 word_timeline.json。
---

# 模块 01：30FPS 毫秒级逐字对齐与错词体检

## 适用场景
- 你已经用任意方式拿到了配音 WAV/MP3（**真人麦克风录音 / Gemini TTS / ElevenLabs / 开源本地 TTS 均可**），想让 Remotion 字幕、弹窗、音效死卡到吐出某一个字的精确 30fps 单帧上。
- 16GB Apple Silicon 内存友好：峰值仅占 `~500 MB` RAM，跑完立即释放。

## 核心文件
- `scripts/qa_voice_auto.py`：自动跑 `whisper-cli -ojf` 输出字级时间戳、比对文案相似度并生成 `word_timeline.json`。

## 四层导演气口配音心法（通用 · 适配任意配音）
无论你使用哪款配音引擎或自己录音，避免“机器匀速读稿”的 4 条核心纪律：
1. **底色人设**：先定说话状态（自然日常分享 / 清醒锐评），拒绝播音腔。
2. **场景情绪**：按段落区分真诚干货与反转冲击，不从头到尾一个平调。
3. **呼吸气口（最关键）**：用短句切分 + 不对称停顿（紧凑连击 `90–140ms` / 转折留白 `240–340ms`），制造真实换气与轻重起伏。
4. **细节禁忌**：拒绝字字均匀、拒绝机械重音、避免一整段 80 字无呼吸平推。

## 快速用法
```bash
# 1. 对配音目录跑单遍 Whisper 自检并生成 word_timeline.json
python3 scripts/qa_voice_auto.py --audio-dir ./audio --script ./script_av.json

# 2. 反查任意爆词的精确 30fps 帧号（用于锁定动效与音效落点）
python3 scripts/qa_voice_auto.py --lookup ./audio/word_timeline.json --keyword "砸下去"
```
