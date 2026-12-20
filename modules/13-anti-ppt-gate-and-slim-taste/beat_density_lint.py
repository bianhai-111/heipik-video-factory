#!/usr/bin/env python3
"""
VideoFactory v7.2.1-AntiPPT · 分镜节奏密度 + 反黑底/亮底双框套壳垄断 + 反无动效翻页硬门禁 (beat_density_lint.py)
-----------------------------------------------------------------------------------------------------
1 秒零 Token 扫描 Remotion TSX，从源码层一次性拦截 3 类“没动效 / 像 PPT”废片：
  A. 静态听书 PPT 病：
     1. 叶子视觉分镜单镜硬上限：<= 6.5s (195 frames @ 30fps)
     2. 动态视频弹药下限：每 25s 至少 1 处真实 <OffthreadVideo>/<SafeLoopVideo>
     3. 持续镜头运动下限：每 8s 至少 1 处持续 interpolate()
  B. 黑底横条套壳垄断（Ep07 初版教训）：
     4. 非 --allow-dark：前两幕禁 >= 2 处 <FullBleedCinemaStage>，全片占比禁 > 50%
     5. 场景级手工语义动效密度：scene_springs * 2 + scene_interps >= max(12, est_sec * 0.25)
  C. v7.2.1 新增 · 亮底固定双框套壳 & 0 转场静态 PPT 翻页（Ep15V2 教训永久封堵！）：
     6. [STATIC_WINDOW_SLIDE_MONOPOLY] 无论亮底还是暗底，若无 TransitionSeries 空间转场，
        任意单一浏览器/展示窗口外壳（*Window / *Showcase / *Browser*）垄断 >= 65% 场景（且 >= 5 次）直接拦截！
     7. [FLAT_PPT_SLIDE_DECK] 6 幕以上若 TransitionSeries == 0 且缺少大幅动态缩放/3D 空间变换
        （dynamic scale < 12 或 rotate/perspective/skew < 6），直接拦截防 0 帧僵硬翻页！

用法（兼容 --files 与 --tsx）：
  python3 beat_density_lint.py --tsx Comp.tsx
  python3 beat_density_lint.py --files Comp.tsx Acts2.tsx --total-sec 115
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
import re
import sys
from pathlib import Path


def audit_files(
    file_paths: list[Path],
    max_beat_sec: float,
    fps: int,
    total_sec: float | None,
    allow_dark: bool = False,
):
    sources = {p.name: p.read_text(encoding="utf-8", errors="ignore") for p in file_paths}
    all_src = "\n".join(sources.values())

    comp_defs = re.finditer(r"(?:export\s+)?const\s+(\w+)\s*:[^=]*=\s*\([^)]*\)\s*=>\s*\{", all_src)
    container_comps: set[str] = set()
    comp_spans = list(comp_defs)
    for idx, m in enumerate(comp_spans):
        cname = m.group(1)
        start = m.start()
        end = comp_spans[idx + 1].start() if idx + 1 < len(comp_spans) else len(all_src)
        body = all_src[start:end]
        if "<Sequence" in body:
            container_comps.add(cname)

    seq_pat = re.compile(
        r"<Sequence\s+[^>]*from=\{\s*(\d+)\s*\}[^>]*durationInFrames=\{\s*(\d+)\s*\}[^>]*>\s*<(\w+)",
        re.MULTILINE,
    )
    leaf_beats = []
    violations = []
    max_frame_seen = 0

    for fname, src in sources.items():
        for m in seq_pat.finditer(src):
            fr = int(m.group(1))
            dur = int(m.group(2))
            comp = m.group(3)
            if comp in container_comps:
                continue
            sec = dur / fps
            max_frame_seen = max(max_frame_seen, fr + dur)
            leaf_beats.append({"file": fname, "comp": comp, "from": fr, "dur_frames": dur, "sec": round(sec, 2)})
            if sec > max_beat_sec + 0.05:
                violations.append(
                    f"[LONG_BEAT] {fname} -> <{comp}> lasts {sec:.2f}s ({dur}f) > max {max_beat_sec:.1f}s! Must split into 2-3 kinetic shots."
                )

    video_mounts = len(re.findall(r"<(?:OffthreadVideo|SafeLoopVideo)\b", all_src))
    unique_mp4_assets = len(set(re.findall(r"['\"]([^'\"]+\.mp4)['\"]", all_src)))
    interp_calls = len(re.findall(r"\binterpolate\s*\(", all_src))
    spring_calls = len(re.findall(r"\bspring\s*\(", all_src))

    est_sec = total_sec if total_sec else (sum(b["sec"] for b in leaf_beats) if leaf_beats else max_frame_seen / fps)
    if est_sec <= 0:
        est_sec = 60.0
    min_videos = max(3, int(est_sec // 25))
    min_interps = max(6, int(est_sec // 8))

    if video_mounts < min_videos:
        violations.append(
            f"[LOW_VIDEO_RATIO] Only {video_mounts} video mounts for {est_sec:.0f}s (need >= {min_videos} real demos / Flow B-roll!)."
        )
    if interp_calls < min_interps and spring_calls < max(12, int(est_sec // 6)):
        violations.append(
            f"[STATIC_PPT_RISK] Only {interp_calls} continuous interpolate() motions for {est_sec:.0f}s (need >= {min_interps}; spring-only cards freeze after 0.4s!)."
        )

    # Anti-Dark-Void Template Monopoly Gate
    s01_02_chunks = []
    for m in re.finditer(r"(?:export\s+)?const\s+(S0[12]_\w+|Act0?1\w*|Hook\w*)\s*[:=]", all_src):
        chunk = all_src[m.start():m.start() + 5500]
        nxt = re.search(r"\n(?:export\s+)?const\s+(?:S0[3-9]|S1\d|Act0?[2-9])", chunk[30:])
        if nxt:
            chunk = chunk[:30 + nxt.start()]
        s01_02_chunks.append(chunk)
    s01_02_src = "\n".join(s01_02_chunks)

    fullbleed_hook_count = len(re.findall(r"<FullBleedCinemaStage\b", s01_02_src))
    fullbleed_all_count = len(re.findall(r"<FullBleedCinemaStage\b", all_src))
    bright_stage_count = len(
        re.findall(
            r"<(?:Pop(?:Stripe|Dynamic)Backdrop|V55StageBackdrop|V55RetroPopWindow|V55TornPaperCard|V55LuminousGlassFrame|V55BroadsheetClipping|MacWindowFrame|CleanMediaFrame)\b",
            all_src,
        )
    )
    fullbleed_ratio = fullbleed_all_count / max(1, fullbleed_all_count + bright_stage_count)

    if not allow_dark:
        if fullbleed_hook_count >= 2:
            violations.append(
                f"[HOOK_DARK_STAGE_MONOPOLY] S01+S02 opening uses <FullBleedCinemaStage> {fullbleed_hook_count} times (max 1 for bright series)! "
                "开场前 10 秒严禁死黑横条套壳霸屏，必须以明亮底色 + 饱满平面构图起跳！"
            )
        if fullbleed_all_count >= 4 and fullbleed_ratio > 0.50:
            violations.append(
                f"[DARK_STAGE_MONOPOLY] <FullBleedCinemaStage> occupies {fullbleed_ratio*100:.1f}% ({fullbleed_all_count}/{fullbleed_all_count + bright_stage_count}) "
                "> 50% limit! 严禁全片复读同一个黑底 16:9 横条懒人套壳！"
            )

    # Scene-Level Semantic Kinetic Richness Floor
    m_first_scene = re.search(r"(?:export\s+)?const\s+(?:S01|Act0?1|Scene0?1|World1)", all_src)
    scene_body = all_src[m_first_scene.start():] if m_first_scene else all_src
    scene_springs = len(re.findall(r"\bspring\s*\(", scene_body))
    scene_interps = len(re.findall(r"\binterpolate\s*\(", scene_body))
    scene_kinetic_score = scene_springs * 2 + scene_interps
    min_kinetic_score = max(12, int(round(est_sec * 0.25)))
    if m_first_scene and scene_kinetic_score < min_kinetic_score:
        violations.append(
            f"[LOW_KINETIC_RICHNESS] Scene-level handcrafted motion score = {scene_kinetic_score} "
            f"(springs={scene_springs}, interps={scene_interps}) < min {min_kinetic_score} for {est_sec:.0f}s! "
            "严禁砍光每幕专属语义动效！"
        )

    # v7.2.1 Generic Window-Shell Monopoly & Flat 0-Transition PPT Slide Deck Gate (kills Ep15V2!)
    n_scenes = len(re.findall(r"(?:export\s+)?const\s+(?:S\d+_|Beat\d|World\d|Act\d)", all_src))
    transition_count = len(re.findall(r"TransitionSeries|OrderTransitionSeries", all_src))
    win_mounts = re.findall(r"<([A-Z]\w*(?:Window|Showcase|Browser|Monitor))\b", scene_body)
    top_win_name, top_win_cnt = Counter(win_mounts).most_common(1)[0] if win_mounts else ("", 0)
    top_win_ratio = top_win_cnt / max(1, n_scenes) if n_scenes else 0.0

    dynamic_scales = len(re.findall(r"scale\(\$\{", all_src))
    spatial_3d = len(re.findall(r"rotate|perspective|skew", all_src))

    if n_scenes >= 6 and transition_count == 0:
        if top_win_cnt >= 5 and top_win_ratio >= 0.65:
            violations.append(
                f"[STATIC_WINDOW_SLIDE_MONOPOLY] <{top_win_name}> repeats {top_win_cnt}x across {n_scenes} scenes "
                f"({top_win_ratio*100:.0f}% >= 65%) with 0 TransitionSeries! "
                "严禁把全片锁死在「上文字卡 + 下固定浏览器窗口」的亮底 PPT 套壳里！每 2 镜必须破框全屏切色/巨字爆破/近景特写 + 空间转场！"
            )
        if dynamic_scales < 12 or spatial_3d < 6:
            violations.append(
                f"[FLAT_PPT_SLIDE_DECK] {n_scenes} scenes with 0 TransitionSeries and weak spatial motion "
                f"(dynamic_scales={dynamic_scales}<12 or rotate/3d={spatial_3d}<6)! "
                "全片 0 空间转场且缺少大幅推拉/3D 动效，成片会退化成僵硬 PPT 翻页！请接入 <TransitionSeries>（slide/wipe）并加入破框大尺度推拉动效！"
            )

    # v7.2.2 Universal Anti-Web-UI-Crop Hard Lock (ALL 01-05 HeipiK series!)
    # Software/website/GitHub/bill recordings MUST use objectFit: 'contain' with zero internal edge-chopping scale!
    web_ui_kw = re.compile(
        r"(?:site|hero|notch|pricing|trustmrr|github|repo|web|dashboard|app_ui|landing|browser|stripe|whop|reddit|docs|readme|page|chart|bill|receipt)",
        re.I,
    )
    video_tags = re.findall(r"<(?:SafeLoopVideo|OffthreadVideo)\b[\s\S]*?/>", all_src)
    web_cover_hits = []
    web_inner_zoom_hits = []
    for tag in video_tags:
        src_m = re.search(r"staticFile\(\s*['\"]([^'\"]+)['\"]", tag) or re.search(r"src\s*=\s*\{[^}'\"]*['\"]([^'\"]+)['\"]", tag)
        src_str = src_m.group(1) if src_m else ""
        if src_str and web_ui_kw.search(src_str):
            if re.search(r"objectFit\s*:\s*['\"]cover['\"]", tag):
                web_cover_hits.append(Path(src_str).name)
            if re.search(r"transform\s*:\s*`[^`]*scale\(", tag):
                web_inner_zoom_hits.append(Path(src_str).name)
    if web_cover_hits:
        violations.append(
            f"[WEB_UI_COVER_CROP_VIOLATION] Software/Website/GitHub/Bill clip(s) {sorted(set(web_cover_hits))} use objectFit:'cover'! "
            "【全类目永久死刑】展示官网/GitHub/软件/账单必须严格匹配素材原比例并用 objectFit:'contain' 完整呈现有效信息，严禁 cover 裁断左右半截字！"
        )
    if web_inner_zoom_hits:
        violations.append(
            f"[WEB_UI_INNER_ZOOM_CROP] Software/Website/GitHub/Bill clip(s) {sorted(set(web_inner_zoom_hits))} apply inner scale() crop inside the video tag! "
            "严禁对网页/软件视频内部做放大裁切把信息切出画框！需要动势请对完整外框做 3D 透视/平移，或展示真实产品生成效果视频！"
        )

    avg_beat = round(sum(b["sec"] for b in leaf_beats) / len(leaf_beats), 2) if leaf_beats else 0.0
    max_beat = max((b["sec"] for b in leaf_beats), default=0.0)

    report = {
        "status": "PASS" if not violations else "FAIL",
        "files_checked": [str(p) for p in file_paths],
        "leaf_beat_count": len(leaf_beats),
        "avg_beat_sec": avg_beat,
        "max_beat_sec": max_beat,
        "limit_beat_sec": max_beat_sec,
        "offthread_video_count": video_mounts,
        "unique_mp4_assets": unique_mp4_assets,
        "min_videos_required": min_videos,
        "interpolate_count": interp_calls,
        "min_interpolates_required": min_interps,
        "spring_count": spring_calls,
        "scene_kinetic_score": scene_kinetic_score,
        "min_kinetic_score": min_kinetic_score,
        "transition_series_count": transition_count,
        "top_window_wrapper": f"{top_win_name} ({top_win_cnt}/{n_scenes})" if top_win_name else "none",
        "dynamic_scale_count": dynamic_scales,
        "spatial_3d_count": spatial_3d,
        "fullbleed_hook_count": fullbleed_hook_count,
        "fullbleed_all_count": fullbleed_all_count,
        "fullbleed_ratio_pct": round(fullbleed_ratio * 100, 1),
        "allow_dark": allow_dark,
        "violations": violations,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not violations else 2


def main():
    ap = argparse.ArgumentParser(description="Anti-PPT, Anti-Dark-Void & Anti-Static-Window TSX motion gate")
    ap.add_argument("--files", "--tsx", dest="files", nargs="+", required=True, help="TSX file(s) to audit")
    ap.add_argument("--max-beat-sec", type=float, default=6.5)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--total-sec", type=float, default=None)
    ap.add_argument("--allow-dark", action="store_true", help="Allow dark-gold cinema palette (Series 04 E_obsidian_gold)")
    args = ap.parse_args()
    paths = [Path(f) for f in args.files]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        print(f"[ERROR] Missing TSX files: {missing}", file=sys.stderr)
        sys.exit(2)
    sys.exit(audit_files(paths, args.max_beat_sec, args.fps, args.total_sec, allow_dark=args.allow_dark))


if __name__ == "__main__":
    main()
