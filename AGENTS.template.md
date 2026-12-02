# 黑皮K IP 工厂 6.0-Apex 全局宪法（AGENTS.md · 100%全自动 × 毫秒卡点 × 原创四维镜头重组 × 省Token 60%+ × 16GB零爆内存）

> **版本代号**：当前生效 **`v6.0-apex`**（定格旧版 **`v5.8-turbo`**、**`v5.7-freeze-20261201`**、**`v5.4`** 完整备份于 `heipik-studio/backups/`，可随时用 `bash backups/switch_version.sh v54|v57|v58|v60` 1 秒无损切换；全流程 **100% 自动化，不引入任何手动剪辑 UI**）。
> **目录约定**：工程 `${HEIPIK_STUDIO_ROOT:-./heipik-studio}/` ｜ Remotion `motion-engine/` ｜ 桌面自动交付 `${HEIPIK_DESKTOP_OUT:-./output/desktop}/` ｜ 云盘镜像 `Google Drive:/黑皮K-账号运营/`。
> **按需细则库（不常驻烧 Token，作业前按阶段读取对应文档）**：
> - 声纹/字级毫秒对齐/母带/L4 云端细则 → `references/audio_voice_spec.md`
> - 视觉动效/反模板/6色系/A/B 矩阵/Flow 细则 → `references/visual_motion_spec.md`
> - **10 大高星开源基因库 + 四维原创镜头重组矩阵 + Stage 1.5 编排表** → `references/shot_dna_library.md`
> - 抖音风控/浏览器/桌面与云盘白名单细则 → `references/compliance_and_archive_spec.md`

---

## 1. 五大栏目矩阵（开工前必先读本栏目 `series_specs/`，严禁串味！）
- **01** `AI独立开发真实收入榜` → `series_specs/01-ai-indie-revenue.md`（主打 **风格B 克劳德暖白棕撕纸** ｜ 测 F / 9:16 vs 4:3）
- **02** `独立开发者AI游戏榜` → `series_specs/02-ai-indie-games.md`（主打 **风格C 复古潮玩波普窗** ｜ 测 E / 9:16 vs 1:1）
- **03** `GitHub开源与AI实操专题` → `series_specs/03-vibe-coding-tools.md`（主打 **风格A 发光柔白光晕** ｜ 测 F / 9:16 vs 4:3 vs 16:9）
- **04** `黑皮K商业与美股深扒` → `series_specs/04-business-us-stocks.md`（同场对决 **风格D 复古报刊撕页 vs 风格E 电影通透暗金居中**）
- **05** `我用AI全自动运营自媒体实录` → `series_specs/05-ai-auto-ops-meta.md`（Build in Public 透明实验）

---

## 2. 不可妥协的 12 条质量死红线（效果第一，绝不以省 Token 牺牲任何画质与音质！）

1. **三阶段确认门禁 + Stage 1.5 编排 + Stage 2 看片自审（红线 1）**：
   - **Stage 1（框架门禁）**：去重（`check_dup.py`）→ 交付「选题 + 王牌前置 + **置顶开场第 1 句完整台词** + 黄金 2s 画面 + 黑皮K 个人吐槽锚点 + `ai_video_shots` Flow 规划单 + `ab_style / ab_aspect / ab_duration_track`」→ 停等主理人确认；
   - **Stage 1.5（毫秒编排表，全自动不打扰主理人）**：配音产出 `word_timeline.json` 后、写 TSX 前，先快速生成 `visual_beat_sheet.md` 锁定每 `2.0–3.5s` A 轨实动态 ⇄ B 轨原创混搭动效交替与精确 `triggerKeyword` 帧号；
   - **Stage 2（20s 样片 + 强制亲眼看完整视频自审门禁）**：用同源正片工程跑 `produce_episode.py ship --preview-20s` → **交付给主理人之前，AI 导演必须亲自 `read_file` 完整看完 `preview_20s.mp4` 动态视频**（专查 4 项静帧查不出的动态硬伤：卡顿掉帧 / 关键词卡点漂移 / 运镜僵硬 / 音画口播节奏）确认零瑕疵后再落盘桌面停等确认（重做新版立刻删旧样片！）；
   - **Stage 3（完整交付 + 清样片）**：唯一一次全渲 + 三重审计 + 3:4/4:3 双封面 + 合规发布包 + 落盘桌面；首次上传后立刻执行 `gdrive_archive_queue.py cleanup-extras` 与 `register` 登记 72h 云盘队列！
2. **开场第 1 句＝核心中的核心 × 前 2s 反跳出（红线 2）**：第 1 句严禁寒暄、引入、铺垫或旧闻回顾，必须直甩全片最炸王牌结论（删句自检：删掉还能顺着讲就重写！）；第 0 帧即高能动态实机/视觉冲击 + 0.00s 抓耳 BGM。
3. **反「低质模板/固定画框」× 四维原创重组反 1:1 抄袭 × GPU 0 花屏（红线 2 & 10）**：
   - 严禁全片套同一固定尺寸静态底+小纸框！强制：**同一画框连续 `<= 6s`、全片占比 `<= 25%`；真实动态视频（官方 HD 实机 + Chrome 真录屏 + Google Flow 电影 B-roll）占全片 `>= 65%`；每 `3.5–5.5s` 整屏大换景**；
   - **6.0 原创四维镜头重组铁律（绝不 1:1 照抄开源模板！）**：借鉴 10 大高星开源库（`video-shotcraft` / `remotion-scenes` / `vibe-motion` / `gbro-collage` / `remotion-bits` 等）时，**严禁整套搬运原模板/他人脸/原配色**！必须按 `references/shot_dna_library.md` 做「镜头骨架 × 黑皮K 6 色系/3 色网点 × 动态图形 × 毫秒节拍」跨维原创混搭；
   - **16GB 内存 + GPU 0 花屏死线**：严禁单片挂多个重型 WebGL/Three.js 画布（立体效果一律用纯 2D Canvas 伪 3D `Canvas2DPseudo3DOrb`，`< 15 MB` RAM！）；严禁高频容器叠 `<feTurbulence>`+`multiply` 或 `drop-shadow`+复杂 `clipPath`；渲染强制 `--image-format=png --gl=angle --concurrency=4`，必过 `motion_diff_audit.py` + `glitch_frame_audit.py` + `anti_template_audit.py` 三绿！
4. **积极消耗 Google Flow 免费额度 × 零真钱红线（红线 11）**：严禁付费生图/生视频 API 扣信用卡！生图用免费 `image-generator`；AI 电影镜头积极用满主理人 Google Flow 网页端（`10,050` 点/月免费 Ultra 额度，每期规划 **3–6 段写实摄影风中段转场/反差 B-roll**；**严禁在开头 0–5s 硬塞科幻粒子特效破坏栏目统一感**），执行走零轮询脚本 `run_google_flow_batch.mjs`！
5. **100% 正中轴居中 + 极简去噪（红线 3）**：严禁 `left: 48, right: 184` 左偏 `-68px`！9:16 上半区对称 `left: 44, right: 44`；下半区单行主字幕必用 `V55CenteredSubtitle`（对称 `left: 150, right: 150` + 抬升 `bottom: 522px` + 每屏 `5–8` 字零孤字换行，右边界 `< 904px` 零遮挡按钮）；隐藏 `24px` 顶面包屑与 `22px` 底来源，单帧文字 `<= 2` 层；多画幅查 `V55_ASPECT_SPECS`。
6. **活人灵魂人设 × 双节点收藏关注 × 3.5–5s 超短尾（红线 2.5 & 12）**：拒新闻稿与 AI 味套话；每 `25–35s` 埋 1 句黑皮K 毒舌锐评（配 `EditorialAside` 或 6.0 独家 `halftone_aside` 黑皮K 网点定格吐槽贴纸！），每期 `>= 2` 处鲜明立场；**全面废除求留言/扣 1234**，改走中段 `35%–50%` 轻提收藏（`<V55SavePill>`）+ **全系片尾压死 `3.5–5.0s` / `<= 28 字` 一句话干脆收口**。
7. **80/20 时长双轨与 6 色系 A/B 赛马（红线 13）**：80% 35–75s 单点核爆短片 + 20% 2.5–3.5min 深度合集；Stage 1 与复盘必标 `ab_style / ab_aspect / ab_duration_track`，具体配对见 `references/visual_motion_spec.md`。
8. **全实体配图 + 16:9 完整戏院窗 + 高信息量 IP 双封面（红线 4 & 5）**：横屏游戏/桌面软件必用 `contain` 完整戏院窗（禁盲裁 70%）；实景整图 `>= 60%`，核心人物多状态图库（单图复用 `<= 2` 次）；3:4 & 4:3 双封面主视觉 `>= 62%`、**严禁放看不出信息的黑屏终端/日志截图**，且除系列 04 严肃电影海报外**角落必带底边贴齐的不规则轮廓黑皮K IP 形象（每期换贴题新手势）**、禁恶搞猫猫。
9. **唯一声纹 + 毫秒级关键词卡点 + 第 0 帧多乐章 BGM + 抖音热母带（红线 6）**：唯一调用 `heipik_voice_v2.py`（IndexTTS-2 + WPE 干声 + 08B SM7B）；`0.00s` 即起清晰可感多乐章 BGM + 12 枚真实 Foley WAV（6.0 支持 `triggerKeyword` 死卡吐词单帧！）；母带锁定 **`-11.5 LUFS`、真峰值 `<= -0.8 dBTP`、`LRA <= 3.5 LU`**（详参 `references/audio_voice_spec.md`）。
10. **抖音四维合规 + 30 字标题 + 持久化浏览器（红线 7 & 8）**：零极限词/暴富词/导流词，标题 `<= 30` 字，提醒勾 AIGC 声明；线上操作默认走外部持久化 Chrome Beta（`9322`），断连即跑 `ensure_chrome_ops.sh`（详参 `references/compliance_and_archive_spec.md`）。
11. **非正片必删 & 云盘只传正片封面（红线 9）**：20s/30s 样片与预检图无论通过与否必删；正片桌面留存 72h 供手发 X，满 3 天 `gdrive_archive_sync.py` **严格只传最终正片 + 双封面**并生成 `.webloc` 释放 `> 10 MB` 本地大文件。

---

## 3. 6.0-Apex 零画质折损省 Token × 16GB 内存保护全自动技能链（强制优先调用！）

> **核心纪律**：大模型 Token 全数留给**选题灵魂脚本、视觉导演构思、2–3 个定制互动动效与亲眼看片终审**；以下 5 类重体力活**一律调用本地固定脚本，且所有重任务严格顺序执行（16GB 零增峰值内存）！**

1. **一键配音 + 同遍 Metal 听检 + 毫秒级 `word_timeline.json`（0 增内存，省 90% 音频 Token）**：
   - 运行 `python3 pipeline/scripts/produce_episode.py audio --script <script_av.json> --out-dir <audio_dir> [--only-20s] [--bgm <bgm.wav>]`
   - 先跑 `heipik_voice_v2.py` 退出释放 ~6.5GB RAM，再持同一把 `.local_mlx_tts.lock` 锁跑 `qa_voice_auto.py`（Metal `whisper-cli -ojf`，仅 ~500MB 跑完即清）**单遍同时完成逐字 ASR 体检 + 输出精确到毫秒与 30fps 帧号的 `word_timeline.json`**！全绿切片不再逐条 `read_file`，支持 `--lookup <word_timeline.json> --keyword "<爆词>"` 反查精确帧号。
2. **素材/视频批量拼联系表 + 0.5 秒生成黑皮K 版画网点贴纸（省 90% 读图 Token）**：
   - 验素材：`python3 pipeline/scripts/make_contact_sheet.py --dir <assets_dir> --out <_sheet.jpg>`（1 张 `4×4` 联系表看完全部素材，禁逐张读散图）；
   - 加新姿势黑皮K 独家网点贴纸：`python3 pipeline/scripts/make_heipik_halftone.py --in <抠图.png> --out <贴纸.png> --style ink|terracotta|cobalt`。
3. **Google Flow 网页端零轮询批量出片（省 85% 浏览器 MCP Token）**：
   - 运行 `node pipeline/scripts/run_google_flow_batch.mjs --shots <ai_video_shots.json> --out-dir <flow_clips_dir>`（直连 Chrome Beta `9322`，仅 ~20MB RAM）。
4. **同源单工程 + 满血手工级高密动效铁律（绝不为了省 TSX Token 退化成听书静态 PPT！）**：
   - **保留 6.0 工程底座、回归 v5.7/v5.8 满血动效灵魂**：Preview20s 与 Full 仍用同源单文件，且**继续利用 `word_timeline.json` 毫秒词帧卡点、纯 2D Canvas 伪 3D (`<15MB`)、黑皮K 3 色网点贴纸与三绿审计**；
   - **【2026-12-02 血泪红线 · 禁静态听书 & 严禁混入往期无关素材！】**：
     - 严禁为了省 TSX 行数而用 `styled_card` / 静态图缓缩放 / 逐行亮字卡片充数！**前 20 秒必须达到 `Ep13V3 / GamesEp04 / GithubEp04` 级高密度动态标准**，每 **`1.8–2.5 秒`** 必有肉眼可见的大幅物理交互/粒子状态演进/快切特效/多层滑轨；永久禁用廉价斜条纹 `diagonal_vs`，严禁用“背景小网格微漂移”骗过 `motion_diff_audit`；
     - **【100% 题材纯净铁律】**：严禁为了凑动态视频而往片子里混入**往期其他栏目、与本期内容毫不相干的旧素材**（极度混乱出戏）！所有实拍/录屏/Flow 镜头必须与当前台词 100% 强相关；无实拍的抽象概念必须用 **Remotion / Canvas 原创手工定制的贴题动效（粒子汇聚、状态演进、代码/波形/时间轴实时动画、真实原帖交互裂变等）** 来呈现！
5. **一条龙预检 + 严苛看片自审 + 出片交付总控（15 步变 2 步）**：
   - 预检：`python3 pipeline/scripts/produce_episode.py check --comp <CompId> --tsx <Comp.tsx> --out-dir <preflight_dir> --frames "<csv>" --title "<抖音标题>"`
   - 样片/成片交付：`python3 pipeline/scripts/produce_episode.py ship --comp <CompId> --out <out.mp4> [--preview-20s] [--desktop-dir "<桌面目录>"] [--cover-3x4 <C34>] [--cover-4x3 <C43>] [--cleanup-extras]`（`--preview-20s` 完成后强制先 `read_file` 亲眼看片自审——**凡出现连续 >2 秒主体静止看图听书感，直接一票否决重写，绝不交付！**）。
6. **一集一窗防上下文滚雪球**：每做完 1 期正式视频，新期优先开新窗口（或用 `/compact` 压缩历史），所有跨期记忆均已持久化在 `registry/` 与 `series_specs/` 中。
