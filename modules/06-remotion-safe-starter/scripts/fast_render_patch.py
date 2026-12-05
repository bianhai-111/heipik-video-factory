#!/usr/bin/env python3
"""
Fast Remotion Render & 15-Second Surgical Frame Patcher (fast_render_patch.py)
------------------------------------------------------------------------------
Solves the 3 biggest bottlenecks in AI-automated Remotion video pipelines:
  1. 2.5x–3x Faster Render: Uses `--image-format=jpeg --jpeg-quality=96 --gl=angle --concurrency=3`
     instead of slow uncompressed PNG pipes (visually identical after yuv420p H.264 encode).
  2. Cross-Window 16GB RAM Guard: Acquires an exclusive `fcntl` file lock so parallel
     AI agent windows never launch competing Chromium renderers into Swap thrashing.
  3. 15-Second Surgical Frame Patch (`patch`): When 1–3 seconds need visual fixes or
     isolated GPU glitch frames appear, renders ONLY `[start-pad .. end+pad]` and splices
     frame-accurately back into the base MP4 while keeping the audio track bit-exact (`-c:a copy`).

Usage:
  # Fast full render (or 20s preview)
  python3 fast_render_patch.py render --project ./motion-engine --comp MyVideo --out ./out/final.mp4
  python3 fast_render_patch.py render --project ./motion-engine --comp MyVideo --out ./out/preview.mp4 --frames 0-600

  # 15-second surgical local frame patch (ZERO full re-render!)
  python3 fast_render_patch.py patch --project ./motion-engine --comp MyVideo --base ./out/final.mp4 --start-frame 1570 --end-frame 1580
"""

from __future__ import annotations

import argparse
import contextlib
import fcntl
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

LOCK_FILE = Path(os.environ.get("REMOTION_RENDER_LOCK", "/tmp/.video_factory_heavy_render.lock"))


@contextlib.contextmanager
def exclusive_render_lock(label: str):
    LOCK_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCK_FILE, "w", encoding="utf-8") as fh:
        print(f"[LOCK] Acquiring exclusive render lock for [{label}]...", flush=True)
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(fh, fcntl.LOCK_UN)
            print(f"[LOCK] Released render lock [{label}]", flush=True)


def probe_total_frames(mp4_path: str) -> int:
    out = subprocess.check_output(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-count_packets", "-show_entries", "stream=nb_read_packets",
            "-of", "default=noprint_wrappers=1:nokey=1", mp4_path,
        ],
        text=True,
    ).strip()
    return int(out)


def cmd_render(args: argparse.Namespace) -> None:
    abs_out = os.path.abspath(args.out)
    os.makedirs(os.path.dirname(abs_out), exist_ok=True)
    img_flags = ["--image-format=png"] if args.png else ["--image-format=jpeg", f"--jpeg-quality={args.jpeg_quality}"]
    cmd = [
        "npx", "remotion", "render", args.entry, args.comp, abs_out,
        *img_flags, f"--gl={args.gl}", f"--concurrency={args.concurrency}",
    ]
    if args.frames:
        cmd.append(f"--frames={args.frames}")
    with exclusive_render_lock(f"render:{args.comp}"):
        print(">>>", " ".join(cmd), flush=True)
        res = subprocess.run(cmd, cwd=os.path.abspath(args.project))
    sys.exit(res.returncode)


def cmd_patch(args: argparse.Namespace) -> None:
    abs_base = os.path.abspath(args.base)
    abs_out = os.path.abspath(args.out) if args.out else abs_base
    if not os.path.isfile(abs_base):
        print(f"ERROR: base video not found: {abs_base}", file=sys.stderr)
        sys.exit(1)

    total_frames = probe_total_frames(abs_base)
    p0 = max(0, args.start_frame - args.pad)
    p1 = min(total_frames - 1, args.end_frame + args.pad)
    tmpdir = tempfile.mkdtemp(prefix="remotion_patch_")
    try:
        patch_mp4 = os.path.join(tmpdir, "patch_window.mp4")
        spliced_mp4 = os.path.join(tmpdir, "spliced.mp4")
        rcmd = [
            "npx", "remotion", "render", args.entry, args.comp, patch_mp4,
            f"--frames={p0}-{p1}", "--muted",
            "--image-format=jpeg", f"--jpeg-quality={args.jpeg_quality}",
            f"--gl={args.gl}", f"--concurrency={args.concurrency}",
        ]
        with exclusive_render_lock(f"patch:{args.comp}:{p0}-{p1}"):
            print(">>>", " ".join(rcmd), flush=True)
            r1 = subprocess.run(rcmd, cwd=os.path.abspath(args.project))
        if r1.returncode != 0:
            sys.exit(r1.returncode)

        fc_parts, concat_nodes = [], []
        if p0 > 0:
            fc_parts.append(f"[0:v]trim=start_frame=0:end_frame={p0},setpts=PTS-STARTPTS[vpre]")
            concat_nodes.append("[vpre]")
        fc_parts.append("[1:v]setpts=PTS-STARTPTS[vpatch]")
        concat_nodes.append("[vpatch]")
        if p1 + 1 < total_frames:
            fc_parts.append(f"[0:v]trim=start_frame={p1 + 1},setpts=PTS-STARTPTS[vpost]")
            concat_nodes.append("[vpost]")
        fc = ";".join(fc_parts) + f";{''.join(concat_nodes)}concat=n={len(concat_nodes)}:v=1:a=0[vout]"

        fcmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", abs_base, "-i", patch_mp4,
            "-filter_complex", fc,
            "-map", "[vout]", "-map", "0:a?",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-movflags", "+faststart",
            spliced_mp4,
        ]
        print(">>> Splicing frame-accurate patch back into video (audio bit-exact copy)...", flush=True)
        r2 = subprocess.run(fcmd)
        if r2.returncode != 0:
            sys.exit(r2.returncode)

        os.makedirs(os.path.dirname(abs_out), exist_ok=True)
        shutil.move(spliced_mp4, abs_out)
        print(json.dumps({"status": "PASS", "out": abs_out, "patched_frames": [p0, p1], "total_frames": total_frames}, ensure_ascii=False, indent=2))
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Fast JPEG-96 Remotion Renderer & 15s Surgical Frame Patcher")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_r = sub.add_parser("render", help="Fast JPEG-96 + ANGLE render with 16GB cross-window lock")
    p_r.add_argument("--project", required=True, help="Path to Remotion project root")
    p_r.add_argument("--entry", default="src/index.ts", help="Remotion entry file (default: src/index.ts)")
    p_r.add_argument("--comp", required=True, help="Composition ID")
    p_r.add_argument("--out", required=True, help="Output MP4 path")
    p_r.add_argument("--frames", default="", help="Optional frame range, e.g. 0-600")
    p_r.add_argument("--concurrency", type=int, default=3, help="Default 3 (optimal for 16GB RAM)")
    p_r.add_argument("--gl", default="angle", choices=["angle", "swangle", "vulkan", "opengl"])
    p_r.add_argument("--jpeg-quality", type=int, default=96)
    p_r.add_argument("--png", action="store_true", help="Only enable if alpha transparency is required")
    p_r.set_defaults(func=cmd_render)

    p_p = sub.add_parser("patch", help="15-second surgical local frame patch (no full re-render)")
    p_p.add_argument("--project", required=True, help="Path to Remotion project root")
    p_p.add_argument("--entry", default="src/index.ts")
    p_p.add_argument("--comp", required=True, help="Composition ID")
    p_p.add_argument("--base", required=True, help="Existing base MP4 path")
    p_p.add_argument("--start-frame", type=int, required=True)
    p_p.add_argument("--end-frame", type=int, required=True)
    p_p.add_argument("--pad", type=int, default=15, help="Buffer frames on both sides (default: 15)")
    p_p.add_argument("--gl", default="angle", choices=["angle", "swangle"])
    p_p.add_argument("--concurrency", type=int, default=2)
    p_p.add_argument("--jpeg-quality", type=int, default=96)
    p_p.add_argument("--out", help="Output MP4 path (omit to replace --base in place)")
    p_p.set_defaults(func=cmd_patch)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
