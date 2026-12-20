#!/usr/bin/env python3
"""
VideoFactory v7.2.1 反 PPT 动态（含均动量底线）+ 像素级死黑空洞双重硬质检脚本 (motion_diff_audit.py)
----------------------------------------------------------------------------------------
1. 帧间动态度门禁（彻底封杀“亮底静态双框 PPT + 白官网慢滚”伪动态！）：
   - 黄金前 5 秒（0-5s）：单秒帧差 >= 3.0，且前 5 秒平均帧差必须 >= 11.0（[LOW_HOOK_AVG_MOTION]）
   - 全片平均动量：全片平均帧差必须 >= 11.5（[LOW_OVERALL_MOTION]，落实现有 taste_redlines.md >=12 红线！）
   - 常规片段（5s+）：禁止连续 2 秒帧差 < 1.0（防静止死图）
2. 像素级死黑空洞硬门禁（专杀“16:9 横条嵌在 68% 死黑模糊底”伪动态废片！）：
   - 非 --allow-dark（04 暗金系）视频：
     * 前 10 秒死黑外围占比 > 50% → [HOOK_DARK_VOID] FAIL！
     * 任意位置连续 >= 7 秒上下外围全黑 → [CONSECUTIVE_DARK_VOID] FAIL！
     * 全片死黑外围占比 > 48% → [EXCESSIVE_DARK_VOID] FAIL！
3. 可选 --save-sheet <jpg>：零额外 FFmpeg 耗时，拼出 5×2 联系表供导演一眼验收构图饱满度与换景节奏。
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


def save_contact_sheet(files: list[str], out_path: str, cols: int = 5, rows: int = 2) -> None:
    """Build a crisp 5x2 contact sheet across the clip directly from extracted frames."""
    if not files:
        return
    total_slots = cols * rows
    pool = files[:min(len(files), 40)]  # at 2fps, 40 frames = 20s
    if len(pool) <= total_slots:
        chosen = pool
    else:
        idxs = [int(round(i * (len(pool) - 1) / (total_slots - 1))) for i in range(total_slots)]
        chosen = [pool[i] for i in idxs]

    im0 = Image.open(chosen[0]).convert("RGB")
    w, h = im0.size
    canvas = Image.new("RGB", (w * cols, h * rows), (12, 12, 16))
    for i, fp in enumerate(chosen[:total_slots]):
        im = Image.open(fp).convert("RGB")
        r, c = divmod(i, cols)
        canvas.paste(im, (c * w, r * h))
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    canvas.save(out_path, quality=90)


def audit_video(
    mp4_path: str,
    fps: int = 2,
    hook_min_diff: float = 3.0,
    body_min_diff: float = 1.0,
    hook_avg_min: float = 11.0,
    overall_avg_min: float = 11.5,
    allow_dark: bool = False,
    save_sheet: str | None = None,
) -> int:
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

        if save_sheet:
            save_contact_sheet(files, save_sheet)
            print(f"[ContactSheet] Saved 5x2 visual sheet -> {save_sheet}")

        frames = [np.asarray(Image.open(f).convert("RGB"), dtype=np.float32) for f in files]
        h_px = frames[0].shape[0]
        top_end = int(h_px * 0.22)
        bot_start = int(h_px * 0.56)

        diffs = [float(np.mean(np.abs(frames[i] - frames[i - 1]))) for i in range(1, len(frames))]

        sec_scores = []
        dark_flags = []
        for s in range(0, len(diffs), fps):
            chunk = diffs[s:s + fps]
            fr = frames[min(s, len(frames) - 1)]
            luma = 0.299 * fr[:, :, 0] + 0.587 * fr[:, :, 1] + 0.114 * fr[:, :, 2]
            t_l = float(np.mean(luma[:top_end, :]))
            b_l = float(np.mean(luma[bot_start:, :]))
            is_dark = (t_l < 75.0 and b_l < 75.0)
            dark_flags.append(is_dark)
            sec_scores.append((s // fps, float(np.mean(chunk)), float(np.max(chunk)), t_l, b_l, is_dark))

        print(f"=== Motion + Brightness Audit: {os.path.basename(mp4_path)} ({len(sec_scores)}s, allow_dark={allow_dark}) ===")
        failures = []
        dead_streak = 0
        dark_streak = 0
        max_dark_streak = 0

        for sec, avg_d, max_d, t_l, b_l, is_dark in sec_scores:
            tags = []
            if sec < 5:
                if avg_d < hook_min_diff:
                    tags.append("LOW_HOOK_MOTION")
                    failures.append(f"t={sec}s hook motion too flat (avg={avg_d:.2f} < {hook_min_diff})")
            else:
                if avg_d < body_min_diff:
                    dead_streak += 1
                    tags.append(f"STATIC({dead_streak}s)")
                    if dead_streak >= 2:
                        failures.append(f"t={sec-1}..{sec}s consecutive static frames (avg={avg_d:.2f} < {body_min_diff})")
                else:
                    dead_streak = 0

            if is_dark:
                dark_streak += 1
                max_dark_streak = max(max_dark_streak, dark_streak)
                tags.append(f"DARK_VOID({dark_streak}s)")
            else:
                dark_streak = 0

            tag_str = ",".join(tags) if tags else "OK"
            bar = "#" * min(32, int(avg_d * 1.2))
            print(f"  t={sec:02d}s | diff={avg_d:5.2f} | lum(T/B)={t_l:5.1f}/{b_l:5.1f} | {bar:<32} | {tag_str}")

        hook_avg = float(np.mean([x[1] for x in sec_scores[:5]]))
        overall_avg = float(np.mean([x[1] for x in sec_scores]))
        n_sec = max(1, len(dark_flags))
        overall_dark_pct = 100.0 * sum(dark_flags) / n_sec
        hook10_n = min(10, n_sec)
        hook10_dark_pct = 100.0 * sum(dark_flags[:hook10_n]) / hook10_n

        # v7.2.1 Average Motion Hard Floor (kills 7.06-style static light-mode PPT slides!)
        if len(sec_scores) >= 8:
            if hook_avg < hook_avg_min:
                failures.append(
                    f"[LOW_HOOK_AVG_MOTION] 前5秒平均动量={hook_avg:.2f} < {hook_avg_min:.1f}！"
                    "开头严重缺乏动效冲击（疑似纯白静态官网慢滚/无转场卡片PPT），必须加整屏撞色爆破、大幅推镜或高密语义动效！"
                )
            if overall_avg < overall_avg_min:
                failures.append(
                    f"[LOW_OVERALL_MOTION] 全片平均动量={overall_avg:.2f} < {overall_avg_min:.1f}！"
                    "全片画面过于静止像 PPT 翻页，请打断固定双框套壳、增加 TransitionSeries 空间转场、整屏换色与动态特写推拉！"
                )

        if not allow_dark:
            if hook10_dark_pct > 50.0:
                failures.append(
                    f"[HOOK_DARK_VOID] 前10秒外围死黑占比={hook10_dark_pct:.1f}% > 50%！"
                    "亮系栏目禁止前10秒死黑模糊底霸屏（若属04暗金系请显式加 --allow-dark）。"
                )
            if max_dark_streak >= 7:
                failures.append(
                    f"[CONSECUTIVE_DARK_VOID] 连续 {max_dark_streak}s 上下外围全黑 (>=7s)！"
                    "严禁连续复读 FullBleedCinemaStage 黑底横条套壳。"
                )
            if overall_dark_pct > 48.0:
                failures.append(
                    f"[EXCESSIVE_DARK_VOID] 全片外围死黑占比={overall_dark_pct:.1f}% > 48%！"
                    "违背 taste.md 明亮通透主基调，请切换亮底波普窗/海报级构图。"
                )

        print(
            f"\nSummary -> First-5s motion: {hook_avg:.2f} (min {hook_avg_min:.1f}) | "
            f"Overall motion: {overall_avg:.2f} (min {overall_avg_min:.1f}) | "
            f"DarkVoid(Hook10s/All/MaxStreak): {hook10_dark_pct:.1f}% / {overall_dark_pct:.1f}% / {max_dark_streak}s"
        )
        if failures:
            print("AUDIT FAILED:")
            for f in failures:
                print("  -", f)
            return 2
        print("AUDIT PASSED: Dynamic motion & bright-frame aesthetics verified!")
        return 0
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("video", help="Path to rendered MP4")
    p.add_argument("--hook-min", type=float, default=3.0)
    p.add_argument("--body-min", type=float, default=1.0)
    p.add_argument("--hook-avg-min", type=float, default=11.0, help="Min avg motion for first 5s (default 11.0)")
    p.add_argument("--overall-min", type=float, default=11.5, help="Min overall avg motion (default 11.5)")
    p.add_argument("--allow-dark", action="store_true", help="Disable bright-series dark-void rejection (use for Series 04 E_obsidian_gold)")
    p.add_argument("--save-sheet", default=None, help="Optional path to save a 5x2 contact sheet JPG")
    args = p.parse_args()
    sys.exit(
        audit_video(
            args.video,
            hook_min_diff=args.hook_min,
            body_min_diff=args.body_min,
            hook_avg_min=args.hook_avg_min,
            overall_avg_min=args.overall_min,
            allow_dark=args.allow_dark,
            save_sheet=args.save_sheet,
        )
    )
