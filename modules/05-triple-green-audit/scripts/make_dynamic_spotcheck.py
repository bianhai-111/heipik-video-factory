#!/usr/bin/env python3
"""
VideoFactory v3.0 · Mid/Back-Half 28s Dynamic Spotcheck Reel Builder (make_dynamic_spotcheck.py)
------------------------------------------------------------------------------------------------
Solves the "blind spot of static screenshots":
Even when an AI checks a 16-frame static contact sheet, it cannot see whether seconds 30..210
are frozen text PPT cards or smooth kinetic motion.

This script evenly samples N short clips (default: 10 x 2.8s = 28s) across 14%–94% of any
rendered MP4 and packs them into a tiny 360p MP4 (~1.5 MB) so a multimodal AI (or human)
can watch the REAL motion & audio cadence across the entire mid/back half in seconds!

Usage:
  python3 make_dynamic_spotcheck.py --in ./output/final.mp4 [--out ./output/_dynamic_spotcheck_360p.mp4]
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys


def build_spotcheck(in_mp4: str, out_mp4: str, clips: int = 10, clip_len: float = 2.8, width: int = 360) -> dict:
    abs_in = os.path.abspath(in_mp4)
    if not os.path.isfile(abs_in):
        raise FileNotFoundError(f"Input MP4 not found: {abs_in}")

    dur_s = float(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                abs_in,
            ],
            text=True,
        ).strip()
    )
    if dur_s < 15.0:
        return {"status": "SKIPPED", "reason": f"Video too short ({dur_s:.1f}s < 15s); watch full clip directly."}

    n_clips = max(3, min(clips, int(dur_s // (clip_len + 1.0))))
    starts = [round(dur_s * (0.14 + 0.80 * i / max(1, n_clips - 1)), 2) for i in range(n_clips)]

    # Probe whether input has an audio stream
    has_audio = bool(
        subprocess.check_output(
            ["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", abs_in],
            text=True,
        ).strip()
    )

    fc_parts = []
    concat_in = []
    for idx, st in enumerate(starts):
        end_t = min(dur_s - 0.1, st + clip_len)
        fc_parts.append(f"[0:v]trim={st}:{end_t:.2f},setpts=PTS-STARTPTS,scale={width}:-2[v{idx}];")
        if has_audio:
            fc_parts.append(f"[0:a]atrim={st}:{end_t:.2f},asetpts=PTS-STARTPTS[a{idx}];")
            concat_in.append(f"[v{idx}][a{idx}]")
        else:
            concat_in.append(f"[v{idx}]")

    if has_audio:
        fc = "".join(fc_parts) + "".join(concat_in) + f"concat=n={n_clips}:v=1:a=1[vo][ao]"
        cmd = [
            "ffmpeg", "-y", "-v", "error", "-i", abs_in,
            "-filter_complex", fc,
            "-map", "[vo]", "-map", "[ao]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "96k",
            out_mp4,
        ]
    else:
        fc = "".join(fc_parts) + "".join(concat_in) + f"concat=n={n_clips}:v=1:a=0[vo]"
        cmd = [
            "ffmpeg", "-y", "-v", "error", "-i", abs_in,
            "-filter_complex", fc,
            "-map", "[vo]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p",
            out_mp4,
        ]

    os.makedirs(os.path.dirname(os.path.abspath(out_mp4)), exist_ok=True)
    subprocess.run(cmd, check=True)
    size_mb = round(os.path.getsize(out_mp4) / (1024 * 1024), 2)
    return {
        "status": "PASS",
        "source_duration_sec": round(dur_s, 2),
        "spotcheck_video_path": os.path.abspath(out_mp4),
        "size_mb": size_mb,
        "sampled_timestamps_sec": starts,
        "clips": n_clips,
        "clip_len_sec": clip_len,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Build compact 360p mid/back-half dynamic spotcheck reel")
    ap.add_argument("--in", dest="in_mp4", required=True, help="Rendered full MP4 path")
    ap.add_argument("--out", default="", help="Output spotcheck MP4 path (default: sibling _dynamic_spotcheck_360p.mp4)")
    ap.add_argument("--clips", type=int, default=10, help="Number of sampled clips (default: 10)")
    ap.add_argument("--clip-len", type=float, default=2.8, help="Duration of each sampled clip in seconds (default: 2.8)")
    ap.add_argument("--width", type=int, default=360, help="Output video width in px (default: 360)")
    args = ap.parse_args()

    out_mp4 = args.out or os.path.join(os.path.dirname(os.path.abspath(args.in_mp4)), "_dynamic_spotcheck_360p.mp4")
    rep = build_spotcheck(args.in_mp4, out_mp4, args.clips, args.clip_len, args.width)
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
