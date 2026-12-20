#!/usr/bin/env python3
"""
15-second surgical frame-range patcher for Remotion renders (MIT License).
Re-renders only the specified --ranges "F0-F1,F2-F3" and splices them back
into the base MP4 while preserving the original audio track losslessly.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path


def parse_ranges(spec: str, total_frames: int) -> list[tuple[int, int]]:
    pairs: list[tuple[int, int]] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" not in part:
            raise ValueError(f"Invalid range '{part}', expected START-END")
        s_str, e_str = part.split("-", 1)
        start, end = int(s_str), int(e_str)
        if start < 0 or end < start or end >= total_frames:
            raise ValueError(f"Range {start}-{end} out of bounds [0, {total_frames - 1}]")
        pairs.append((start, end))
    pairs.sort()
    # Merge overlaps
    merged: list[tuple[int, int]] = []
    for s, e in merged_input(pairs):
        merged.append((s, e))
    return merged


def merged_input(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    for s, e in pairs:
        if out and s <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], e))
        else:
            out.append((s, e))
    return out


def probe_video(path: Path) -> tuple[int, float]:
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=nb_frames,r_frame_rate,duration",
        "-of", "json", str(path),
    ]
    data = json.loads(subprocess.check_output(cmd, text=True))
    stream = data["streams"][0]
    num, den = stream["r_frame_rate"].split("/")
    fps = float(num) / float(den)
    if stream.get("nb_frames") and stream["nb_frames"].isdigit():
        return int(stream["nb_frames"]), fps
    return int(round(float(stream["duration"]) * fps)), fps


def run(cmd: list[str]) -> None:
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Surgical frame-range patcher for Remotion MP4s")
    parser.add_argument("--comp", required=True, help="Remotion composition ID")
    parser.add_argument("--base", required=True, help="Path to existing full MP4")
    parser.add_argument("--ranges", required=True, help='Frame ranges e.g. "120-180,900-960"')
    parser.add_argument("--out", required=True, help="Output patched MP4 path")
    parser.add_argument("--entry", default="src/index.ts", help="Remotion entry file (default: src/index.ts)")
    parser.add_argument("--fps", type=float, default=30.0, help="Frames per second")
    parser.add_argument("--crf", type=int, default=16, help="x264 CRF quality (default: 16)")
    parser.add_argument("--concurrency", type=int, default=3, help="Remotion render concurrency")
    args = parser.parse_args()

    base = Path(args.base).resolve()
    out = Path(args.out).resolve()
    total_frames, detected_fps = probe_video(base)
    fps = args.fps or detected_fps
    ranges = parse_ranges(args.ranges, total_frames)
    print(f"Base: {base} ({total_frames} frames @ {fps:.2f}fps) | Patching: {ranges}")

    with tempfile.TemporaryDirectory(prefix="remotion_patch_") as tmp_str:
        tmp = Path(tmp_str)
        segments: list[Path] = []
        cursor = 0
        for idx, (s, e) in enumerate(ranges):
            if cursor < s:
                seg_keep = tmp / f"keep_{idx}.mp4"
                t0 = cursor / fps
                dur = (s - cursor) / fps
                run([
                    "ffmpeg", "-y", "-ss", f"{t0:.6f}", "-t", f"{dur:.6f}", "-i", str(base),
                    "-an", "-c:v", "libx264", "-preset", "fast", "-crf", str(args.crf),
                    "-pix_fmt", "yuv420p", "-r", str(int(round(fps))), str(seg_keep),
                ])
                segments.append(seg_keep)

            patch_mp4 = tmp / f"patch_{idx}.mp4"
            run([
                "npx", "remotion", "render", args.entry, args.comp, str(patch_mp4),
                f"--frames={s}-{e}", f"--concurrency={args.concurrency}",
                "--image-format=jpeg", "--jpeg-quality=96", "--muted",
            ])
            patch_norm = tmp / f"patch_{idx}_norm.mp4"
            run([
                "ffmpeg", "-y", "-i", str(patch_mp4), "-an",
                "-c:v", "libx264", "-preset", "fast", "-crf", str(args.crf),
                "-pix_fmt", "yuv420p", "-r", str(int(round(fps))), str(patch_norm),
            ])
            segments.append(patch_norm)
            cursor = e + 1

        if cursor < total_frames:
            seg_tail = tmp / "keep_tail.mp4"
            t0 = cursor / fps
            run([
                "ffmpeg", "-y", "-ss", f"{t0:.6f}", "-i", str(base),
                "-an", "-c:v", "libx264", "-preset", "fast", "-crf", str(args.crf),
                "-pix_fmt", "yuv420p", "-r", str(int(round(fps))), str(seg_tail),
            ])
            segments.append(seg_tail)

        concat_txt = tmp / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p}'" for p in segments) + "\n", encoding="utf-8")
        out.parent.mkdir(parents=True, exist_ok=True)
        run([
            "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-i", str(base), "-map", "0:v:0", "-map", "1:a:0?",
            "-c:v", "copy", "-c:a", "copy", "-shortest", str(out),
        ])
    print(f"✅ Patched MP4 written to: {out}")


if __name__ == "__main__":
    main()
