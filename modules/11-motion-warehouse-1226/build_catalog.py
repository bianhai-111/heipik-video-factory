#!/usr/bin/env python3
"""
商业安全开源 Remotion 动效大仓库索引生成器（motion-warehouse/build_catalog.py）
将 8 大商用安全 MIT/Apache-2.0 开源动效仓库统一编目为：
  - motion-warehouse/catalog.json （供 search_motion.py 0.05s 毫秒检索）
  - motion-warehouse/CATALOG.md   （人类可读总目录与分类统计）
"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

WAREHOUSE = Path(__file__).resolve().parent
STUDIO = WAREHOUSE
SOURCES = WAREHOUSE / "sources"

CATEGORIES = {
    "typography": "01_动态字效与字幕 (Kinetic Typography & Captions)",
    "data_charts": "02_数据图表与数字飙升 (Charts, Counters & Leaderboards)",
    "comparison_split": "03_对比分屏与清单卡片 (Comparisons, Splits & Cards)",
    "ui_cards_chat": "04_产品UI、聊天与终端模拟 (UI Demos, Chat & Code)",
    "transitions_camera": "05_章节转场与电影运镜 (Transitions, Camera & Wipes)",
    "diagrams_flow": "06_流程图、时间轴与架构信号 (Diagrams, Flows & Timelines)",
    "backgrounds_shaders_3d": "07_3D空间、粒子与高级背景 (3D, Particles & Shaders)",
    "scenes_playbooks": "08_整段场景模板与动效心法 (Full Templates & Playbooks)",
}


def classify(text: str, default: str = "ui_cards_chat") -> str:
    t = text.lower()
    if any(k in t for k in ("shader", "plasma", "particle", "three", "3d", "isometric", "matrix", "liquid", "glow", "aurora", "background", "bokeh", "grid-bg", "silk", "curl", "corridor", "sphere", "mesh", "webgl", "noise")):
        return "backgrounds_shaders_3d"
    if any(k in t for k in ("transition", "wipe", "camera", "zoom", "pan", "dolly", "flash", "chapter", "curtain", "shutter", "morph", "reveal-slide", "lens", "focus-pull", "dutch")):
        return "transitions_camera"
    if any(k in t for k in ("chart", "bar", "graph", "counter", "odometer", "number", "stat", "metric", "leaderboard", "rank", "gauge", "progress", "kpi", "treemap", "pie", "donut", "stock", "line-trend", "roi", "funnel", "sparkline", "roller")):
        return "data_charts"
    if any(k in t for k in ("comparison", "compare", "split", "versus", "vs", "paired", "matrix", "triptych", "bento", "checklist", "list", "card-stack", "collage", "evidence", "newspaper")):
        return "comparison_split"
    if any(k in t for k in ("diagram", "timeline", "flow", "cycle", "node", "pipeline", "roadmap", "architecture", "step", "process", "arrow", "decompose", "connector")):
        return "diagrams_flow"
    if any(k in t for k in ("chat", "message", "phone", "mobile", "browser", "window", "terminal", "code", "cursor", "notification", "toast", "badge", "pill", "ui", "dashboard", "mockup", "pip", "lower-third", "nameplate", "avatar", "dock", "receipt", "tweet")):
        return "ui_cards_chat"
    if any(k in t for k in ("text", "type", "letter", "word", "caption", "subtitle", "title", "kinetic", "glyph", "headline", "highlight", "underline", "marker", "scramble", "flap", "blur-in", "character", "copy", "quote", "stamp", "serif", "caret", "marquee")):
        return "typography"
    if any(k in t for k in ("template", "teaser", "playbook", "principle", "skill", "launch", "explainer", "pacing", "art-direction")):
        return "scenes_playbooks"
    return default


def rel_path(p: Path) -> str:
    try:
        return str(p.relative_to(STUDIO))
    except ValueError:
        return str(p)


def collect_heipik_native() -> list[dict]:
    items = []
    for folder in ("lib", "components"):
        d = MOTION_ENGINE / folder
        if not d.exists():
            continue
        for f in sorted(d.glob("*.tsx")):
            if "Cover" in f.name:
                continue  # Covers are handled by AI-native cover skill, not motion library
            content = f.read_text(encoding="utf-8", errors="ignore")
            exports = re.findall(r"^export (?:const|function) (\w+)", content, re.M)
            for sym in exports:
                if sym.isupper() or sym.startswith("ease") or sym.startswith("get"):
                    continue
                # Try grabbing comment immediately above export
                m = re.search(rf"(?://[^\n]*\n|/\*[\s\S]{{0,300}}?\*/\s*)^export (?:const|function) {re.escape(sym)}\b", content, re.M)
                hint = ""
                if m:
                    hint = re.sub(r"[\n\r/*]+", " ", m.group(0).split("export")[0]).strip()[:120]
                cat = classify(f"{f.stem} {sym} {hint}")
                items.append({
                    "id": f"heipik:{sym}",
                    "name": sym,
                    "title": f"{sym} ({f.stem})",
                    "source": "heipik-native",
                    "license": "Proprietary (Own)",
                    "kind": "tsx-component",
                    "category": cat,
                    "description": hint or f"黑皮K 自研 Remotion 原生组件，位于 {f.name}",
                    "file": rel_path(f),
                    "symbol": sym,
                })
    return items


def collect_skillry() -> list[dict]:
    items = []
    cat_path = SOURCES / "skillry-skills" / "catalog.json"
    if not cat_path.exists():
        return items
    data = json.loads(cat_path.read_text(encoding="utf-8"))
    for s in data.get("skills") or []:
        grp = (s.get("group") or "").lower()
        if grp not in ("creatormotion", "launchmotion", "video"):
            continue
        slug = s.get("slug") or ""
        sdir = SOURCES / "skillry-skills" / (s.get("path") or f"skills/{slug}")
        # Prefer exact {slug}.mjs (skip helper files starting with '_')
        effect_dir = sdir / "scripts" / "effects"
        effect_files = []
        if effect_dir.exists():
            exact = effect_dir / f"{slug}.mjs"
            if exact.exists():
                effect_files = [exact]
            else:
                effect_files = sorted(f for f in effect_dir.glob("*.mjs") if not f.name.startswith("_"))
        spec_file = sdir / "references" / "motion-spec.md"
        skill_md = sdir / "SKILL.md"
        main_file = effect_files[0] if effect_files else (spec_file if spec_file.exists() else skill_md)
        desc = ""
        if skill_md.exists():
            txt = skill_md.read_text(encoding="utf-8", errors="ignore")
            dm = re.search(r"^description:\s*(.+)$", txt, re.M)
            if dm:
                desc = dm.group(1).strip().strip('"').strip("'")[:180]
        title = s.get("name") or slug
        raw_cat = s.get("category") or ""
        cat = classify(f"{slug} {title} {raw_cat} {desc}")
        items.append({
            "id": f"skillry:{slug}",
            "name": slug,
            "title": title,
            "source": "skillry-skills",
            "license": "MIT",
            "kind": "motion-skill",
            "category": cat,
            "description": desc or f"Skillry {grp} · {raw_cat}",
            "file": rel_path(main_file),
            "spec_file": rel_path(spec_file) if spec_file.exists() else "",
            "themes_file": rel_path(sdir / "scripts" / "themes.mjs") if (sdir / "scripts" / "themes.mjs").exists() else "",
            "preview_url": s.get("previewUrl") or "",
        })
    return items


def collect_remocn() -> list[dict]:
    items = []
    base = SOURCES / "remocn"
    registries = [
        ("registry/remocn/registry.json", "registry/remocn", "remocn-component"),
        ("registry/remocn-ui/registry.json", "registry/remocn-ui", "remocn-ui"),
        ("registry/remocn-templates/registry.json", "registry/remocn-templates", "remocn-template"),
    ]
    for rel_reg, rel_dir, kind in registries:
        reg_path = base / rel_reg
        if not reg_path.exists():
            continue
        data = json.loads(reg_path.read_text(encoding="utf-8"))
        for it in data.get("items") or []:
            name = it.get("name") or ""
            if not name or name.startswith("icon-") or it.get("type") == "registry:lib":
                continue
            files = it.get("files") or []
            primary = ""
            for fobj in files:
                fp = fobj.get("path") if isinstance(fobj, dict) else str(fobj)
                if fp.endswith(".tsx"):
                    cand = base / rel_dir / fp
                    if cand.exists():
                        primary = rel_path(cand)
                        break
            if not primary and files:
                fp = files[0].get("path") if isinstance(files[0], dict) else str(files[0])
                cand = base / rel_dir / fp
                if cand.exists():
                    primary = rel_path(cand)
            title = it.get("title") or name
            desc = (it.get("description") or "").strip()[:180]
            default_cat = "scenes_playbooks" if kind == "remocn-template" else ("ui_cards_chat" if kind == "remocn-ui" else "typography")
            cat = classify(f"{name} {title} {desc}", default=default_cat)
            items.append({
                "id": f"remocn:{name}",
                "name": name,
                "title": title,
                "source": "remocn",
                "license": "MIT",
                "kind": kind,
                "category": cat,
                "description": desc,
                "file": primary,
            })
    return items


def collect_remotion_bits() -> list[dict]:
    items = []
    base = SOURCES / "remotion-bits"
    reg = base / "registry.json"
    if not reg.exists():
        return items
    data = json.loads(reg.read_text(encoding="utf-8"))
    for it in data.get("items") or []:
        if it.get("type") in ("util", "hook"):
            continue
        name = it.get("name") or ""
        title = it.get("title") or name
        desc = (it.get("description") or "").strip()[:180]
        primary = ""
        for fobj in it.get("files") or []:
            rp = fobj.get("relativePath") or fobj.get("path") or ""
            cand = base / rp
            if cand.exists():
                primary = rel_path(cand)
                break
        if not primary:
            # Try docs/src/bits/examples
            matches = list(base.rglob(f"*{name.replace('-', '')}*.tsx"))
            if matches:
                primary = rel_path(matches[0])
        cat = classify(f"{name} {title} {desc}")
        items.append({
            "id": f"remotion-bits:{name}",
            "name": name,
            "title": title,
            "source": "remotion-bits",
            "license": "MIT",
            "kind": f"remotion-bit-{it.get('type', 'bit')}",
            "category": cat,
            "description": desc,
            "file": primary,
        })
    return items


def collect_remotion_scenes() -> list[dict]:
    items = []
    base = SOURCES / "remotion-scenes" / "src" / "scenes"
    if not base.exists():
        return items
    dir_map = {
        "BackgroundAnimations": "backgrounds_shaders_3d",
        "ParticleAnimations": "backgrounds_shaders_3d",
        "LiquidAnimations": "backgrounds_shaders_3d",
        "EffectAnimations": "backgrounds_shaders_3d",
        "ShapeAnimations": "backgrounds_shaders_3d",
        "CinematicAnimations": "transitions_camera",
        "TransitionAnimations": "transitions_camera",
        "DataAnimations": "data_charts",
        "RollerAnimations": "data_charts",
        "TextAnimations": "typography",
        "ListAnimations": "comparison_split",
        "LayoutAnimations": "comparison_split",
        "UIAnimations": "ui_cards_chat",
        "DemoAnimations": "ui_cards_chat",
        "LogoAnimations": "scenes_playbooks",
    }
    for f in sorted(base.rglob("*.tsx")):
        if f.stem in ("index", "types", "shared") or "shared" in f.parts:
            continue
        folder = f.parent.name
        cat = dir_map.get(folder) or classify(f"{folder} {f.stem}")
        # Extract first comment line as description if present
        head = f.read_text(encoding="utf-8", errors="ignore")[:500]
        cm = re.search(r"(?://|\*)\s*([A-Za-z0-9\u4e00-\u9fff][^\n]{6,100})", head)
        desc = cm.group(1).strip() if cm else f"{folder} 场景组件 ({f.stem})"
        items.append({
            "id": f"scenes:{folder}/{f.stem}",
            "name": f.stem,
            "title": f"{f.stem} ({folder})",
            "source": "remotion-scenes",
            "license": "MIT",
            "kind": "tsx-scene",
            "category": cat,
            "description": desc[:160],
            "file": rel_path(f),
        })
    return items


def collect_motion_playbooks() -> list[dict]:
    items = []
    playbook_sources = [
        ("iart-motion-skills", "MIT"),
        ("iart-motion-design-skills", "MIT"),
        ("claude-remotion-skill", "MIT"),
        ("video-shotcraft", "Apache-2.0"),
    ]
    seen_slugs = set()
    for src_name, lic in playbook_sources:
        base = SOURCES / src_name
        if not base.exists():
            continue
        for md in sorted(base.rglob("SKILL.md")):
            slug = md.parent.name if md.parent != base else src_name
            key = f"{src_name}:{slug}"
            if key in seen_slugs:
                continue
            seen_slugs.add(key)
            txt = md.read_text(encoding="utf-8", errors="ignore")
            dm = re.search(r"^description:\s*(.+)$", txt, re.M)
            desc = dm.group(1).strip().strip('"').strip("'")[:180] if dm else f"{src_name} 动效指南 ({slug})"
            cat = classify(f"{slug} {desc}", default="scenes_playbooks")
            items.append({
                "id": f"playbook:{src_name}/{slug}",
                "name": slug,
                "title": f"{slug} ({src_name})",
                "source": src_name,
                "license": lic,
                "kind": "motion-playbook",
                "category": cat,
                "description": desc,
                "file": rel_path(md),
            })
    return items


def main() -> None:
    all_items: list[dict] = []
    all_items.extend(collect_heipik_native())
    all_items.extend(collect_skillry())
    all_items.extend(collect_remocn())
    all_items.extend(collect_remotion_bits())
    all_items.extend(collect_remotion_scenes())
    all_items.extend(collect_motion_playbooks())

    by_source = Counter(it["source"] for it in all_items)
    by_cat = Counter(it["category"] for it in all_items)

    catalog = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "total": len(all_items),
        "categories": CATEGORIES,
        "counts_by_source": dict(by_source),
        "counts_by_category": dict(by_cat),
        "items": all_items,
    }
    (WAREHOUSE / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")

    # Render concise human-readable CATALOG.md
    lines = [
        "# 商用安全开源 Remotion 动效大仓库总目录（`motion-warehouse/CATALOG.md`）",
        "",
        f"> 自动生成时间：`{catalog['generated_at']}` ｜ 编目总数：**`{len(all_items)}` 个可用动效组件 / 场景 / 技法**（100% 自有 + 商用安全 MIT / Apache-2.0）",
        "> **零 Token 极速查库**：写新期前直接跑 `python3 motion-warehouse/search_motion.py --query \"排行榜\"` 或 `--cat data_charts --random 6`，绝不整库盲读！",
        "",
        "## 一、按来源统计（9 大底座）",
        "| 来源仓库 | 数量 | 许可协议 | 定位 |",
        "| :--- | :-: | :-: | :--- |",
    ]
    source_meta = {
        "heipik-native": ("自有", "黑皮K 自研 Remotion 核心组件（`StudioOrderKit` / `AppleKeynoteKit` / `MotionVault` / `ProMotionKit`）"),
        "remocn": ("MIT", "Remotion 界 `shadcn/ui`（★2,146）：数百个生产级文字/转场/Shader/UI TSX 组件"),
        "remotion-scenes": ("MIT", "222 个完整 Remotion TSX 动效场景（文本/数据/滚数/流体/粒子/UI/转场）"),
        "remotion-bits": ("MIT", "66 个可组合 Remotion 积木（★526）：打字机、代码演示、对话、数字滚屏、粒子、渐变转场"),
        "skillry-skills": ("MIT", "`@yihui_indie` 官方开源 56 套 Motion Skill（30 LaunchMotion + 24 CreatorMotion + 3 套开源色盘；其 500+ 完整版为付费 Pro）"),
        "iart-motion-skills": ("MIT", "动态信息图、图表动画、口播 B-roll、开源发布片等高级设计 Skill（★2,853）"),
        "iart-motion-design-skills": ("MIT", "节拍卡点、色彩动效、运镜构图、动效美术指导 Skill（★313）"),
        "claude-remotion-skill": ("MIT", "Remotion 广播级动效模式与防呆板曲线规范（★1,695）"),
        "video-shotcraft": ("Apache-2.0", "电影运镜公式、Odometer/DollyZoom/LineBoil 等镜头配方（★26,115）"),
    }
    for src, cnt in by_source.most_common():
        lic, desc = source_meta.get(src, ("MIT", ""))
        lines.append(f"| `{src}` | **{cnt}** | `{lic}` | {desc} |")

    lines.extend([
        "",
        "## 二、按口播意图分类（8 大品类，拿来即用）",
        "| 品类 Key | 适用画面意图 | 数量 | 精选代表作（按 `--cat <key>` 查全量） |",
        "| :--- | :--- | :-: | :--- |",
    ])
    grouped = defaultdict(list)
    for it in all_items:
        grouped[it["category"]].append(it)
    for ckey, clabel in CATEGORIES.items():
        grp = grouped[ckey]
        # Pick 1 sample from distinct sources for rich preview
        picks, used_src = [], set()
        for it in grp:
            if it["source"] not in used_src:
                picks.append(f"`{it['id']}`")
                used_src.add(it["source"])
            if len(picks) >= 4:
                break
        lines.append(f"| `{ckey}` | {clabel} | **{len(grp)}** | {', '.join(picks)} |")

    lines.extend([
        "",
        "## 三、高频查询命令速查",
        "```bash",
        "# 1. 按中文/英文需求秒搜（支持同义词：排行榜/对比/打字机/荧光笔/转场/聊天/3D/终端/数据）",
        "python3 ./search_motion.py --query \"对比\"",
        "",
        "# 2. 每期 30% 微变化抽卡：随机抽 6 个未撞脸的新动效灵感",
        "python3 ./search_motion.py --random 6",
        "",
        "# 3. 按品类浏览（如 data_charts / typography / comparison_split / ui_cards_chat / transitions_camera）",
        "python3 ./search_motion.py --cat data_charts --limit 15",
        "",
        "# 4. 直接打印某个动效的 TSX / 配方源码，顺手换上本期色盘（Theme × Shot 解耦！）",
        "python3 ./search_motion.py --show \"remocn:soft-blur-in\"",
        "",
        "# 5. 查看 Skillry 16 套解耦主题色盘（配合任意动效换肤不撞色）",
        "python3 ./search_motion.py --themes",
        "```",
        "",
    ])
    (WAREHOUSE / "CATALOG.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"✅ Catalog built: {len(all_items)} items across {len(by_source)} sources -> catalog.json & CATALOG.md")
    for s, c in by_source.most_common():
        print(f"   {s:28s}: {c}")


if __name__ == "__main__":
    main()
