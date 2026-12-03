#!/usr/bin/env python3
"""
VideoFactory · 全片 0 闪屏 / 0 花屏 / 0 GPU 掉块逐帧自动审计工具 (glitch_frame_audit.py)
---------------------------------------------------------------------------------
检测并拦截无头 Chromium/Remotion 渲染中偶发的 3 类致命视觉瑕疵：
  1. 空白/单色闪帧（Blank Flash）：某帧空间标准差骤降（如掉成纯背景色）
  2. 孤立 1–2 帧跳针/GPU 掉块（Isolated Spike）：frame[i] 与 frame[i-1]、frame[i+1]
     同时剧烈跳变，但 frame[i-1] 与 frame[i+1] 几乎一致（典型 1 帧白闪/半屏缺失块/花屏）
  3. 局部矩形色块缺失（Half-Tile Dropout）：同上被隔离跳变精准捕获！

用法：
  python3 glitch_frame_audit.py <video.mp4>
退出码：0 = PASS（全片 0 异常），2 = FAIL（检出异常帧并打印精确帧号与时间戳）
"""
import subprocess
import sys
import numpy as np


def audit_video(mp4_path: str) -> int:
    W, H = 90, 160
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", mp4_path,
        "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"
    ])
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W, 3).astype(np.float32)
    n = len(frames)
    if n < 5:
        print(f"[ERR] Video too short ({n} frames)")
        return 2

    # 1. Detect blank/flat frames relative to rolling neighborhood (so intentional solid dark/bright titles don't false-positive unless they're isolated 1-3 frame drops!)
    stds = np.std(frames, axis=(1, 2, 3))
    blank_hits = []
    for i in range(1, n - 1):
        if stds[i] < 13.0 and (stds[i - 1] > 18.0 or stds[i + 1] > 18.0):
            blank_hits.append((i, i / 30.0, float(stds[i])))

    # 2. Detect isolated 1-frame spikes (flash / GPU tile dropout / texture corruption)
    d_prev = np.mean(np.abs(frames[1:] - frames[:-1]), axis=(1, 2, 3))
    spike_1 = []
    for i in range(1, n - 1):
        dp = float(d_prev[i - 1])
        dn = float(d_prev[i])
        d_skip = float(np.mean(np.abs(frames[i + 1] - frames[i - 1])))
        if dp > 10.5 and dn > 10.5 and d_skip < min(dp, dn) * 0.65:
            spike_1.append((i, i / 30.0, dp, dn, d_skip))

    # 3. Detect isolated 2-frame bursts (e.g., blank frame + half-missing tile next frame!)
    spike_2 = []
    for i in range(1, n - 2):
        d_in = float(d_prev[i - 1])
        d_out = float(d_prev[i + 1])
        d_skip2 = float(np.mean(np.abs(frames[i + 2] - frames[i - 1])))
        if d_in > 13.0 and d_out > 13.0 and d_skip2 < min(d_in, d_out) * 0.55:
            spike_2.append((i, i / 30.0, d_in, d_out, d_skip2))

    print(f"=== Glitch / Flash Frame Audit: {mp4_path} ({n} frames / {n/30:.2f}s) ===")
    print(f"  Blank flash drops   : {len(blank_hits)}")
    for b in blank_hits[:10]:
        print(f"    -> frame={b[0]:4d} (t={b[1]:6.2f}s) std={b[2]:.2f}")
    print(f"  1-frame spike/tile  : {len(spike_1)}")
    for s in spike_1[:10]:
        print(f"    -> frame={s[0]:4d} (t={s[1]:6.2f}s) in={s[2]:.1f} out={s[3]:.1f} skip={s[4]:.1f}")
    print(f"  2-frame spike/tile  : {len(spike_2)}")
    for s in spike_2[:10]:
        print(f"    -> frame={s[0]:4d}-{s[0]+1} (t={s[1]:6.2f}s) in={s[2]:.1f} out={s[3]:.1f} skip2={s[4]:.1f}")

    if blank_hits or spike_1 or spike_2:
        print("GLITCH AUDIT FAILED: Visual flash / GPU tile corruption detected!")
        return 2
    print("GLITCH AUDIT PASSED: Zero blank flashes, zero isolated tile glitches across entire video!")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 glitch_frame_audit.py <video.mp4>")
        sys.exit(1)
    sys.exit(audit_video(sys.argv[1]))
