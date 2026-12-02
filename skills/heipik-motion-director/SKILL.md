---
name: heipik-motion-director
description: 黑皮K 6.0-Apex 全自动毫秒卡点原创动效导演 Skill（配合 motion-director Agent、StudioOrderKit.tsx 5.5、ShotDnaRemix.tsx 6.0 与 12 积木 EpisodeEngine.tsx）。落实反低质模板、反 1:1 抄袭四维原创镜头重组（10 大高星开源基因库 × 黑皮K 6 色系/3 色网点 IP 贴纸 × 纯 2D Canvas 伪 3D `<15MB` RAM）、word_timeline.json 毫秒关键词锁帧、Stage 1.5 A/B 轨视觉编排表与 Stage 2 亲眼看完整 preview_20s.mp4 动态自审门禁，100% 全自动零手工 UI。详参 `references/visual_motion_spec.md` 与 `references/shot_dna_library.md`。
---

# 黑皮K 6.0-Apex 全自动毫秒卡点原创动效导演（heipik-motion-director）

Motion Engine 目录：`${HEIPIK_STUDIO_ROOT:-./heipik-studio}/motion-engine/`
5.5 核心视觉组件库：[StudioOrderKit.tsx](file://${HEIPIK_STUDIO_ROOT:-./heipik-studio}/motion-engine/src/lib/StudioOrderKit.tsx)
6.0 原创四维镜头重组套件：[ShotDnaRemix.tsx](file://${HEIPIK_STUDIO_ROOT:-./heipik-studio}/motion-engine/src/blocks/ShotDnaRemix.tsx)（`getKeywordFrame` / `HeipikHalftoneAside` / `KeywordImpactStamp` / `Canvas2DPseudo3DOrb` / `DiagonalVersusClash` / `ChapterNumberFlash` / `KineticMarkerSweep`）
6.0 同源单工程 12 积木引擎：[EpisodeEngine.tsx](file://${HEIPIK_STUDIO_ROOT:-./heipik-studio}/motion-engine/src/blocks/EpisodeEngine.tsx)（**Preview 20s 与 Full 必须共用 1 份 Composition**，支持 `spec.wordTimeline` + `triggerKeyword` 自动毫秒卡点！4 大新增 6.0 原创混搭积木：`halftone_aside` / `diagonal_vs` / `chapter_flash` / `pseudo3d_canvas`，定制特效走 `kind: 'custom'`！）
详细规范与 10 大开源基因混搭词典：按需查阅 `../../references/visual_motion_spec.md` 与 `../../references/shot_dna_library.md`
一键原子命令：
- 预检（静态合规+安全区联系表）：`python3 ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/produce_episode.py check --comp <CompId> --tsx <Comp.tsx> --out-dir <dir> --frames "<csv>" --title "<标题>"`
- 样片/成片交付（PNG+ANGLE渲染+三重审计+Stage 2 亲眼看片自审门禁+双封面+桌面归档）：`python3 ${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/produce_episode.py ship --comp <CompId> --out <out.mp4> [--preview-20s] [--desktop-dir "<桌面目录>"]`
- **Stage 2 强制动态自审铁律**：`--preview-20s` 落盘后、交主理人前，**必须用 `read_file` 完整观看 `preview_20s.mp4`** 查卡顿/关键词卡点漂移/运镜僵硬/音画节奏！
像素级动效技法库：[animation-recipes.md](file://${HEIPIK_STUDIO_ROOT:-./heipik-studio}/tools/remotion-clone-video/references/animation-recipes.md)
传统构图词典：[motion_recipes.md](./references/motion_recipes.md)

## 0. 5.5 最高视觉宪法：100% 正中轴零左偏 × 6 套多色系破局 × 4 画幅 A/B 赛马！
*(基于 40 位短视频顶流实测与主理人已批 6 套高定视觉效果图固化！)*
1. **彻底废除 `-68px` 左偏 (`left: 48, right: 184`)，死锁 `X = 50% (540px)` 正中轴对称**：
   - `9:16` 竖屏上半区与主视觉容器一律对称 **`left: 44, right: 44`**（宽 `992px`，居中 `540px`）；
   - 下半区主字幕一律使用 **`<V55CenteredSubtitle>`**（对称收窄 **`left: 150, right: 150` + `bottom: 522px` + 单行 `5–8` 字**，既 100% 居中不偏左，又严格 `< 904px` 零遮挡抖音右侧图标栏！）；
   - 默认隐藏顶部 `24–27px` 小字面包屑与底部 `22px` 来源小字，**单帧文字层 `<= 2 层`**，前 2.5s 只留 **1 个视觉主角 + 1 组正中巨字**！
2. **6 套独立多色系视觉引擎 × 四画幅 (`9:16 / 4:3 / 16:9 / 1:1`) A/B 赛马**：
   - 调用 `StudioOrderKit.tsx` 5.5 的 `V55_STYLE_PRESETS` / `V55_ASPECT_SPECS` / `SERIES_AB_DEFAULTS` 与 6 大动态组件：
     - `V55StageBackdrop`（6 套全动态背景，彻底告别全黑沉闷）
     - `V55LuminousGlassFrame`（风格 A 发光柔白光晕 / 风格 F 高透雾灰蓝微光 → 系列 03 主打）
     - `V55TornPaperCard`（风格 B 克劳德暖白棕双层锯齿撕纸 + 美纹纸胶带 + 核验印章 → 系列 01 主打）
     - `V55RetroPopWindow`（风格 C 复古潮玩波普 OS 窗 + 酸橙绿贴纸 → 系列 02 主打）
     - `V55BroadsheetClipping`（风格 D 复古华尔街报刊双层撕页 + 荧光笔 + 机密红签 → 系列 04 亮版，与风格 E `E_obsidian_gold` 电影通透暗金新居中版做亮暗 A/B 对决！）
     - `V55CenteredSubtitle` & `V55SavePill`（全自动适配 6 套风格与 4 种画幅！）
3. **开头 0–5 秒 HD 高能暴击 & 严禁低像素拉伸**：
   - **分辨率防线**：严禁把 `< 720p` 低分辨率小动图/小截图用 `objectFit: 'cover'` 放大 4–5 倍铺满竖屏；
   - **前 5 秒 3 档动态升级**：原生 `>= 1280×720` HD 实机戏院窗或动态矩阵，每 `1.5–1.8s` 视觉递进一次，绝不静止发呆！
3. **v5.7 反「固定画框/低质模板」× 效果第一积极混剪 Google Flow 电影镜头 × 全片零「听书式伪动态」铁律**：
   - **反低质模板红线（严防抖音判「批量流水线/粗制滥造」！）**：严禁全片套同一个尺寸和坐标的纸框/卡片框！任意外框版式连续停留 `<= 6 秒`、全片累计占比 `<= 25%`；**真实动态视频（官方 HD 实机 + Chrome 真实网页录屏 + Google Flow 网页端免费额度生成的 9:16 电影级 B-roll/隐喻转场）必须占全片时长 `>= 65%`**，且优先破框满屏 / 全宽戏院窗展示；每 `3.5–5.5 秒` 必须有一次**整屏级色彩/景别/构图大换景**（邮票大小看 16 帧联系表，相邻格绝不撞版式！）。
   - **绝不偷懒省步骤、效果第一**：绝不允许为省 Token/省事跳过电影级 B-roll、真网页实录或自制交互动效；有官方高清视频必用 `<Loop>` / `SafeLoopVideo` 零冻帧循环 + 推拉微距运镜；无官方实机视频时，必用 **Google Flow 电影空镜 + Chrome 真网页录屏 + Remotion 自制强相关性动效** 组合拳（实时打字、鼠标操作、激光扫描、3D 翻转账单等），严禁长段口播配一张静止截图或微晃卡片！
   - **0 闪屏 / 0 花屏 GPU 免疫红线**：严禁在大尺寸动效容器上使用 `<feTurbulence>` + `mixBlendMode: 'multiply'` 或 `filter: drop-shadow` 叠加复杂 `clipPath`；渲染命令强制加 **`--image-format=png --gl=angle --concurrency=4`**，成片必须通过 `motion_diff_audit.py` + `glitch_frame_audit.py` 双重审计，确认 0 空白闪帧、0 跳帧花屏！
4. **单主角呼吸感、活人锐评旁批、连续转场与极简 3.5–5 秒零废话收尾**：
   - 封杀「画面大字 = 底部字幕」一字不差复读与 `¥ ---,---` 空占位符；
   - 必须使用 `<OrderTransitionSeries>` 或 `CardMorphBox` 保持连续空间转场，封杀 0 帧 PPT 硬切与廉价 `Math.sin` 乱抖；
   - **黑皮K 活人锐评旁批**：每 `25–35s` 配合口播冷幽默吐槽同步轻弹 `1.2s` `EditorialAside` 斜体旁批，强化不出镜 IP 灵魂！
   - **中段收藏轻浮条 + `3.5–5 秒` 超极简零废话收尾（全面废除求留言扣 123 与冗长总结尾！）**：中段价值爆发点仅用 `2.0–2.5s` 居中 `<V55SavePill />`；**结尾严控在 `3.5–5 秒`（`<= 28 字` 一句话：“先点赞收藏防找不到，点个关注，下期继续分享更多XXX！”）**，一屏亮清项目清单后干脆截断，死守高完播率！

## 1. 构图节奏与实机展示铁律
很多 3 分钟中视频让人看腻，不是动效不够，而是**反复套用同一套构图（顶字 + 中间抠图/三张卡片 + 底字幕）**！

### 硬性构图轮换审计（写代码前必须自查！）
- **严禁连续两个场景使用相同构图骨架**（例如刚用完「人物抠图 + 名称条」，下一镜必须切换为「满屏完整新闻现场大片」「刑侦关系网白板」「地图航线推镜」或「3D 剪报荧光笔」）。
- **任何单一组件模板在全片最多出现 2–3 次**：
  - `CutoutParallaxPortrait`（抠图人物）：**降频克制！** 全片最多 2–3 次，且每次换不同姿势/不同照片/不同入场位置（左半身 / 右半身 / 双人对峙），绝不每次都放居中胸像！
  - `StackedCards`（垂直堆叠 3 张信息卡）：全片最多 2 次（例如 1 次 Roadmap + 1 次总结，其余列表必须改用 **全屏单点快切**、**关系网连线** 或 **横向时间轴推镜**！）。
- **整张实景大片优先（>= 60%）**：新增并高频使用 `FullBleedDocPhoto`（完整未抠图高清现场照/新闻原图全屏慢推 + 局部聚焦圈选/极简左下角纪实标注），让观众像看 BBC / Netflix 商业纪录片一样自然沉浸，而不是看一张张贴纸卡片！
- **人物照片零高频复读**：同一个核心人物在不同场景必须切换不同状态的照片（高光演讲图 / 严肃承压图 / 采访侧拍图 / 现场全景图），同一张图全片复用绝不超过 2 次！
- **横屏游戏/桌面软件实机「中央完整无裁切戏院窗」铁律（3.4 核心修复！）**：
  - 凡展示 **PC/Steam 独立游戏实机玩法、画风、UI**（合集 02 必守！）或 **完整横屏软件操作台**，若源视频是 `16:9` 横屏，**严禁一直用 `objectFit: 'cover'` 放大 3 倍把左右 70% 画面裁掉**（观众只看十分之一局部根本看不懂场景与玩法！）。
  - 必须给足每款核心游戏 **`>= 6–12` 秒真实官方实机录屏**，并在竖屏**视觉正中央（`top: 380..988px`, width `100%` / `1020px`）** 使用 **`objectFit: 'contain'` 完整无裁切戏院窗** 展现 **100% 游戏全貌**，上下留白区用**同源视频 `blur(24px) brightness(0.35)` 高斯模糊流动底**自然填充，严禁卡片遮挡游戏主体！源视频为竖屏（`9:16`）则原生无裁切全屏呈现。
- **视频中段「收藏防忘」轻提示浮条（5.4 升级 — 废除求留言浮条！）**：当脚本到达 `35%–50%` 的高能干货节点时，在安全区内轻弹 `2.0–2.5s` 极简收藏提示条（如 `★ 先收藏防划走找不到 · 压轴在后面`，严禁越过右侧 `176px` 抖音按钮区、严禁画违规箭头），零打断拉高收藏率与完播率！

## 2. 3.2 高质量零返工「前置预检 + 一次成型」工作流
1. **Stage 1（强制前 20 秒样片门禁 + 废片即刻清理）**：先对前 20 秒跑秒级预检静帧 → 一次渲染 `preview_20s.mp4`，经主理人明确说“通过”后再进入全片。**若样片未通过需修改重做，落盘新版时必须立刻删除旧版 20 秒样片/测试片；待正片通过并首次安排上传发布后，必须立刻删除全部 20s/30s 样片、预检静帧与测试附属文件（调用 `gdrive_archive_queue.py cleanup-extras --dir <目录>`），无论通过与否绝不残留非正片测试文件！**
2. **渲染前必过双门禁（只花 10 秒，彻底消灭 6 分钟全片返工！）**：
   - **① 0.1 秒静态校验**：运行 `python3 pipeline/scripts/lint_subtitles.py --tsx <Comp.tsx> --title "<抖音标题>"`，拦截所有字幕孤字换行与 30 字标题超限；并核对全片 `A1–A8` 构图轮换表无连续重复。
   - **② 10 秒带安全区静帧预检**：运行 `node pipeline/scripts/preflight_stills.mjs <CompId> <OutDir> <关键帧CSV> --safe-zone`，直接生成带**抖音红框防遮挡区（顶 145px / 右 170px / 底 430px）**的 `_contact_sheet.jpg`，用 `read_file` 一次性验收完零遮挡、零露边、零错字，有局部瑕疵只重测修改的那 2 帧（2 秒）！
3. **唯一一次全片 MP4 渲染 + 动态质检**：预检全绿后再渲染全片 MP4，并跑 `motion_diff_audit.py` 确认 `AUDIT PASSED`（前 5 秒 `>= 3.0`，全片零连续静态段）。如全片渲完仍只需微调局部 3 秒，可优先用 Remotion `--frames=起始-结束` 局部重渲拼接。
