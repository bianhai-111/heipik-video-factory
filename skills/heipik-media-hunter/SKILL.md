---
name: heipik-media-hunter
description: 黑皮K 6.0-Apex 真实素材猎手、黑皮K 版画贴纸与 SM7B 毫秒级声纹制片 Skill。落实 HD 官方动态实机与全实体素材红线，并强制启用 6.0 零折损省 Token 全自动工具链：`produce_episode.py audio`（IndexTTS-2 SM7B 08B -> 释放内存 -> 互斥锁 Whisper Metal 单遍自动听检并同步输出毫秒级 `word_timeline.json` 供关键词锁帧，0 增峰值内存！）、`make_contact_sheet.py`（4×4 编号素材/视频联系表）、`make_heipik_halftone.py`（0.5s 生成黑皮K 3 色版画网点贴纸）、`run_google_flow_batch.mjs`（Google Flow 免费额度零轮询批量出片）。详参 `references/audio_voice_spec.md`。
---

# 黑皮K 6.0-Apex 真实素材猎手与 SM7B 毫秒声纹制片（heipik-media-hunter）

## 0. 6.0-Apex 零画质折损省 Token × 16GB 内存安全固定技能（必优先使用！）
- **详细声纹/字级毫秒对齐/母带/L4参数**：按需查阅 `../../references/audio_voice_spec.md`。
- **① 语音一键合成 + 同遍超低内存自动听检 + 毫秒级 `word_timeline.json`**（替代逐条 `read_file` 听 30 条 WAV）：
  `python3 ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/produce_episode.py audio --script <script_av.json> --out-dir <audio_dir> [--only-20s] [--bgm <bgm.wav>]`
  *说明：`heipik_voice_v2.py` 退出释放 ~6.5GB 内存后，`qa_voice_auto.py` 才持同一把互斥锁启动 `whisper-cli -ojf`（单遍仅占 ~500MB，0 增峰值内存），**同一遍完成 ASR 体检 + 输出精确到毫秒与 30fps 帧号的 `word_timeline.json`**！可用 `qa_voice_auto.py --lookup <word_timeline.json> --keyword "爆词"` 毫秒反查！*
- **② 批量素材/视频抽帧拼 1 张 4×4 联系表 + 黑皮K 3 色网点 IP 贴纸生成**：
  `python3 ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/make_contact_sheet.py --dir <assets_dir> --out <sheet.jpg>`
  `python3 ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/make_heipik_halftone.py --in <cutout.png> --out <sticker.png> --style ink|terracotta|cobalt`
- **③ Google Flow 网页端零轮询批量出片**（直连 Chrome Beta `9322`，仅占 ~20MB RAM，跑完自动拼 1 张抽帧验收表）：
  `node ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/run_google_flow_batch.mjs --shots <ai_video_shots.json> --out-dir <flow_clips_dir>`

## 1. 3.1 真实素材数量与多样性红线（彻底消灭素材重复与漏图！）
1. **数量硬底线**：一支 2.5–4 分钟深度中视频，必须采办 **`>= 25–35` 份独立不重复真实素材**（平均每 5–7 秒出现全新真实素材，禁止拿 8–10 张图循环到底！）。
2. **核心人物多状态图库（Multi-State Portrait Pack）**：
   - 凡在脚本中出现 >= 2 次的核心人物（如黄仁勋、特朗普、马斯克、梁文锋），**必须至少采集 3–4 张不同场景、不同角度、不同情绪状态的真实照片**！
   - 使用新增的多图拉取命令一次抓回多张候选，肉眼筛选不同情绪状态：
     ```bash
     python3 ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/fetch_real_media.py multi-photo "Jensen Huang" -o real_assets/jensen_pack --count 6
     ```
   - 按情绪命名归档：
     - `jensen_stage_wide.jpg`（高光演讲现场完整整图）
     - `jensen_serious_press.jpg`（凝重/严肃/低头危机态整图）
     - `jensen_closeup_smile.jpg`（自信反杀特写）
     - `jensen_cutout.png`（仅在需要 2.5D 对峙时使用的透明抠图）
   - **硬禁令**：同一张人物图片在全片中严禁重复出现超过 **2 次**！
3. **配角与涉事公司全覆盖（绝不跳漏！）**：
   - 脚本提到任何次要人物（涉事高管、绯闻对象、独立董事长、检察官、CFO 等）、具体公司（如新加坡 Megaspeed、台积电、某 AI 创业公司）、具体机构/媒体/文件，**必须全部找齐对应真实图片**！
   - 采集优先级：Wikimedia Commons 高清照 → 维基百科人物词条肖像 → 公开新闻室/公司官网真实截图或官方 Logo → 对应实拍现场图（如听证会席位、新闻报道原页面截图），严禁用“纯文字黑框”敷衍略过！
4. **「整图为主（>=60%），抠图为辅（<=40%）」原则**：
   - **不要把所有人物图都裁剪成抠图胸像！** 至少 60% 的人物画面直接保留完整真实背景（现场观众、白宫讲台、会议室、记者会麦克风），让画面拥有纪录片真实的景深与临场感！
   - 仅在需要做「2.5D 视差高潮」「双人对峙」或「电影大片封面（`stroke_px=0` 无白边！）」时运行 Apple Vision 抠图：
     ```bash
     # 视频内 Vox 贴纸风（克制使用）：stroke_px=12~14
     swift ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/cutout_subject.swift in.jpg out_vox.png 12
     # 纪录片电影大片封面 / 无缝电影合成（严禁白边！）：stroke_px=0
     swift ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/cutout_subject.swift in.jpg out_clean.png 0
     ```
5. **高清动态视频与分辨率硬门禁（5.3 新增！无水印肉眼必检！）**：
   - 开场主视觉、3D 建模/软件/游戏演示必须优先采集 **`>= 1280×720`（推荐 1080p）30fps 官方高清动态实机视频**（3D 模型必须展示多视角旋转/骨骼动作/完整光影渲染漫游，绝不用单张静图敷衍！）；
   - 严禁把 `< 640px` 的低分辨率 GIF/缩略动图拉伸铺满 `1080×1920` 竖屏产生糊块（低分辨率小动图只允许进小窗/4 宫格且必须由动效端包 `<Loop>` 防冻帧）；
   - 用 `fetch_real_media.py video` 或官方演示拉取的无声 30fps 视频片段，**每段必须抽帧拼联系表 via `read_file` 肉眼查水印与片尾 Logo**，发现任何水印立即丢弃重换或精确裁切干净区间！
6. **5.7 效果第一 · 积极消耗 Google Flow 网页端免费额度（每月 10,050 Ultra 点数）× 真实网页操作录屏 × 零真钱红线**：
   - **概念图/封面底图**：**严禁调付费生图 API**，直接调用内置免费 `image-generator` 生成高清无文字杂志大片参考图；
   - **积极用满 Google Flow 网页端免费额度出 9:16 电影级 B-roll（严禁为了省步骤/省 Token 偷懒不用！）**：
     - **严禁调用付费 Gemini/Veo API 按秒扣费！**
     - 统一通过外部持久化浏览器（`chrome-devtools` MCP，`http://127.0.0.1:9322`，断连先跑 `ensure_chrome_ops.sh`）主动打开已登录的 **Google Flow 网页端（`https://flow.google.com/`，充分利用主理人 Ultra 账号每月 `10,050` 免费点数，支持 `720p` 与免费 `1080p` 高清重塑）**：
       1. 新建项目，选 **视频 + `9:16` 竖屏 + `720p` + `6–9 秒` + `x2`**；
       2. 按 Stage 1 规划的 `ai_video_shots`（推荐每期积极规划 3–6 段，覆盖开场视觉核爆与无实拍产品的商业隐喻/转场空镜！）并行批量提交，全片无文字/无字母/无水印电影级英文提示词；
       3. 下载全套 MP4（支持 1080p 免费重塑）到本地 `real_assets/flow_clips/`，转 30fps 无声 MP4 并生成每秒 1 格缩略联系表 via `read_file` 验收无畸变、精准切最炸片段无缝接入 Remotion！
   - **无官方宣传视频的软件/网站强制实录动态操作视频**：凡待拆解产品官网无现成宣传视频，必须用 Chrome 录制真实网页平滑滚动/筛选/点击交互的 `30fps` 高清录屏，绝不拿单张静态官网截图糊弄！

## 2. 5.1 底层声纹克隆（IndexTTS-2 + 08 黄金平衡版 B SM7B 磁感贴耳）、逐条听检、真实 Foley 与 `-11.5 LUFS` 抖音母带
- **彻底退役 `MOSS-TTS-Nano-100M` 与旧带混响 `ref_voice_48k.wav`！全窗口唯一配音入口（5.1 强制！）**：
  - 统一直接调用 `${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/heipik_voice_v2.py`（零外部 Python 依赖，自动按 `local MLX 40步 CFM -> 官方 FP16 GPU Space` 无缝路由，底层写死 WPE 棚录干声参考源 `assets/voice/ref_voice_studio_dry_48k.wav` + 微情绪 `emo_alpha=0.28` + `1.10x` 自然紧致语速 + `08 黄金平衡版 B` SM7B 磁感贴耳母带）：
    ```bash
    # Stage 2 前 20 秒样片门禁配音
    python3 ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/heipik_voice_v2.py \
      --script script_av.json --out-dir ./audio --only-20s

    # Stage 3 补齐后半段并输出完整 voiceover_master.wav + 30fps timeline.json
    python3 ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/heipik_voice_v2.py \
      --script script_av.json --out-dir ./audio

    # 单段重录（如微调某段咬字或切换 calm 冷静情绪）
    python3 ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/heipik_voice_v2.py \
      --script script_av.json --out-dir ./audio --regen 04_turn
    ```
  - **口语词顺口化 & 双长段法则**：凡中文口播习惯说英文简写的词（`AI`、`GitHub`、`2D`、`3D`、`Unity`、`CEO`），直接保留自然英文（`IndexTTS-2` 中英混读极准！）；单段文案保持 2–3 句连贯长段让模型自主规划呼吸重音，并在 `script_av.json` 可选配置 `"emo_preset": "energetic" | "calm" | "dramatic"` 与 `"gap_after_sec": 0.24`。每条切片必须经 `read_file` 亲耳听检！
- **彻底封杀 8-bit Python 塑料合成音效，强制使用本地真实 Foley WAV 库（5.0 硬红线！）**：
  - **严禁再用 `gen_sfx_bgm.py` 那套 `np.sin` 数学正弦波合成的电子蜂鸣音**；
  - 全部直接调用已装好的 12 枚真实工作室 Foley WAV（`${HEIPIK_STUDIO_ROOT:-./heipik-studio}/motion-engine/public/assets/foley_sfx/`，通过 `StudioOrderKit.tsx` 的 `<FoleyCue sfx="..." />` 帧级触发），并按系列匹配物理材质（01 实收用 `pageTurn/shutterModern/ding`；02 游戏用 `switchTap/mouseClick/recordScratch/animeWow`；03 开源用 `mouseClick/switchTap/whoosh`；04 商业用 `shutterOld/pageTurn/whip/dramaticBoom`；05 实录用 `mouseClick/pageTurn/whoosh`）！
- **5.3 实测拍板「第 0 帧即起 + 音乐存在感清晰 + 全片 2–3 乐章分段切换」BGM 铁律（覆盖旧 5.0 干开 1.5s 与过轻配乐！）**：
  - **第 `0.00s`（Frame 0）同步起 BGM**：除合集 02/04 确有极震撼的真实原声视频 Cold Open 外，**开口第一句话必须同步铺入有律动的 BGM**，彻底告别开头几秒“纯干念旁白”的冷清感！
  - **抬升 BGM 音乐存在感（杜绝听不见的“蚊子声”配乐！）**：说话时不再把 BGM 死压到 `<= 0.12`；推荐基础铺底 `bed_gain ≈ 0.44`、说话时柔滑侧链压至 **`~0.22–0.26`**（间隙自动抬回 `~0.44`），让观众清晰感受到紧凑律动与情绪推进，同时稳稳托住 SM7B 磁感人声不抢戏！
  - **全片 2–3 乐章分段切换（绝不单曲死循环到底！）**：根据脚本段落切换编曲、调式与 BPM（例：开场钩子 `126 BPM` 驱动暗调 → 中段实操 `128 BPM` 明快电音 → 后半段压轴 `130 BPM` 史诗未来影院感），换乐章处配合真实 Foley 过渡音自然衔接；商业片（04）严禁配人声叫喊巴西 Phonk！
  - **呼吸感与抖音高响度 SM7B 母带链（统一调用 `${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/master_douyin_audio.py`！）**：
    1. **人声 SM7B 磁感贴耳预处理（`heipik_voice_v2.py` 已内置自动执行，无需二次套 EQ！）**：如需单独重处理原始干声，调用 `python3 pipeline/scripts/master_douyin_audio.py --mode vo --profile sm7b --trim-silence --speed 1.10 --in raw.wav --out vo_sm7b.wav`（锁死 `Chest -3.8dB / Pres -14.6dB / Bril -20.3dB / Warm-Pres +10.8dB`，**严禁再叠旧版暴力削低拉高 EQ 或过重 `afftdn`**！）；
    2. **整轨精确两遍热母带**：混入第 0 帧即起、分段切换且存在感清晰的 BGM 与克制真实 Foley 音效后，执行 `python3 pipeline/scripts/master_douyin_audio.py --mode master --in premix.wav --out master.wav --target-lufs -11.5 --target-tp -0.8`（**不要加 `--pre-eq`，保持 SM7B 人声原始磁感曲线！**），确保整片实测 **`-11.5 LUFS` / `TP <= -0.8 dBTP`**，并分段抽听各乐章切点 via `read_file` 亲耳验收零破音、零盖人声！
