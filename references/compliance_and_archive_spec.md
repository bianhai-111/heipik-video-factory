# 黑皮K 5.8 平台风控合规、持久化浏览器与云盘归档规范 (`references/compliance_and_archive_spec.md`)

> 本文件承载原 `AGENTS.md` 红线 1 / 7 / 8 / 9 完整执行细则（由 `heipik-growth-retro` / `heipik-radar` 按需读取，零规则遗失）。

## 1. 抖音 & 抖音精选四维联合风控合规（标题 / 封面OCR / 字幕OCR / 口播ASR 零触雷）
1. **禁用极限词**：严禁 `最`（最火/最强/最好/最新/最赚钱/最炸裂/最离谱）、`第一/全网第一/唯一/顶级/极致/天花板/遥遥领先/100%/绝对/颠覆` → 替换为 `近期刷屏 / 高人气 / 热门黑马 / 榜首 / 表现亮眼 / 口碑出众 / 近期新上线`。
2. **禁用暴富诱导词**：严禁 `狂赚/暴富/躺赚/稳赚/赚大钱/财富自由/被动收入/零成本月入/内幕消息/荐股/杀疯` → 替换为带真实出处的客观商业事实词（`公开营收 / 首周流水 / 独立研发自发行 / 极低起步成本`）。
3. **禁用站外导流与诱导关注**：严禁 `微信/VX/加我/私信领/赚米/外部URL` 与 `求关注/一键三连/不关注不给看`；置顶首评仅写英文原名 / `owner/repo` 与公开平台名。
4. **标题与声明**：抖音标题硬限 **`<= 30 字`**（推荐 `<= 28 字`），作品简介独立 `<= 1000 字` + 5 话题；提醒勾选「AI 辅助创作声明」；写完必跑 `lint_subtitles.py --title ... --compliance ...` 确认 `[PASS]`。

## 2. 外部持久化发布浏览器（`chrome-devtools` MCP）
- 全平台线上发布、抓数与 Google Flow 网页操作**默认走外部持久化 Chrome Beta**（`http://127.0.0.1:9322`，账号目录 `chrome-ops-profile`，归属 `launchd PID 1` 不随 Antigravity 关闭），**严禁回退无登录态内置 `browser` subagent**；
- 断连第一时间执行 `${HEIPIK_STUDIO_ROOT:-./heipik-studio}/pipeline/scripts/ensure_chrome_ops.sh` 自愈。

## 3. 五大栏目目录 1:1 镜像与桌面/Google 云盘归档闭环
- **桌面总目录**：`${HEIPIK_DESKTOP_OUT:-./output/desktop}/` ｜ **云盘总目录**：`Google Drive:/黑皮K-账号运营/`
  - `01-AI独立开发真实收入榜`（工程 `series/01-ai-indie-revenue/`）
  - `02-独立开发者AI游戏榜`（工程 `series/02-ai-indie-games/`）
  - `03-GitHub开源与AI实操专题`（工程 `series/03-fun-ai-apps/`）
  - `04-黑皮K商业与美股深扒`（工程 `series/04-ai-news-stocks/`）
  - `05-AI全自动运营实录`（工程 `series/05-ai-auto-ops/`）
- **非正片测试/样片无论通过与否一律必删**：
  - 未通过重做时立刻删旧版样片；
  - 正片通过并首次上传抖音后，立刻执行 `gdrive_archive_queue.py cleanup-extras --dir "<桌面期数绝对路径>"` + `gdrive_archive_queue.py register --series <01..05> --episode "<期数>" --dir "<桌面期数绝对路径>"`（自动清理残留样片并写入 `registry/cloud_archive_queue.json`，设置 72h 留存期供手发 X `@BIANHAI123`）。
- **满 72h 自动上云白名单（`gdrive_archive_sync.py`）**：
  - **严格只上传「最终正片 `.mp4/.mov` + 正式双封面 3:4 & 4:3」**，严禁上传 `.md/.txt/.srt`/样片/预检图！
  - 远端文件名 + 字节数 100% 核验通过后，回写 `mark-uploaded`，生成 `打开Google云盘完整原片.webloc`（`0.3 KB`），仅将已核验上云且 `> 10 MB` 的大视频移入废纸篓释放本地硬盘空间。
- **台账更新**：每完成一期必回写 `registry/used_apps.json` 与 `registry/published_registry.md`。
