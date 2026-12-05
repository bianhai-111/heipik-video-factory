#!/usr/bin/env python3
"""
VideoFactory v3.0 · Anti-PPT Beat Density & Continuous Motion Hard Gate (beat_density_lint.py)
----------------------------------------------------------------------------------------------
1-second zero-token static TSX linter that stops the #1 AI video failure mode:
"explosive first 25s, boring 15–20s static text PPT cards in the middle & back half":
  1. Leaf visual shot hard ceiling: <= 6.5s (195 frames @ 30fps) — forces kinetic shot splits!
  2. Real dynamic footage floor: >= 1 <OffthreadVideo> mount per 25s of runtime.
  3. Continuous camera/layer motion floor: >= 1 continuous interpolate() call per 8s
     (prevents 0.4s spring-only cards that freeze dead for the next 10 seconds!).

Usage:
  python3 beat_density_lint.py --files FullVideo.tsx Act2.tsx Act3.tsx --total-sec 180
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


def audit_files(file_paths: list[Path], max_beat_sec: float, fps: int, total_sec: float | None) -> int:
    sources = {p.name: p.read_text(encoding="utf-8", errors="ignore") for p in file_paths}
    all_src = "\n".join(sources.values())

    # Identify wrapper components that themselves contain <Sequence> (chapters, not leaf shots)
    comp_defs = re.finditer(r"export\s+const\s+(\w+)\s*:[^=]*=\s*\([^)]*\)\s*=>\s*\{", all_src)
    container_comps: set[str] = set()
    comp_spans = list(comp_defs)
    for idx, m in enumerate(comp_spans):
        cname = m.group(1)
        start = m.start()
        end = comp_spans[idx + 1].start() if idx + 1 < len(comp_spans) else len(all_src)
        body = all_src[start:end]
        if "<Sequence" in body:
            container_comps.add(cname)

    # Scan all <Sequence from={...} durationInFrames={...}><Comp .../>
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

    video_mounts = len(re.findall(r"<OffthreadVideo\b", all_src))
    interp_calls = len(re.findall(r"\binterpolate\s*\(", all_src))
    spring_calls = len(re.findall(r"\bspring\s*\(", all_src))

    est_sec = total_sec if total_sec else (sum(b["sec"] for b in leaf_beats) if leaf_beats else max_frame_seen / fps)
    min_videos = max(3, int(est_sec // 25))
    min_interps = max(6, int(est_sec // 8))

    if video_mounts < min_videos:
        violations.append(
            f"[LOW_VIDEO_RATIO] Only {video_mounts} <OffthreadVideo> mounts for {est_sec:.0f}s (need >= {min_videos} real demos / B-roll!)."
        )
    if interp_calls < min_interps:
        violations.append(
            f"[STATIC_PPT_RISK] Only {interp_calls} continuous interpolate() motions for {est_sec:.0f}s (need >= {min_interps}; spring-only cards freeze after 0.4s!)."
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
        "min_videos_required": min_videos,
        "interpolate_count": interp_calls,
        "min_interpolates_required": min_interps,
        "spring_count": spring_calls,
        "violations": violations,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if not violations else 2


def main() -> None:
    ap = argparse.ArgumentParser(description="Anti-PPT TSX beat density & continuous motion gate")
    ap.add_argument("--files", nargs="+", required=True, help="One or more Remotion TSX files")
    ap.add_argument("--max-beat-sec", type=float, default=6.5, help="Max duration in seconds for any leaf shot (default: 6.5)")
    ap.add_argument("--fps", type=int, default=30, help="Timeline FPS (default: 30)")
    ap.add_argument("--total-sec", type=float, default=None, help="Optional explicit total runtime in seconds")
    args = ap.parse_args()
    paths = [Path(f) for f in args.files]
    missing = [str(p) for p in paths if not p.exists()]
    if missing:
        print(f"[ERROR] Missing TSX files: {missing}", file=sys.stderr)
        sys.exit(2)
    sys.exit(audit_files(paths, args.max_beat_sec, args.fps, args.total_sec))


if __name__ == "__main__":
    main()
