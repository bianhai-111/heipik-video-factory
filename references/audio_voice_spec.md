# 黑皮K 6.0-Apex 音频、声纹、字级毫秒时间戳与云端/本地低内存规范 (`references/audio_voice_spec.md`)

> 本文件承载 `AGENTS.md` 音频与毫秒级卡点完整技术细节（由 `heipik-media-hunter` 按需读取，零规则遗失）。

## 1. 唯一声纹方案（彻底退役 `MOSS-TTS-Nano-100M` 与旧带混响 `ref_voice_48k.wav`）
- 统一入口：`${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/heipik_voice_v2.py`
- 推荐使用 6.0 原子命令：`python3 pipeline/scripts/produce_episode.py audio --script <script_av.json> --out-dir <audio_dir> [--only-20s] [--bgm <bgm.wav>]`
- **底层锁定参数（`08 黄金平衡版 B` 对标何同学 / Fireship）**：
  1. 棚录干声参考源：`${HEIPIK_STUDIO_ROOT:-./heipik-studio}/assets/voice/ref_voice_studio_dry_48k.wav`（本地预编译 `heipik_sm7b_dry_v2.npz`）；
  2. 合成引擎：`IndexTTS-2 (fp16)` + 双长段微情绪 `emo_alpha=0.28`（默认 `energetic`：`happy:0.64,surprised:0.36`；商业沉稳段 `calm`；掀桌子反转 `dramatic`）+ 语速 `1.10x`（绝不盲拉 `1.15–1.24x`）；本地 M5 MLX `40 步 CFM`（1 GB Metal 缓存封顶 + 7.5 GB 上限 + `fcntl` 排队锁）自动兜底；
  3. SM7B 人声链（`master_douyin_audio.py --mode vo --profile sm7b` 自动执行）：`48kHz` + `72Hz` 低切 + `145Hz +3.6dB` + `370Hz -1.2dB` + `1.1kHz -1.8dB / 3.1kHz -2.6dB / 6.8kHz -1.4dB` + 柔 `aexciter (7.5–16.5kHz)` + `deesser` + `2.1:1` 压缩（实测锁定 `Chest -3.8 / Pres -14.6 / Bril -20.3 / Warm-Pres +10.8 dB`；**严禁叠加旧 `220Hz -2dB + 2.8kHz +3.2dB` 或重度 `afftdn`**）。

## 2. 6.0 同遍 Metal 自动听检 + 字级毫秒时间戳 `word_timeline.json`（0 增峰值内存，省 90% 音频 Token！）
- 入口：`python3 pipeline/scripts/qa_voice_auto.py --script <script_av.json> --audio-dir <audio_dir>`（已集成进 `produce_episode.py audio`，自动输出 `<audio_dir>/word_timeline.json`）。
- **16GB 内存保护机制**：与 `heipik_voice_v2.py` 共享同一把 `.local_mlx_tts.lock` 互斥锁，仅在 IndexTTS-2 进程完全退出释放 ~6.5 GB RAM 之后，启动 C++ Metal 原生 `whisper-cli -ojf` + `ggml-small-q5_1.bin`（190 MB 量化模型，单遍峰值仅 ~500 MB，跑完即清），**同一遍推理同时产出「ASR 错词体检 + 每个词的毫秒/30fps 帧号时间戳」**，额外内存占用 **0 MB**！
- **关键词精确反查 CLI**（供 Stage 1.5 视觉编排表与 `EpisodeEngine` 校验）：
  `python3 pipeline/scripts/qa_voice_auto.py --lookup <audio_dir>/word_timeline.json --keyword "免费开源"`
- **听检分工**：自动做中英混合逐字 ASR 比对 + FFmpeg 削波/过轻/内部静音/语速体检；**全绿切片不再逐条 `read_file` 耗 Token**，大模型仅亲耳 `read_file` 复听：① 标红异常句（如有）；② 最终合轨前 20 秒成音检查情绪与节奏。

## 3. 第 0 帧抓耳多乐章 BGM + 毫秒卡点真实 Foley + 抖音热母带
- **真曲库 BGM 铁律（严禁薄弱 Python/NumPy 合成单薄伴奏！）**：优先选用真实录音室纯伴奏/抓耳律动成品曲（如本地曲库 `series/02-ai-indie-games/ep04-v55-test/bgm_raw/` 的 `05_nevada_inst.wav` 等 48kHz 纯伴奏曲，或按栏目气质匹配新真曲），**严禁再用脚本纯波形合成薄弱、像没配乐一样的背景音**；
- **0.00s（Frame 0）直接进标志性 Drop / 抓耳主旋律**（仅合集 02/04 有震撼原声 Cold Open 时延后）：BGM 先经 `highpass=85Hz` + `1.8kHz -2.8dB`（避让人声主频段）+ `-14.0 LUFS` 预归一化，再做广播级清晰存在感闪避（开场前 `0.25s` Drop 冲刺 `0.62`，人声说话期保持清晰可感 `0.34–0.36` 绝不压到听不见，气口回升 `0.55`），并在中后段高潮处丝滑切入第二段 Drop/副歌；商业片严禁人声叫喊巴西 Phonk；
- **真实 Foley（6.0 毫秒锁词！）**：彻底退役 `gen_sfx_bgm.py` 8-bit 塑料蜂鸣，统一用 `motion-engine/public/assets/foley_sfx/*.wav` 12 枚真实音效（`<FoleyCue />`）；在 `EpisodeEngine` 中直接写 `triggerKeyword: "爆词"`，音效自动精准落在吐词那一帧！
- **整轨热母带**（`master_douyin_audio.py --mode master`，不传 `--pre-eq`）：`70–75Hz` 低切，最终锁定 **`-11.5 LUFS`（`-11.0 ~ -12.0`）、真峰值 `<= -0.8 dBTP`、动态范围 `LRA <= 3.5 LU`**。

## 4. Cloud Run NVIDIA L4 云端配音四重安全阀
- 仅消耗新客 `\$300` / 月度 `\$40` 赠金；配置锁定 `min-instances=0`、`max-instances=2`、`concurrency=4`、`--no-gpu-zonal-redundancy`、64 位私有 Bearer Token + `\$30` 预算预警；镜像与 7 GB 权重桶已就绪于 `us-central1`，配额放行后执行 `cloud-voice-server/deploy_l4.sh --deploy-only` 15 秒上线。
