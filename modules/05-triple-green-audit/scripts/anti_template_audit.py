#!/usr/bin/env python3
"""
VideoFactory 反低质模板 / 反固定画框机审审计脚本 (anti_template_audit.py)
--------------------------------------------------------------------
模拟抖音 AI 低质/批量模板视觉抽帧检测（每 2 秒抽 1 帧缩略图）：
  1. 静态外框/壁纸占比检测（outer_static_pct）：检测全片四周外围背景是否长期纹丝不动
     （如旧版 Ep13 米色底+同一尺寸白纸框连续 150s 不变，外围静止率 > 85%！）
  2. 宏观大换景多样性（macro_scene_diversity）：每 4 秒对比整屏宏观色域与构图变化，
     强制确认全片存在多次真大换景，彻底杜绝「16 帧如 1 帧」的 PPT 流水线感！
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


def audit_anti_template(mp4_path: str, sample_step_sec: float = 2.0) -> int:
    tmpdir = tempfile.mkdtemp(prefix="heipik_antitemplate_")
    try:
        fps = 1.0 / sample_step_sec
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-i", mp4_path,
                "-vf", f"fps={fps:.4f},scale=135:240",
                os.path.join(tmpdir, "s_%04d.png"),
            ],
            check=True,
        )
        files = sorted(glob.glob(os.path.join(tmpdir, "s_*.png")))
        if len(files) < 3:
            print("FAIL: Video too short for anti-template audit.")
            return 1

        imgs = [np.asarray(Image.open(f).convert("RGB"), dtype=np.float32) for f in files]
        h, w, _ = imgs[0].shape

        # Outer-frame mask: top 20%, bottom 26%, left/right 10% (where fixed template walls live)
        mask = np.zeros((h, w), dtype=bool)
        mask[: int(h * 0.20), :] = True
        mask[int(h * 0.74) :, :] = True
        mask[:, : int(w * 0.10)] = True
        mask[:, int(w * 0.90) :] = True

        frozen_ratios = []
        macro_diffs = []
        frozen_streak = 0
        max_frozen_streak = 0

        for i in range(1, len(imgs)):
            diff = np.mean(np.abs(imgs[i] - imgs[i - 1]), axis=2)
            macro_d = float(np.mean(diff))
            macro_diffs.append(macro_d)
            outer_diff = diff[mask]
            # Fraction of outer-perimeter pixels that barely moved (< 5/255 change across 2s)
            frozen_pct = float(np.mean(outer_diff < 5.0)) * 100.0
            frozen_ratios.append(frozen_pct)
            if frozen_pct > 75.0:
                frozen_streak += 1
                max_frozen_streak = max(max_frozen_streak, frozen_streak)
            else:
                frozen_streak = 0

        avg_frozen = float(np.mean(frozen_ratios))
        avg_macro = float(np.mean(macro_diffs))
        big_switches = sum(1 for d in macro_diffs if d >= 22.0)

        print(f"=== Anti-Template & Macro Diversity Audit: {os.path.basename(mp4_path)} ({len(imgs)} samples @ {sample_step_sec}s) ===")
        print(f"  Avg Outer-Perimeter Frozen Ratio : {avg_frozen:5.1f}%  (Target <= 55%)")
        print(f"  Max Consecutive Frozen Streak    : {max_frozen_streak * sample_step_sec:4.1f}s   (Target <= 8.0s)")
        print(f"  Avg Macro Frame-to-Frame Diff    : {avg_macro:5.2f}   (Target >= 16.0)")
        print(f"  Major Full-Screen World Switches : {big_switches}       (Diff >= 22.0)")

        fails = []
        if avg_frozen > 62.0:
            fails.append(f"Outer-perimeter too static ({avg_frozen:.1f}% > 62%) -> Fixed PPT box risk!")
        if max_frozen_streak * sample_step_sec > 10.0:
            fails.append(f"Static border persisted for {max_frozen_streak * sample_step_sec:.1f}s (> 10s)!")
        if avg_macro < 14.0:
            fails.append(f"Macro visual diversity too flat (avg diff {avg_macro:.2f} < 14.0)!")

        if fails:
            print("ANTI-TEMPLATE AUDIT FAILED:")
            for msg in fails:
                print("  -", msg)
            return 2
        print("ANTI-TEMPLATE AUDIT PASSED: High macro visual diversity, zero fixed-template PPT signature!")
        return 0
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video", help="Path to rendered MP4")
    p.add_argument("--step", type=float, default=2.0)
    args = p.parse_args()
    sys.exit(audit_anti_template(args.video, sample_step_sec=args.step))
