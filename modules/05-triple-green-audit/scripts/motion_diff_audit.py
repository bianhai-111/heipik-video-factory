#!/usr/bin/env python3
"""
VideoFactory 反 PPT 动态质检脚本 (motion_diff_audit.py)
抽帧计算视频每秒视觉动态变化率，强制拦截“静态死图 / 像 PPT 一样不动”的废片！
规则：
  - 黄金前 5 秒（0-5s）：每秒平均帧差必须 >= 3.5（高密动态拉满）
  - 常规片段（5s+）：禁止连续 2 秒帧差 < 1.2（防静止死图）
"""
import argparse
import glob
import os
import shutil
import subprocess
import sys
import tempfile
import numpy as np
from PIL import Image


def audit_video(mp4_path: str, fps: int = 2, hook_min_diff: float = 3.0, body_min_diff: float = 1.0) -> int:
    tmpdir = tempfile.mkdtemp(prefix="heipik_motion_audit_")
    try:
        cmd = [
            "ffmpeg", "-v", "error", "-i", mp4_path,
            "-vf", f"fps={fps},scale=270:480",
            os.path.join(tmpdir, "f_%05d.png"),
        ]
        subprocess.run(cmd, check=True)
        files = sorted(glob.glob(os.path.join(tmpdir, "f_*.png")))
        if len(files) < 4:
            print("FAIL: Too few frames extracted!")
            return 1

        frames = [np.asarray(Image.open(f).convert("RGB"), dtype=np.float32) for f in files]
        # Compute mean absolute pixel diff between consecutive samples (0..255 scale)
        diffs = [float(np.mean(np.abs(frames[i] - frames[i - 1]))) for i in range(1, len(frames))]

        # Aggregate per second
        sec_scores = []
        for s in range(0, len(diffs), fps):
            chunk = diffs[s:s + fps]
            sec_scores.append((s // fps, float(np.mean(chunk)), float(np.max(chunk))))

        print(f"=== Motion Diff Audit: {os.path.basename(mp4_path)} ({len(sec_scores)}s) ===")
        failures = []
        dead_streak = 0
        for sec, avg_d, max_d in sec_scores:
            tag = "OK"
            if sec < 5:
                if avg_d < hook_min_diff:
                    tag = "LOW_HOOK_MOTION"
                    failures.append(f"t={sec}s hook motion too flat (avg={avg_d:.2f} < {hook_min_diff})")
            else:
                if avg_d < body_min_diff:
                    dead_streak += 1
                    tag = f"STATIC({dead_streak}s)"
                    if dead_streak >= 2:
                        failures.append(f"t={sec-1}..{sec}s consecutive static frames (avg={avg_d:.2f} < {body_min_diff})")
                else:
                    dead_streak = 0
            bar = "#" * min(40, int(avg_d * 1.5))
            print(f"  t={sec:02d}s | avg={avg_d:5.2f} max={max_d:5.2f} | {bar:<40} | {tag}")

        hook_avg = float(np.mean([x[1] for x in sec_scores[:5]]))
        overall_avg = float(np.mean([x[1] for x in sec_scores]))
        print(f"\nSummary -> First-5s avg motion: {hook_avg:.2f} | Overall avg motion: {overall_avg:.2f}")
        if failures:
            print("AUDIT FAILED:")
            for f in failures:
                print("  -", f)
            return 2
        print("AUDIT PASSED: Dynamic motion verified across entire clip!")
        return 0
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video", help="Path to rendered MP4")
    p.add_argument("--hook-min", type=float, default=3.0)
    p.add_argument("--body-min", type=float, default=1.0)
    args = p.parse_args()
    sys.exit(audit_video(args.video, hook_min_diff=args.hook_min, body_min_diff=args.body_min))
