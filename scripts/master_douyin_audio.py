#!/usr/bin/env python3
"""
黑皮K 5.1 通用抖音贴耳高响度口播母带处理器 (master_douyin_audio.py)

5.1 升级核心（基于 8 位百万～千万级男博主实测频谱对齐）：
  - 默认 `--mode vo` 升级为【08 黄金平衡版 B · SM7B 大振膜磁感贴耳链】（对标何同学 / Fireship）：
    Chest(80-250Hz)≈-3.8dB | Boxy≈-5.1dB | Pres(2-5kHz)≈-14.6dB | Bril(5-10kHz)≈-20.3dB | Warm-Pres≈+10.8dB
    完整保留男声胸腔磁感厚度，克制 2-5kHz 防刺耳，仅用丝滑 aexciter 补 7.5-16.5kHz 清晰空气边！
  - 可选 `--profile balanced`（07 黄金平衡版 A · 对标影视飓风均衡清透）或 `--profile legacy-moss`（仅兼容旧 MOSS-TTS）。

本脚本提供标准管线：
  1) `--mode vo`     : 干人声广播贴耳处理（默认 `--profile sm7b`，支持 `--trim-silence` 与 `--speed 1.10`）
  2) `--mode master` : 对已完成混音的 WAV/MP4 执行两遍精确抖音热母带（70Hz 低切 + 精确 two-pass loudnorm 至 -11.5 LUFS / -0.8 dBTP）
  3) `--mode remux`  : 无损视频流 (`-c:v copy`) 极速热替换 MP4 音轨
  4) `--mode boost-mp4` : 一键拉响成品 MP4 音轨

用法示例：
  python3 master_douyin_audio.py --mode vo --in vo_raw.wav --out vo_sm7b.wav --trim-silence --speed 1.10
  python3 master_douyin_audio.py --mode master --in premix.wav --out master_douyin.wav --target-lufs -11.5
  python3 master_douyin_audio.py --mode remux --video in.mp4 --audio master_douyin.wav --out out.mp4
"""
import argparse
import json
import os
import re
import subprocess
import tempfile


# 黑皮K 5.1 全局默认（08 黄金平衡版 B · 对标何同学 / Fireship · SM7B 大振膜磁感贴耳）
VO_SM7B_CHAIN = (
    "aresample=48000,"
    "highpass=f=72,"
    "equalizer=f=145:width_type=o:width=1.2:g=3.6,"
    "equalizer=f=370:width_type=o:width=1.1:g=-1.2,"
    "equalizer=f=1100:width_type=o:width=1.4:g=-1.8,"
    "equalizer=f=3100:width_type=o:width=1.4:g=-2.6,"
    "equalizer=f=6800:width_type=o:width=1.3:g=-1.4,"
    "aexciter=level_in=1:level_out=1:amount=0.80:drive=3.2:blend=0:freq=7500:ceil=16500,"
    "deesser=i=0.25:m=0.5:f=0.5:s=o,"
    "acompressor=threshold=-17dB:ratio=2.1:attack=8:release=75:makeup=1.4,"
    "alimiter=limit=0.90:attack=3:release=35"
)

# 可选：07 黄金平衡版 A（对标影视飓风均衡清透）
VO_BALANCED_CHAIN = (
    "aresample=48000,"
    "highpass=f=78,"
    "equalizer=f=150:width_type=o:width=1.2:g=2.2,"
    "equalizer=f=360:width_type=o:width=1.1:g=-0.8,"
    "equalizer=f=1100:width_type=o:width=1.4:g=-1.5,"
    "equalizer=f=3100:width_type=o:width=1.4:g=-1.8,"
    "equalizer=f=6800:width_type=o:width=1.3:g=-1.0,"
    "aexciter=level_in=1:level_out=1:amount=0.75:drive=3.2:blend=0:freq=7200:ceil=16000,"
    "deesser=i=0.22:m=0.5:f=0.5:s=o,"
    "acompressor=threshold=-17dB:ratio=2.1:attack=8:release=75:makeup=1.4,"
    "alimiter=limit=0.90:attack=3:release=35"
)

# 兼容旧 3.4 MOSS-TTS 历史工程
VO_LEGACY_MOSS_CHAIN = (
    "highpass=f=85,"
    "equalizer=f=220:width_type=o:width=1.2:g=-2.0,"
    "equalizer=f=2800:width_type=o:width=1.4:g=3.2,"
    "treble=g=1.8:f=5500:t=s,"
    "acompressor=threshold=-18dB:ratio=3.2:attack=6:release=80:makeup=3.0,"
    "alimiter=limit=0.88:attack=3:release=40"
)

VO_PROFILES = {
    "sm7b": VO_SM7B_CHAIN,
    "balanced": VO_BALANCED_CHAIN,
    "legacy-moss": VO_LEGACY_MOSS_CHAIN,
}
VO_FILTER_CHAIN = VO_SM7B_CHAIN


def two_pass_loudnorm(
    in_path: str,
    out_path: str,
    target_i: float = -11.5,
    target_tp: float = -0.8,
    target_lra: float = 5.5,
    pre_filter: str = "",
) -> dict:
    """Exact EBU R128 two-pass linear loudnorm so Integrated LUFS & True Peak hit target cleanly."""
    pf = (pre_filter.rstrip(",") + ",") if pre_filter else ""
    pass1_af = f"{pf}loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:print_format=json"
    p1 = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", in_path, "-af", pass1_af, "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=True,
    )
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", p1.stderr, re.DOTALL)
    if not m:
        raise RuntimeError(f"Failed to parse loudnorm pass1 JSON:\n{p1.stderr[-600:]}")
    stats = json.loads(m.group(0))

    pass2_af = (
        f"{pf}loudnorm=I={target_i}:TP={target_tp}:LRA={target_lra}:"
        f"measured_I={stats['input_i']}:measured_TP={stats['input_tp']}:"
        f"measured_LRA={stats['input_lra']}:measured_thresh={stats['input_thresh']}:"
        f"offset={stats['target_offset']}:linear=true:print_format=summary"
    )
    p2 = subprocess.run(
        ["ffmpeg", "-y", "-hide_banner", "-i", in_path, "-af", pass2_af, "-ar", "48000", "-ac", "2", out_path],
        capture_output=True,
        text=True,
        check=True,
    )
    out_i = re.search(r"Output Integrated:\s+([-\d.]+)", p2.stderr)
    out_tp = re.search(r"Output True Peak:\s+([-\d.]+)", p2.stderr)
    out_lra = re.search(r"Output LRA:\s+([-\d.]+)", p2.stderr)
    return {
        "in_i": stats["input_i"],
        "in_tp": stats["input_tp"],
        "out_i": out_i.group(1) if out_i else "?",
        "out_tp": out_tp.group(1) if out_tp else "?",
        "out_lra": out_lra.group(1) if out_lra else "?",
    }


def main():
    ap = argparse.ArgumentParser(description="黑皮K 5.1 抖音高响度 SM7B 磁感贴耳母带处理器")
    ap.add_argument("--mode", choices=["vo", "vo-sm7b", "master", "remux", "boost-mp4"], required=True)
    ap.add_argument("--profile", choices=["sm7b", "balanced", "legacy-moss"], default="sm7b", help="VO EQ profile (default: sm7b = 08 黄金平衡版 B)")
    ap.add_argument("--speed", type=float, default=1.0, help="Optional tempo multiplier for --mode vo (e.g., 1.10)")
    ap.add_argument("--trim-silence", action="store_true", help="Tighten inter-sentence pauses (>0.18s) before EQ")
    ap.add_argument("--in", dest="in_path", help="Input audio or mp4 path")
    ap.add_argument("--video", help="Input video path (for remux)")
    ap.add_argument("--audio", help="Input mastered wav path (for remux)")
    ap.add_argument("--out", required=True, help="Output file path")
    ap.add_argument("--target-lufs", type=float, default=-11.5, help="Target Integrated LUFS (default -11.5 for Douyin)")
    ap.add_argument("--target-tp", type=float, default=-0.8, help="Target True Peak dBTP (default -0.8)")
    ap.add_argument("--pre-eq", action="store_true", help="Apply gentle mobile-speaker clarity EQ + light compression before loudnorm (disabled by default to preserve SM7B curve)")
    args = ap.parse_args()

    if args.mode in ("vo", "vo-sm7b"):
        profile = "sm7b" if args.mode == "vo-sm7b" else args.profile
        parts = []
        if args.trim_silence:
            parts.append("silenceremove=stop_periods=-1:stop_duration=0.18:stop_threshold=-36dB")
        if abs(args.speed - 1.0) > 1e-3:
            parts.append(f"atempo={args.speed:.3f}")
        parts.append(VO_PROFILES[profile])
        chain = ",".join(parts)
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", args.in_path, "-af", chain, "-ar", "48000", "-ac", "1", args.out],
            check=True,
        )
        print(f"[VO Broadcast Chain OK | profile={profile} speed={args.speed:.2f}x] -> {args.out}")
        return

    if args.mode == "master":
        pre = (
            "highpass=f=75,"
            "equalizer=f=220:width_type=o:width=1.2:g=-1.5,"
            "equalizer=f=2800:width_type=o:width=1.4:g=2.4,"
            "acompressor=threshold=-16dB:ratio=2.4:attack=8:release=90:makeup=1.5"
            if args.pre_eq
            else "highpass=f=70"
        )
        res = two_pass_loudnorm(args.in_path, args.out, args.target_lufs, args.target_tp, 5.5, pre)
        print(
            f"[Master OK] In: {res['in_i']} LUFS ({res['in_tp']} dBTP) -> "
            f"Out: {res['out_i']} LUFS | TP: {res['out_tp']} dBTP | LRA: {res['out_lra']} LU -> {args.out}"
        )
        return

    if args.mode == "remux":
        tmp_out = args.out + ".tmp.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-v", "error",
                "-i", args.video, "-i", args.audio,
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                "-movflags", "+faststart", "-shortest", tmp_out,
            ],
            check=True,
        )
        os.replace(tmp_out, args.out)
        print(f"[Lossless Video Remux OK] -> {args.out}")
        return

    if args.mode == "boost-mp4":
        with tempfile.TemporaryDirectory() as td:
            wav = os.path.join(td, "master.wav")
            pre = (
                "highpass=f=75,"
                "equalizer=f=220:width_type=o:width=1.2:g=-1.5,"
                "equalizer=f=2800:width_type=o:width=1.4:g=2.8,"
                "treble=g=1.4:f=5500:t=s,"
                "acompressor=threshold=-16dB:ratio=2.6:attack=8:release=90:makeup=2.0"
            )
            res = two_pass_loudnorm(args.in_path, wav, args.target_lufs, args.target_tp, 5.5, pre)
            tmp_out = args.out + ".tmp.mp4"
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error",
                    "-i", args.in_path, "-i", wav,
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-shortest", tmp_out,
                ],
                check=True,
            )
            os.replace(tmp_out, args.out)
            print(
                f"[Boost-MP4 OK] In: {res['in_i']} LUFS -> Out: {res['out_i']} LUFS | "
                f"TP: {res['out_tp']} dBTP | LRA: {res['out_lra']} LU -> {args.out}"
            )


if __name__ == "__main__":
    main()
