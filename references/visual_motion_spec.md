# 黑皮K 6.0-Apex 视觉动效、四维原创重组、6 套多色系、反模板与四画幅 A/B 规范 (`references/visual_motion_spec.md`)

> 本文件承载 `AGENTS.md` 视觉与动效完整技术细节；原创镜头混搭词典与 10 大高星开源基因库详见同目录 **`references/shot_dna_library.md`**。

## 1. 反「低质流水线/固定画框」× 反 1:1 抄袭 × 16GB 零爆内存铁律
- **反固定画框硬指标（必过 `anti_template_audit.py`）**：
  - 同一画框/纸框版式连续停留 **`<= 6 秒`**、全片累计占比 **`<= 25%`**；
  - 真实动态视频（官方 HD 实机 + Chrome 真实交互录屏 + Google Flow 电影 B-roll）占全片时长 **`>= 65%`**；
  - 每 **`3.5–5.5 秒`** 必须有一次整屏级色域/景别/构图大换景（16 帧联系表缩至邮票大小，相邻格绝不撞版式）。
- **6.0 原创四维镜头基因重组铁律（绝不照搬开源模板 + 绝不廉价掉档！）**：
  - 严禁 1:1 照搬 `video-shotcraft` / `gbro-collage-broll` / `remotion-scenes` 等任何开源仓库的原版模板、配色或人物形象；
  - **2026-12-02 审美防降级死线**：① **严禁在开头 0–5 秒用暗黑蓝 AI 生成视频或代码硬画假社媒卡片冒充原帖**（若原网页/X 贴抓取超时，必须第一时间请主理人截图，严禁造假 UI！）；② 科技/开源/实录/商业讲解栏目**永久禁用廉价斜条纹卡通 `DiagonalVersusClash` 与暗黑发光蓝框**，对比镜头一律采用 Apple Keynote 级纯净亮白对照排版；③ 优先采用**真实高燃商业成品配乐**（拒绝软绵 Python 正弦波电梯音乐）。
  - 所有非实拍镜头必须按 `references/shot_dna_library.md` 从「镜头骨架 × 黑皮K 6 色系/3 色网点 × 动态图形 × 毫秒节拍」4 维度交叉混搭，并强制绑定黑皮K 6 套配色与黑皮K 独家 3 色网点贴纸（`assets/ip_stickers/heipik_halftone_{ink,terracotta,cobalt}.png`）。
- **反伪动态 + 纯 2D Canvas 伪 3D 低内存护盾 + GPU 0 花屏**：
  - 严禁静态截图慢缩放或卡片微晃超过 3 秒；短于场景的视频必包 `SafeLoopVideo` / `<Loop>` 零冻帧；严禁 `< 720p` 低分小图暴力 `cover` 拉伸 5 倍；
  - **16GB 内存保护**：严禁在单片中同时挂多个重型 Three.js / WebGL 画布；立体/科技感动画一律用纯 2D Canvas 数学投影伪 3D（`Canvas2DPseudo3DOrb`，`< 15 MB` RAM）或轻量 CSS 3D；
  - 严禁高频重绘容器叠 `<feTurbulence>` + `mixBlendMode:'multiply'` 或 `drop-shadow` + 复杂 `clipPath`；渲染强制 `--image-format=png --gl=angle --concurrency=4`（已内置于 `produce_episode.py ship`），必过 `motion_diff_audit.py` + `glitch_frame_audit.py` + `anti_template_audit.py` 三绿！

## 2. 6.0 混合王牌工程链（v5.7/v5.8 满血手工高密动效灵魂 × v6.0 毫秒词帧/看片自审底座）
- **核心防退化红线（2026-12-02 拍板固化！）**：**绝不允许为了省 TSX 代码行数而偷懒套 `EpisodeEngine` 静态文字卡片把视频做成“听书 PPT”！**
  - **前 20 秒高燃密度铁律**：第 0 秒起就必须有**真实动态视频流/高速实机蒙太奇/多层反向物理运动**（参考 `Ep13V3Full` 上下相向疾驰视频带、`GamesEp04V2Full` 0.5s 快切蒙太奇、`GithubEp04Full` 8 图标波浪聚合 + 巨幅 1080p 真录屏），平均每 **`1.8–2.5 秒`** 必须有一次大幅主体动作或景别大换景！
  - **严禁骗审**：绝不允许靠“背景细网格缓慢平移”或“静态图缓缩放”去骗 `motion_diff_audit.py` 过关；凡单张静态图或纯文字框主体停留超过 2.5 秒，视为听书式伪动态直接否决！
  - **保留的 6.0 强力组件**：同源单文件 + `word_timeline.json` 毫秒关键词单帧锁点 + `Canvas2DPseudo3DOrb` (`<15MB` 纯 2D Canvas 伪 3D) + `HeipikHalftoneAside` (黑皮K 3 色版画网点吐槽) + Stage 2 亲眼看完完整 `preview_20s.mp4` 严苛动态自审门禁！
- **Stage 1.5 《毫秒级 A/B 轨视觉编排表》**：在 `produce_episode.py audio` 产出 `word_timeline.json` 后、写 TSX 前，先快速列 `visual_beat_sheet.md` 锁定每 `1.8–2.5s` 强动态节奏与精确 `triggerKeyword` 帧号！
- **Preview20s 与 Full 100% 同源单文件**：全片写 1 份高质量定制 Composition，Stage 2 直接运行 `produce_episode.py ship --comp <FullComp> --preview-20s`（自动 `--frames=0-600`），**并用 `read_file` 亲眼看完完整 `preview_20s.mp4`**，严查“是否像听书/卡顿/卡点漂移/审美掉档”，零瑕疵后再交付主理人！

## 3. 100% 正中轴零左偏安全区与字号死线
- **严禁再写 `left: 48, right: 184`（左偏 `-68px` 病根）！**
- `9:16` 竖屏 (`1080×1920`)：
  - 顶部安全线 `top >= 152px`；上半主视觉区 (`y=152..740px`) 对称 **`left: 44, right: 44`**（居中 `540px`）；
  - 下半单行主字幕（必用 `V55CenteredSubtitle`）：对称 **`left: 150, right: 150` + `bottom: 522px`（`Y ≈ 72%`）+ 每屏 `5–8` 字零孤字换行**（右边界 `< 904px` 零遮挡抖音右侧按钮）；
  - 默认隐藏顶部 `24px` 面包屑与底部 `22px` 蚂蚁字来源；开场前 2.5s 只留 **1 个视觉主角 + `<= 2` 层文字**（大标题 `110–160px`，正文下限 `>= 38px`）。
- 多画幅 (`4:3` `1920×1440` / `16:9` `1920×1080` / `1:1` `1080×1080`) 统一查 `V55_ASPECT_SPECS`。

## 4. 6 套多色系视觉引擎（`StudioOrderKit.tsx`）× 4 主力系列 A/B 赛马表
| 系列 | 主打风格 (`V55StyleId`) | 对照组 | 画幅 A/B | 时长 A/B（80/20 双轨） |
|---|---|---|---|---|
| **01 独立开发实收** | `B_claude_oat_paper`（暖白棕双层撕纸） | `F_soft_frost_aura` | `9:16` vs `4:3` | 45–65s 单黑马 vs 2.5m 3款 |
| **02 独立AI游戏榜** | `C_retro_pop_os`（复古潮玩波普窗） | `E_obsidian_gold` | `9:16` vs `1:1` | 38–55s 单神游 vs 2.5m 3款 |
| **03 GitHub开源专题** | `A_luminous_glow`（发光柔白光晕） | `F_soft_frost_aura` | `9:16` vs `4:3` vs `16:9` | 35–55s 单神器 vs 3m 4合1 |
| **04 商业美股深扒** | `D_vintage_broadsheet`（复古报刊撕页） | `E_obsidian_gold`（通透暗金居中） | `9:16` 兼测 `16:9` | 55–75s 快反转 vs 3m 深度 |

## 5. Google Flow 网页端免费额度自动化 & 全实体素材与双封面纪律
- **积极用满免费 Ultra 额度（10,050 点/月，严禁付费生图/生视频 API！）**：Stage 1 写死 `ai_video_shots.json`（每期规划 **3–6 段写实摄影风中段转场/反差 B-roll**；**严禁在开头 0–5 秒硬塞科幻粒子 AI 炫技片**），Stage 2 一键运行 **`node pipeline/scripts/run_google_flow_batch.mjs --shots ai_video_shots.json --out-dir ./flow_clips`** 全自动生成下载并拼联系表。
- **素材与人物纪律**：实景整图 `>= 60%`，抠图 `<= 40%`；核心人物备 3–4 张不同状态真照（单张全片复用 `<= 2` 次）；3 分钟片备齐 `>= 25–35` 份独立真实素材；用 `make_contact_sheet.py` 拼联系表后 **1 张图看完全部素材**！
- **双封面死线**：分别输出 3:4 (`1080×1440`) & 4:3 (`1440×1080`)，正经高级禁恶搞猫猫，主视觉 `>= 62%`、禁放黑屏终端/代码日志图；除系列 04 严肃电影海报外角落必带底边贴齐的不规则轮廓黑皮K IP 形象（每期换新手势）。
