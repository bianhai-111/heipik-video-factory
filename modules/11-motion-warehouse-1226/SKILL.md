---
name: motion-warehouse-1226
description: 1,226 个商用安全（MIT / Apache-2.0）Remotion 动效大仓库构建与 0.05s 中文意图检索工具。让 AI 剪视频前按台词“点菜组装”，彻底告别廉价 PPT。
---

# 模块 11：1,226 个商用安全开源动效中文速查库

## 核心思想：Theme × Shot 解耦，禁止 AI 盲写特效
大模型写代码很强，但让它凭空发明审美动效，十有八九会憋出“黑底白字硬平移”的 PPT。本模块把全网 **8 大免费可商用 MIT / Apache-2.0 开源 Remotion 动效库** 统一拉到本地并建索引，**动效结构与配色皮肤彻底解耦**，AI 写画面前 **0.05 秒零 Token 搜词抽组件**，换套配色就是全新画风，绝不撞脸。

## 收录的 8 大商用安全开源源
| 仓库 | 协议 | 亮点定位 |
| :--- | :-: | :--- |
| `Remocn/remocn` | MIT | 视频动效界的 `shadcn/ui`，800+ 电影级字效/3D/Shader/转场 |
| `lifeprompt-team/remotion-scenes` | MIT | 200+ 完整 Remotion TSX 动效场景（数据/流体/粒子/UI） |
| `av/remotion-bits` | MIT | 56+ 可组合积木（打字机、终端、对话气泡、数字滚屏） |
| `yihui-dev/skillry-skills` | MIT | 56 套开源 Motion Skill + 解耦配色主题 |
| `Vincentwei1021/video-shotcraft` | Apache-2.0 | 电影运镜公式（推进/拉远/景深变焦/数字滚盘） |
| `iart-ai/motion-skills` | MIT | 动态信息图、图表动画与口播 B-roll 设计规范 |
| `iart-ai/motion-design-skills` | MIT | 节拍卡点、色彩动效、运镜构图与动效美术指导 |
| `haidrrrry/claude-remotion-skill` | MIT | 广播级 Remotion 动效模式与防呆板曲线规范 |

> **合规排雷**：已刻意剔除采用非商用许可协议（`PolyForm Noncommercial`）的开源仓，避免商业账号版权隐患。

## 一键同步与 0.05s 中文检索
```bash
# 1. 拉取/更新全部开源动效库并自动重建本地 catalog.json 索引
bash sync_sources.sh

# 2. 查看全库统计（来源 + 8 大口播意图品类）
python3 search_motion.py --stats

# 3. 中文意图秒搜（支持：排行榜 / 对比 / 分屏 / 转场 / 运镜 / 打字机 / 聊天 / 终端 / 3D / 荧光笔）
python3 search_motion.py --query "3D"
python3 search_motion.py --query "对比" --limit 10

# 4. 每期防撞脸抽卡：随机抽 6 个新动效灵感
python3 search_motion.py --random 6

# 5. 直接读取某个组件的 TSX / 配方源码并换上本期色盘
python3 search_motion.py --show "remocn:perspective-marquee"
```
