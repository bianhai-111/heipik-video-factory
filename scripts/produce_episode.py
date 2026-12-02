#!/usr/bin/env python3
"""
黑皮K 5.8 · 全链路一键原子总控脚本 (produce_episode.py)
-----------------------------------------------------
核心价值（省 60%–75% Token + 严格 16GB 单进程顺序执行防爆内存 + 零质量打折）：
  将过去分散在 12–15 次大模型手动调用的机械步骤压缩为 3 条确定性原子命令，
  每阶段结束后自动释放全部进程内存再进入下一阶段！

三大原子命令：
  1. audio : IndexTTS-2(SM7B) 配音 -> 释放 6.5GB 内存 -> Whisper Metal+声学自动听检 -> 可选热母带混音
     python3 produce_episode.py audio --script script_av.json --out-dir ./audio [--only-20s] [--skip-qa]

  2. check : 静态字幕/合规校验 + 10秒预检静帧(含抖音安全区红框联系表) -> 大模型只读 1 张图即可放行
     python3 produce_episode.py check --comp <CompId> --tsx <Comp.tsx> --out-dir ./preflight --frames "0,45,90,..." [--title "..."] [--compliance file1 file2]

  3. ship  : 唯一一次 PNG+ANGLE 渲染（支持 --preview-20s 同源只渲 0-600 帧，彻底废除两份 TSX！）
             -> 自动串跑 motion_diff + glitch_frame + anti_template 三重审计
             -> 可选渲染 3:4 & 4:3 双封面 -> 自动拷贝到桌面栏目目录 -> 可选自动清理测试样片
     python3 produce_episode.py ship --comp <CompId> --out ./final.mp4 [--preview-20s] [--desktop-dir "${HEIPIK_DESKTOP_OUT:-./output/desktop}/..."] [--cover-3x4 Comp34] [--cover-4x3 Comp43] [--cleanup-extras]
"""
import argparse
import json
import os
import shutil
import subprocess
import sys

STUDIO_ROOT = "${HEIPIK_STUDIO_ROOT:-./heipik-studio}"
SCRIPTS = os.path.join(STUDIO_ROOT, "pipeline", "scripts")
MOTION_DIR = os.path.join(STUDIO_ROOT, "motion-engine")


def run_step(label: str, cmd: list, cwd: str = None, allow_fail: bool = False):
    print(f"\n>>> [{label}] {' '.join(cmd)}", flush=True)
    p = subprocess.run(cmd, cwd=cwd, text=True, capture_output=True)
    if p.stdout:
        print(p.stdout[-2500:], flush=True)
    if p.stderr:
        print(p.stderr[-1500:], file=sys.stderr, flush=True)
    ok = (p.returncode == 0)
    if not ok and not allow_fail:
        print(f"!!! STEP FAILED: {label} (exit={p.returncode})", file=sys.stderr)
    return {"step": label, "ok": ok, "exit_code": p.returncode, "stdout_tail": p.stdout[-1200:], "stderr_tail": p.stderr[-800:]}


def cmd_audio(args):
    report = {"mode": "audio", "steps": []}
    os.makedirs(args.out_dir, exist_ok=True)
    # 1. Synthesize voice with heipik_voice_v2.py (SM7B 08B, exits & frees 100% IndexTTS-2 RAM on completion)
    vcmd = ["python3", os.path.join(SCRIPTS, "heipik_voice_v2.py"), "--script", args.script, "--out-dir", args.out_dir]
    if args.only_20s:
        vcmd.append("--only-20s")
    if args.regen:
        vcmd.extend(["--regen", args.regen])
    s1 = run_step("1_voice_sm7b", vcmd)
    report["steps"].append(s1)
    if not s1["ok"]:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        sys.exit(s1["exit_code"])

    # 2. Automatic low-RAM Whisper + acoustic QA (runs ONLY after step 1 freed RAM, shares fcntl lock)
    if not args.skip_qa:
        qa_json = os.path.join(args.out_dir, "_voice_qa_report.json")
        qcmd = [
            "python3", os.path.join(SCRIPTS, "qa_voice_auto.py"),
            "--script", args.script, "--audio-dir", args.out_dir, "--out-json", qa_json,
        ]
        s2 = run_step("2_voice_qa_auto", qcmd, allow_fail=True)
        report["steps"].append(s2)
        report["qa_report_path"] = qa_json
        if os.path.exists(qa_json):
            try:
                report["qa_summary"] = json.load(open(qa_json, encoding="utf-8")).get("summary", {})
            except Exception:
                pass

    # 3. Optional master mix if BGM file provided
    vo_master = os.path.join(args.out_dir, "voiceover_master.wav")
    if args.bgm and os.path.exists(vo_master):
        master_out = args.master_out or os.path.join(args.out_dir, "final_master_lufs115.wav")
        mcmd = [
            "python3", os.path.join(SCRIPTS, "master_douyin_audio.py"),
            "--mode", "master", "--vo", vo_master, "--bgm", args.bgm, "--out", master_out,
        ]
        s3 = run_step("3_douyin_hot_master", mcmd)
        report["steps"].append(s3)
        report["master_audio"] = master_out

    flagged = report.get("qa_summary", {}).get("flagged_count", 0)
    report["status"] = "PASS" if (all(s["ok"] for s in report["steps"] if s["step"] != "2_voice_qa_auto") and flagged == 0) else "CHECK_FLAGGED"
    print("\n=== PRODUCE_AUDIO_SUMMARY ===")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if report["status"] == "PASS" else 2)


def cmd_check(args):
    report = {"mode": "check", "steps": []}
    # 1. Static subtitle & compliance lint
    lcmd = ["python3", os.path.join(SCRIPTS, "lint_subtitles.py")]
    if args.tsx:
        lcmd.extend(["--tsx", args.tsx])
    if args.title:
        lcmd.extend(["--title", args.title])
    if args.compliance:
        lcmd.append("--compliance")
        lcmd.extend(args.compliance)
    s1 = run_step("1_lint_subtitles_compliance", lcmd, allow_fail=True)
    report["steps"].append(s1)

    # 2. Fast preflight stills + Douyin red safe-zone contact sheet
    os.makedirs(args.out_dir, exist_ok=True)
    pcmd = ["node", os.path.join(SCRIPTS, "preflight_stills.mjs"), args.comp, args.out_dir, args.frames, "--safe-zone"]
    s2 = run_step("2_preflight_stills_contact_sheet", pcmd, cwd=MOTION_DIR)
    report["steps"].append(s2)

    sheet = os.path.join(args.out_dir, "_contact_sheet.jpg")
    report["contact_sheet"] = sheet if os.path.exists(sheet) else None
    report["status"] = "PASS" if all(s["ok"] for s in report["steps"]) else "FAIL"
    print("\n=== PRODUCE_CHECK_SUMMARY ===")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if report["status"] == "PASS" else 2)


def cmd_ship(args):
    report = {"mode": "ship", "preview_20s": args.preview_20s, "steps": []}
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)

    # 1. Single Remotion render (PNG + ANGLE + concurrency=4 -> 0 glitch & 16GB RAM safe!)
    # Preview 20s shares EXACT SAME composition with --frames=0-600 (eliminates duplicate TSX!)
    rcmd = [
        "npx", "remotion", "render", "src/index.ts", args.comp, os.path.abspath(args.out),
        "--image-format=png", "--gl=angle", f"--concurrency={args.concurrency}",
    ]
    if args.preview_20s:
        rcmd.append(f"--frames=0-{args.preview_frames}")
    s1 = run_step("1_remotion_render_png_angle", rcmd, cwd=MOTION_DIR)
    report["steps"].append(s1)
    if not s1["ok"]:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        sys.exit(s1["exit_code"])

    # 2. Triple Automated Visual Quality Audit (sequential, low RAM, zero compromise!)
    s2 = run_step("2_motion_diff_audit", ["python3", os.path.join(SCRIPTS, "motion_diff_audit.py"), os.path.abspath(args.out)], allow_fail=True)
    report["steps"].append(s2)

    s3 = run_step("3_glitch_frame_audit", ["python3", os.path.join(SCRIPTS, "glitch_frame_audit.py"), os.path.abspath(args.out)], allow_fail=True)
    report["steps"].append(s3)

    if not args.preview_20s and not args.skip_anti_template:
        s4 = run_step("4_anti_template_audit", ["python3", os.path.join(SCRIPTS, "anti_template_audit.py"), os.path.abspath(args.out)], allow_fail=True)
        report["steps"].append(s4)

    # 3. Optional 3:4 & 4:3 covers (only in full mode)
    covers = []
    if not args.preview_20s:
        out_dir = os.path.dirname(os.path.abspath(args.out))
        if args.cover_3x4:
            c34 = os.path.join(out_dir, "cover_3x4.png")
            sc1 = run_step("5_cover_3x4", ["npx", "remotion", "still", "src/index.ts", args.cover_3x4, c34, "--image-format=png", "--gl=angle"], cwd=MOTION_DIR)
            report["steps"].append(sc1)
            if sc1["ok"]:
                covers.append(c34)
        if args.cover_4x3:
            c43 = os.path.join(out_dir, "cover_4x3.png")
            sc2 = run_step("6_cover_4x3", ["npx", "remotion", "still", "src/index.ts", args.cover_4x3, c43, "--image-format=png", "--gl=angle"], cwd=MOTION_DIR)
            report["steps"].append(sc2)
            if sc2["ok"]:
                covers.append(c43)
    report["covers"] = covers

    # 4. Sync cleanly to Desktop delivery folder (delete old preview if re-rendering preview!)
    if args.desktop_dir:
        os.makedirs(args.desktop_dir, exist_ok=True)
        if args.preview_20s:
            for fn in os.listdir(args.desktop_dir):
                if ("preview" in fn.lower() or "样片" in fn or "20s" in fn.lower()) and fn.endswith(".mp4"):
                    try:
                        os.remove(os.path.join(args.desktop_dir, fn))
                    except Exception:
                        pass
        dst_mp4 = os.path.join(args.desktop_dir, os.path.basename(args.out))
        shutil.copy2(args.out, dst_mp4)
        report["desktop_video"] = dst_mp4
        for cp in covers:
            shutil.copy2(cp, os.path.join(args.desktop_dir, os.path.basename(cp)))
        if args.cleanup_extras and not args.preview_20s:
            sc_clean = run_step(
                "7_cleanup_extras",
                ["python3", os.path.join(SCRIPTS, "gdrive_archive_queue.py"), "cleanup-extras", "--dir", args.desktop_dir],
                allow_fail=True,
            )
            report["steps"].append(sc_clean)

    all_green = all(s["ok"] for s in report["steps"])
    report["status"] = "PASS" if all_green else "AUDIT_FAILED"
    if args.preview_20s and os.path.exists(args.out):
        report["v60_video_watch_gate"] = {
            "required": True,
            "video_path": os.path.abspath(args.out),
            "size_mb": round(os.path.getsize(args.out) / (1024 * 1024), 2),
            "instruction": "【6.0 强制先看片再交付】在发给主理人前，请先直接 read_file 观看本 20s 样片 MP4，自查 4 项动态硬伤：动效卡顿/关键词卡点早晚半拍/机位呆板/声画不同步，修净后再交主理人！",
        }
    print("\n=== PRODUCE_SHIP_SUMMARY ===")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    sys.exit(0 if all_green else 2)


def main():
    ap = argparse.ArgumentParser(description="黑皮K 5.8 全链路原子总控脚本")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_aud = sub.add_parser("audio", help="配音 + 自动 Whisper/声学质检 + 可选热母带")
    p_aud.add_argument("--script", required=True)
    p_aud.add_argument("--out-dir", required=True)
    p_aud.add_argument("--only-20s", action="store_true")
    p_aud.add_argument("--regen", help="仅重录指定 clip_id")
    p_aud.add_argument("--skip-qa", action="store_true")
    p_aud.add_argument("--bgm", help="可选 BGM 文件用于直接合成 -11.5 LUFS 热母带")
    p_aud.add_argument("--master-out", help="可选母带输出路径")
    p_aud.set_defaults(func=cmd_audio)

    p_chk = sub.add_parser("check", help="静态字幕合规检验 + 10秒安全区预检联系表")
    p_chk.add_argument("--comp", required=True)
    p_chk.add_argument("--tsx", help="TSX 源文件路径")
    p_chk.add_argument("--out-dir", required=True)
    p_chk.add_argument("--frames", required=True, help="逗号分隔抽帧号，如 0,45,90,180,300")
    p_chk.add_argument("--title", help="抖音标题（校验 <= 30 字与合规词）")
    p_chk.add_argument("--compliance", nargs="+", help="额外合规扫描文件列表")
    p_chk.set_defaults(func=cmd_check)

    p_shp = sub.add_parser("ship", help="唯一一次 PNG+ANGLE 渲染 + 三重自动审计 + 双封面 + 桌面归档")
    p_shp.add_argument("--comp", required=True)
    p_shp.add_argument("--out", required=True)
    p_shp.add_argument("--preview-20s", action="store_true", help="同源只渲前 20 秒（彻底告别重复写两份 TSX！）")
    p_shp.add_argument("--preview-frames", type=int, default=600, help="样片截止帧（默认 600 = 20s @30fps）")
    p_shp.add_argument("--concurrency", type=int, default=4, help="Remotion 并发数（16GB Mac 推荐 4）")
    p_shp.add_argument("--skip-anti-template", action="store_true")
    p_shp.add_argument("--cover-3x4", help="可选 3:4 封面 Composition ID")
    p_shp.add_argument("--cover-4x3", help="可选 4:3 封面 Composition ID")
    p_shp.add_argument("--desktop-dir", help="桌面栏目归档目标文件夹")
    p_shp.add_argument("--cleanup-extras", action="store_true", help="自动清理桌面残留 20s 样片与附属文件")
    p_shp.set_defaults(func=cmd_ship)

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
