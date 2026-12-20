#!/usr/bin/env python3
"""
开源 Remotion 动效大仓库 0.05s 零 Token 检索引擎（motion-warehouse/search_motion.py）
用法：
  python3 search_motion.py --stats
  python3 search_motion.py --query "排行榜" [--limit 12]
  python3 search_motion.py --cat data_charts [--source remocn] [--limit 15]
  python3 search_motion.py --random 6 [--cat ui_cards_chat]
  python3 search_motion.py --show "remocn:soft-blur-in" [--lines 120]
  python3 search_motion.py --themes
"""
from __future__ import annotations

import argparse
import json
import random
import re
import sys
from pathlib import Path

WAREHOUSE = Path(__file__).resolve().parent
STUDIO = WAREHOUSE
CATALOG_PATH = WAREHOUSE / "catalog.json"

CN_SYNONYMS = {
    "排行": ["leaderboard", "rank", "bar", "top"],
    "榜单": ["leaderboard", "rank", "list", "bar"],
    "对比": ["comparison", "compare", "split", "vs", "swap", "matrix", "paired"],
    "分屏": ["split", "triptych", "paired", "comparison", "fifty"],
    "转场": ["transition", "wipe", "zoom", "morph", "flash", "curtain", "shutter", "blur"],
    "运镜": ["camera", "zoom", "dolly", "pan", "focus", "lens", "dutch"],
    "打字": ["typewriter", "caret", "typing", "terminal", "code"],
    "终端": ["terminal", "code", "cli", "console", "matrix", "log"],
    "代码": ["code", "terminal", "syntax", "compile"],
    "聊天": ["chat", "message", "bubble", "pip", "dialog"],
    "对话": ["chat", "message", "pip", "response"],
    "数据": ["chart", "data", "counter", "metric", "stat", "bar", "graph", "number", "odometer"],
    "图表": ["chart", "bar", "line", "pie", "treemap", "gauge", "graph", "sparkline"],
    "数字": ["counter", "number", "odometer", "stat", "metric", "roller", "count"],
    "荧光笔": ["highlight", "marker", "underline", "rough", "circle", "callout"],
    "高亮": ["highlight", "marker", "spotlight", "callout", "glow"],
    "字效": ["kinetic", "text", "type", "letter", "word", "title", "blur", "spring", "caption"],
    "字幕": ["caption", "subtitle", "word", "karaoke", "lower-third"],
    "标题": ["title", "headline", "hero", "chapter", "stamp"],
    "卡片": ["card", "bento", "tile", "checklist", "stack", "glass"],
    "清单": ["checklist", "list", "step", "pill", "bullet"],
    "流程": ["flow", "diagram", "pipeline", "timeline", "cycle", "step", "node"],
    "时间轴": ["timeline", "roadmap", "step", "history", "progress"],
    "粒子": ["particle", "spark", "confetti", "star", "rain", "burst"],
    "背景": ["background", "shader", "gradient", "grid", "aurora", "silk", "plasma", "noise"],
    "手机": ["phone", "mobile", "iphone", "mockup", "app"],
    "证据": ["evidence", "collage", "newspaper", "receipt", "callout", "board"],
    "章节": ["chapter", "marquee", "card", "divider", "title"],
    "漏斗": ["funnel", "absorption", "conversion"],
    "3d": ["3d", "three", "isometric", "perspective", "podium", "cube", "flip"],
}


def load_catalog() -> dict:
    if not CATALOG_PATH.exists():
        print("❌ 未找到 catalog.json，请先运行 build_catalog.py", file=sys.stderr)
        sys.exit(1)
    return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))


def expand_terms(query: str) -> list[str]:
    q = query.strip().lower()
    raw_tokens = [t for t in re.split(r"[\s,，、/+]+", q) if t]
    expanded = list(raw_tokens)
    for tok in raw_tokens:
        for cn, syns in CN_SYNONYMS.items():
            if cn in tok or tok in cn:
                expanded.extend(syns)
    return list(dict.fromkeys(expanded))


def print_items(items: list[dict], limit: int) -> None:
    shown = items[:limit]
    if not shown:
        print("未匹配到动效，试试放宽关键词或用 --stats 看全部品类。")
        return
    for i, it in enumerate(shown, 1):
        desc = (it.get("description") or "").replace("\n", " ")[:92]
        print(f"{i:2d}. [{it['id']}] ({it['license']} · {it['category']})")
        print(f"    {it['title']} — {desc}")
        if it.get("file"):
            print(f"    📄 {STUDIO / it['file']}")
    if len(items) > limit:
        print(f"... 共命中 {len(items)} 条，当前展示前 {limit} 条（可加 --limit 30 查看更多）")


def show_themes() -> None:
    print("=== 黑皮K 6 大主色系 + Skillry 开源 3 套色盘（Theme × Shot 解耦，任意动效可直接换肤）===")
    heipik_themes = [
        ("A_luminous_glow", "03 发光柔白光晕", "#F8FAFC #FFFFFF #0F172A #2563EB #F59E0B"),
        ("B_claude_oat_paper", "01 暖白棕撕纸杂志", "#F7F3EB #FFFDF9 #1C1917 #D97706 #10B981"),
        ("C_retro_pop_os", "02 复古潮玩波普窗", "#FFFBEB #FEF3C7 #111827 #EA580C #06B6D4"),
        ("D_retro_newsprint", "04 华尔街复古报刊", "#F3EFE6 #E8E1D3 #111827 #DC2626 #FACC15"),
        ("E_obsidian_gold", "04/02 通透暗金大片", "#0B1120 #111827 #F8FAFC #F59E0B #38BDF8"),
        ("F_soft_frost_aura", "05/03 苹果奶油实验室", "#F5F7FA #FFFFFF #0F172A #0EA5E9 #10B981"),
    ]
    print("\n[黑皮K 自有 6 套栏目色盘]")
    for tid, label, cols in heipik_themes:
        print(f"  - {tid:20s} ({label:14s}) | {cols}")

    print("\n[Skillry MIT 开源色盘]")
    theme_files = list((WAREHOUSE / "sources" / "skillry-skills").rglob("themes.mjs"))
    if not theme_files:
        print("  (未找到 skillry-skills/themes.mjs，请先运行 sync_sources.sh)")
        return
    txt = theme_files[0].read_text(encoding="utf-8", errors="ignore")
    blocks = re.findall(r"['\"]?([a-z0-9-]+)['\"]?\s*:\s*\{([^{}]{30,500})\}", txt)
    seen = set()
    for tid, body in blocks:
        if tid in seen or ("bg" not in body.lower() and "background" not in body.lower() and "accent" not in body.lower()):
            continue
        seen.add(tid)
        colors = re.findall(r"#[0-9a-fA-F]{3,8}", body)
        name_m = re.search(r"name:\s*['\"]([^'\"]+)['\"]", body)
        label = name_m.group(1) if name_m else tid
        print(f"  - {tid:20s} ({label:14s}) | {' '.join(colors[:6])}")
    print(f"\nSkillry 色盘源码: {theme_files[0]}")


def main() -> None:
    parser = argparse.ArgumentParser(description="开源 Remotion 动效大仓库检索引擎")
    parser.add_argument("--stats", action="store_true", help="查看仓库总数、来源与 8 大品类分布")
    parser.add_argument("--query", "-q", help="按中英文需求搜索（自动扩展同义词）")
    parser.add_argument("--cat", help="按品类过滤（如 data_charts / typography / comparison_split）")
    parser.add_argument("--source", help="按来源过滤（如 heipik-native / remocn / skillry-skills / remotion-bits / remotion-scenes）")
    parser.add_argument("--random", type=int, default=0, help="随机抽 N 个新动效作为本期 30%% 微变化灵感")
    parser.add_argument("--show", help="按精确 ID 打印对应 TSX/配方源码（如 remocn:soft-blur-in）")
    parser.add_argument("--lines", type=int, default=120, help="--show 最多打印行数")
    parser.add_argument("--limit", type=int, default=12, help="最多返回条数")
    parser.add_argument("--themes", action="store_true", help="查看 16 套解耦主题色盘")
    args = parser.parse_args()

    if args.themes:
        show_themes()
        return

    cat = load_catalog()
    items = cat["items"]

    if args.stats:
        print(f"=== 开源 Remotion 动效大仓库 | 总计 {cat['total']} 个可用动效/场景/技法 ===")
        print("\n[按来源]")
        for s, c in sorted(cat["counts_by_source"].items(), key=lambda x: -x[1]):
            print(f"  {s:28s}: {c}")
        print("\n[按 8 大意图品类]")
        for k, label in cat["categories"].items():
            print(f"  {k:24s}: {cat['counts_by_category'].get(k, 0):4d}  | {label}")
        return

    if args.show:
        target = next((it for it in items if it["id"] == args.show or it["name"] == args.show), None)
        if not target:
            print(f"❌ 未找到 ID: {args.show}", file=sys.stderr)
            sys.exit(1)
        print(f"=== {target['id']} | {target['title']} | {target['license']} ===")
        print(f"说明: {target['description']}")
        fpath = STUDIO / target["file"] if target.get("file") else None
        if fpath and fpath.exists():
            print(f"路径: {fpath}\n" + "-" * 60)
            lines = fpath.read_text(encoding="utf-8", errors="ignore").splitlines()
            print("\n".join(lines[:args.lines]))
            if len(lines) > args.lines:
                print(f"\n... (共 {len(lines)} 行，可用 --lines {len(lines)} 或 read_file 查看全文)")
        if target.get("spec_file"):
            print(f"\n📘 Motion Spec: {STUDIO / target['spec_file']}")
        return

    filtered = items
    if args.cat:
        filtered = [it for it in filtered if it["category"] == args.cat]
    if args.source:
        filtered = [it for it in filtered if it["source"] == args.source]

    if args.query:
        terms = expand_terms(args.query)
        scored = []
        for it in filtered:
            hay = f"{it['id']} {it['name']} {it['title']} {it['description']} {it['category']}".lower()
            score = sum(3 if t in it["name"].lower() else (2 if t in it["title"].lower() else 1) for t in terms if t in hay)
            if score > 0:
                scored.append((score, it))
        scored.sort(key=lambda x: (-x[0], x[1]["source"] != "heipik-native", x[1]["id"]))
        print(f"🔎 查询「{args.query}」→ 扩展词 {terms[:8]} | 命中 {len(scored)} 条：")
        print_items([x[1] for x in scored], args.limit)
        return

    if args.random > 0:
        pool = list(filtered)
        random.shuffle(pool)
        # Prefer source diversity in random draw
        picked, used = [], set()
        for it in pool:
            if it["source"] not in used:
                picked.append(it)
                used.add(it["source"])
            if len(picked) >= args.random:
                break
        if len(picked) < args.random:
            for it in pool:
                if it not in picked:
                    picked.append(it)
                if len(picked) >= args.random:
                    break
        print(f"🎲 本期 30% 微变化随机抽卡（{len(picked)} 个跨源新动效）：")
        print_items(picked, args.random)
        return

    print_items(filtered, args.limit)


if __name__ == "__main__":
    main()
