# 黑皮K 6.0 原创四维镜头基因重组库与高星开源词典 (`references/shot_dna_library.md`)

> **核心原则（反 1:1 抄袭 + 反低质模板 + 100% 全自动 + 16GB 零爆内存）**：
> 1. **绝不直接照搬任何开源仓库的原版模板、配色、字体或他人的形象贴纸**（不抄 Gbro 的脸与芥末黄，不抄 Ink Press 原版英文排版）；
> 2. 所有高星开源仓库仅作为**原子级镜头基因（Shot DNA）词典**——开工时按「**四维原创镜头组合矩阵**」跨库抽取基因，强制注入**黑皮K 6 套多色系（`V55_STYLE_PRESETS`）** + **黑皮K 独家 3 色版画网点形象（`heipik_halftone_*.png`）** + **`word_timeline.json` 毫秒级关键词帧号**，重组出 **100% 黑皮K 原创签名视觉**！

---

## 1. 严选 10 大高星开源动效基因库（本地已藏 + 外部词典）

| # | 开源项目 | 热度/定位 | 本地路径 / 状态 | 黑皮K 提取的原子基因（严禁整套照抄！） |
|---|---|---|---|---|
| 1 | **`Vincentwei1021/video-shotcraft`** | 23k+ ★ Remotion 镜头配方圣经 | `tools/shot_dna_sources/video-shotcraft/` (**已本地存档**) | 124 张镜头卡语义结构：`OdometerDigitRoll`、`LineBoil`、`RisoBeatPump`、`DutchRollToLevel`、`DollyZoomReal`、`LineUnfoldPanel`、`PopBurstConfirm`、`FlashCut` |
| 2 | **`lifeprompt-team/remotion-scenes`** | 220 个 AE 级 Remotion 场景源码 | `tools/shot_dna_sources/remotion-scenes/` (**已本地存档 · 220 份 TSX**) | 16 大类现成动效算法：`CinematicAnimations`、`DataAnimations`、`LiquidAnimations`、`RollerAnimations`、`UIAnimations`、`TransitionAnimations`、`TextAnimations` |
| 3 | **`heygen-com/hyperframes`** | 声明式视频编排框架 | `tools/ref_skills/hyperframes/` (**已本地存档**) | 声明式分镜时间线规划、宏观场景切换呼吸节奏 |
| 4 | **`remotion-dev/skills`** | Remotion 官方最佳工程实践 | `tools/ref_skills/skills/` (**已本地存档**) | 零闪屏帧确定性、`spring()` 物理曲线、`OffthreadVideo`/`<Loop>` 零冻帧铁律 |
| 5 | **`hypit` & `remotion-motion-replica`** | 爆款微动效与节奏复刻库 | `tools/ref_skills/hypit/` & `remotion-motion-replica/` (**已本地存档**) | 爆款微弹跳时序、镜头切点密度与视觉留白节奏 |
| 6 | **`pyang5166/gbro-collage-broll`** | 高星拼贴 B-Roll 病毒风 | DNA 已抽离入 `make_heipik_halftone.py` & `ShotDnaRemix.tsx` | 双色 Risograph 报纸网点颗粒 + `8–10fps` 定格手抖感（*已 100% 替换为黑皮K 自己 3 色网点 IP 贴纸，绝不抄原作者配色与人脸！*） |
| 7 | **`vibe-motion/skills`** | 2k+ ★ AI 轻量化动效技能 | DNA 已抽离入 `Canvas2DPseudo3DOrb` | **纯 2D Canvas 数学投影伪 3D 技法**（`< 15 MB` RAM 实现立体旋转棱镜/星环，16 GB Mac 零爆内存核心护盾！） |
| 8 | **`av/remotion-bits`** | 高星可组合 Remotion 动效原子 | 外部词典参考 | `StaggeredMotion` 逐词错峰入场、`GradientTransition` 平滑色域切景、阶梯式空间推进 |
| 9 | **`ali-abassi/remotion-templates`** | 爆款科技/SaaS 短片模板库 | 外部词典参考 | Bento 网格信息拆解、高密度产品功能爆点卡点结构 |
| 10 | **`motion-canvas/motion-canvas`** | 18k+ ★ 极客代码级原理动画 | 外部词典参考 | 技术架构信号流连线、向量节点展开、数据因果高亮路径（适合系列 03 开源原理 & 系列 04 商业股权穿透） |

---

## 2. 黑皮K 6.0「四维原创镜头组合矩阵」（1,470+ 种独家混搭，绝不撞脸！）

每设计一个非实拍动效镜头，导演必须从以下 **4 个正交维度各抽 1 个基因交叉重组**，**禁止把同一来源的 4 个维度捆在一起抄原版**：

| 维度 | 原子基因选项（每镜挑 1 项交叉混搭） |
|---|---|
| **D1 · 镜头与空间骨架 (6)** | `C1` 100% 破框满屏实机/Flow ｜ `C2` 16:9 完整无裁切戏院窗 ｜ `C3` 45° 斜切对峙分屏 VS ｜ `C4` 黑皮K 网点拼贴吐槽屏 ｜ `C5` 满屏纪实大片推镜/微倾回正 ｜ `C6` 0.8s 全屏反色巨型章节闪屏 |
| **D2 · 黑皮K 材质皮肤 (7)** | `S1` A 柔白冰蓝光晕 ｜ `S2` B 克劳德暖白棕双层撕纸 ｜ `S3` C 复古波普 OS 窗 ｜ `S4` D 华尔街古董报刊 ｜ `S5` E 电影通透暗金 ｜ `S6` F 雾灰蓝高透微光 ｜ `S7` 黑皮K 独家 3 色 Risograph 版画网点（墨黑/赤陶橙/钴蓝） |
| **D3 · 动态图形器官 (7)** | `G1` `HeipikHalftoneAside`（黑皮K 10fps 定格吐槽） ｜ `G2` `KeywordImpactStamp`（关键词砸屏红章+微震） ｜ `G3` `Canvas2DPseudo3DOrb`（纯 2D Canvas 低内存伪 3D 棱镜） ｜ `G4` `KineticMarkerSweep`（斜角荧光笔扫词） ｜ `G5` `CleanNumberRoll` + `RoughCircle`（滚动大数+手绘圈） ｜ `G6` 股权/架构信号流连线 ｜ `G7` 真 1080p 产品录屏 / Google Flow 电影 B-roll |
| **D4 · 毫秒级节拍引擎 (5)** | `B1` `word_timeline.json` 吐词毫秒级命中（精确到 30fps 单帧！） ｜ `B2` `10fps` 复古胶片定格抖动 ｜ `B3` 弹簧超调 + 屏幕反冲微震 ｜ `B4` `0.25s` 静音骤停反差拍 ｜ `B5` 连续空间 Morph/Slide 运镜 |

> **组合空间**：`6 × 7 × 7 × 5 = 1,470` 种 100% 属于黑皮K 的原创视觉镜头！

### 已内置即用的 4 个 6.0 原创混搭积木（`EpisodeEngine.tsx` 12 积木 + `ShotDnaRemix.tsx`）
1. **`kind: 'halftone_aside'`**（`C4 × S7 × G1/G2 × B1/B2`）：黑皮K 独家双色网点形象贴纸（`assets/ip_stickers/heipik_halftone_{ink,terracotta,cobalt}.png`，按 6 色系自动配色！）以 `10fps` 定格呼吸晃动 + 粗黑吐槽气泡 + `triggerKeyword` 毫秒级命中时重重砸下 `KeywordImpactStamp` 弹簧印章！
   - *需加新姿势网点贴纸时*：运行 `python3 pipeline/scripts/make_heipik_halftone.py --in <抠图.png> --out <输出.png> --style ink|terracotta|cobalt`（零大模型 Token，0.5 秒生成！）。
2. **`kind: 'diagonal_vs'`**（`C3 × S1..S6 × G2 × B1/B3`）：45° 斜切上下撞色对峙分屏（自动继承当前系列 `V55_STYLE_PRESETS` 主色，绝不抄他人模板色！）+ `triggerKeyword` 命中瞬间居中弹出 `VS` 弹簧碰撞徽章！
3. **`kind: 'chapter_flash'`**（`C6 × S1..S6 × G5 × B3`）：`0.7–0.9s` 全屏反色巨型章节数字快闪（`01 / 02 / 03`）—— 专治中视频节奏疲软、强制拉高 `anti_template_audit.py` 整屏大换景得分！
4. **`kind: 'pseudo3d_canvas'`**（`C1 × S1..S6 × G3 × B5`）：纯 2D Canvas 数学透视投影旋转立体棱镜 + 轨道数据星环（内存 `< 15 MB`），用于解释 AI 架构/算力/资金流核心概念，彻底杜绝 WebGL 内存爆炸！

---

## 3. 16GB Mac 内存保护视觉铁律（纯 2D Canvas 伪 3D 法则）
- **严禁**在一个 Remotion Composition 中挂多个重型 Three.js / WebGL 画布（无头 Chrome `--concurrency=4` 会瞬间吃穿 16 GB 统一内存并诱发 GPU 掉块花屏！）；
- **所有 3D 质感一律优先用「纯 2D `<canvas>` 3D 旋转矩阵投影 (`Canvas2DPseudo3DOrb`)」或「CSS `perspective` + `rotateX/Y` 硬件层」实现**，单节点内存 `< 15 MB` 且 100% 兼容 `--image-format=png --gl=angle --concurrency=4`！

---

## 4. Stage 1.5 《毫秒级 A/B 轨视觉编排表》规范（先定节拍再写 TSX！）

在 `produce_episode.py audio` 产出 `word_timeline.json` 之后、正式写 Composition `.tsx` 之前，动效导演必须先快速列出一张 **A/B 轨交替视觉编排表**（写进项目目录 `visual_beat_sheet.md`），强制满足 3 条硬标准：
1. **A/B 轨高密交替**：**A 轨（真实动态视频：官方 HD 实机 / Chrome 录屏 / Google Flow 电影 B-roll，总占比 `>= 65%`）** 与 **B 轨（四维原创混搭动效：`halftone_aside` / `diagonal_vs` / `kinetic_data` / `chapter_flash` / `pseudo3d_canvas` / `custom`，总占比 `<= 35%`）** 每 **`2.0–3.5 秒`** 交替换景，相邻两镜绝不撞同类构图！
2. **关键词毫秒级锁帧**：每 `5–8 秒` 至少指定 1 个 `triggerKeyword`（经 `qa_voice_auto.py --lookup word_timeline.json --keyword "..."` 或 `EpisodeEngine` 自动解析为精确 `30fps` 帧号），把重音 Foley、印章砸屏、荧光笔扫词或 VS 徽章死卡在黑皮K **吐出那个字眼的瞬间**！
3. **单表模板（精简 10 行写完不烧 Token）**：
   ```markdown
   | 镜号 | 起止帧 (秒) | 轨道 | 积木 / 四维基因 | 素材源 / 关键词卡点 (`triggerKeyword`) | Foley 音效 |
   |---|---|---|---|---|---|
   | S01 | 0–105 (0.0–3.5s) | A 轨 | `full_video` (C1×G7) | `flow_hook.mp4` ｜ 爆词 `"362万"` (f=48) | `dramaticBoom` |
   | S02 | 105–180 (3.5–6.0s) | B 轨 | `diagonal_vs` (C3×S2×B1) | 20人团队 VS 1人AI ｜ `triggerKeyword="1个人"` (f=134) | `whip` |
   | S03 | 180–285 (6.0–9.5s) | A 轨 | `theater_16x9` (C2×G7) | `product_demo_1080p.mp4` (SafeLoopVideo) | `mouseClick` |
   | S04 | 285–360 (9.5–12.0s) | B 轨 | `halftone_aside` (C4×S7×G1×B1) | 黑皮K 赤陶橙网点吐槽 ｜ `triggerKeyword="别被割韭菜"` (f=312) | `shutterModern` |
   ```
