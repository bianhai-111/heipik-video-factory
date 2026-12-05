#!/usr/bin/env python3
"""
VideoFactory v3.0 · Generic Cloud Burst Remotion Renderer (cloud_render_generic.py)
-----------------------------------------------------------------------------------
Offloads heavy Remotion rendering from a 16GB laptop to an on-demand 8-vCPU / 32GB GCE VM:
  1. Zero hardcoded secrets or personal paths — 100% configured via env vars & CLI flags:
       GCP_PROJECT_ID, GCP_ZONE (default: asia-east1-b), GCP_VM_NAME, GCP_SSH_USER, GCP_SSH_KEY
  2. Incremental rsync upload (excludes node_modules / .git; skips re-compressing media).
  3. Reference-counted remote job locks allow concurrent windows without stopping each other's VM.
  4. Verifies pulled MP4 integrity via ffprobe, then immediately stops the VM when idle ($0 idle cost).

Usage:
  export GCP_PROJECT_ID="your-project-id"
  export GCP_VM_NAME="your-render-vm"
  python3 cloud_render_generic.py render --project ./motion-engine --comp MyVideo --out ./out/final.mp4
  python3 cloud_render_generic.py status
  python3 cloud_render_generic.py stop
"""
from __future__ import annotations

import argparse
import contextlib
import fcntl
import json
import os
import re
import shlex
import subprocess
import sys
import time
import uuid
from pathlib import Path

PROJECT_ID = os.environ.get("GCP_PROJECT_ID", "")
ZONE = os.environ.get("GCP_ZONE", "asia-east1-b")
VM_NAME = os.environ.get("GCP_VM_NAME", "")
SSH_USER = os.environ.get("GCP_SSH_USER", os.environ.get("USER", "ubuntu"))
SSH_KEY = os.path.expanduser(os.environ.get("GCP_SSH_KEY", "~/.ssh/google_compute_engine"))
REMOTE_WORK_DIR = os.environ.get("CLOUD_REMOTE_WORK_DIR", "/work/video-factory")
REMOTE_LOCK_DIR = "/tmp/cloud_render_locks"
LOCAL_POWER_LOCK = "/tmp/.video_factory_cloud_power.lock"


def _require_config() -> None:
    missing = [k for k, v in [("GCP_PROJECT_ID", PROJECT_ID), ("GCP_VM_NAME", VM_NAME)] if not v]
    if missing:
        raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")


def _ssh_base_args() -> list[str]:
    return [
        "-i", SSH_KEY,
        "-o", "StrictHostKeyChecking=no",
        "-o", "UserKnownHostsFile=/dev/null",
        "-o", "LogLevel=ERROR",
        "-o", "ServerAliveInterval=15",
        "-o", "ServerAliveCountMax=6",
        "-o", "ConnectTimeout=10",
    ]


def _ssh(ip: str, cmd: str, capture: bool = False, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["ssh", *_ssh_base_args(), f"{SSH_USER}@{ip}", cmd], text=True, capture_output=capture, check=check)


def _rsync(src: str, dst: str, delete: bool = False, excludes: list[str] | None = None, compress: bool = False) -> dict:
    ssh_str = "ssh " + " ".join(shlex.quote(a) for a in _ssh_base_args())
    cmd = ["rsync", "-az" if compress else "-a", "--partial", "--copy-unsafe-links", "--stats", "-e", ssh_str]
    if delete:
        cmd.append("--delete")
    for ex in (excludes or []):
        cmd.extend(["--exclude", ex])
    cmd.extend([src, dst])
    last_err = ""
    for attempt in range(1, 4):
        p = subprocess.run(cmd, text=True, capture_output=True)
        if p.returncode == 0:
            sent_m = re.search(r"Total bytes sent:\s*([\d,]+)", p.stdout)
            recv_m = re.search(r"Total bytes received:\s*([\d,]+)", p.stdout)
            sent_b = int(sent_m.group(1).replace(",", "")) if sent_m else 0
            recv_b = int(recv_m.group(1).replace(",", "")) if recv_m else 0
            return {"sent_mb": round(sent_b / (1024 * 1024), 2), "recv_mb": round(recv_b / (1024 * 1024), 2)}
        last_err = p.stderr[-800:]
        if attempt < 3:
            time.sleep(2 * attempt)
    raise RuntimeError(f"rsync failed after 3 attempts: {last_err}")


def describe_vm() -> dict:
    _require_config()
    out = subprocess.check_output(
        ["gcloud", "compute", "instances", "describe", VM_NAME, f"--project={PROJECT_ID}", f"--zone={ZONE}", "--format=json"],
        text=True,
    )
    d = json.loads(out)
    nics = d.get("networkInterfaces") or []
    ip = nics[0]["accessConfigs"][0].get("natIP", "") if nics and nics[0].get("accessConfigs") else ""
    return {"name": VM_NAME, "zone": ZONE, "status": d.get("status", "UNKNOWN"), "ip": ip}


@contextlib.contextmanager
def _power_lock():
    with open(LOCAL_POWER_LOCK, "w") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            yield
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def ensure_vm_running(wait_ssh_sec: int = 90) -> str:
    with _power_lock():
        info = describe_vm()
        if info["status"] != "RUNNING":
            print(f"[CloudRender] Starting VM {VM_NAME} ({ZONE})...", flush=True)
            subprocess.run(
                ["gcloud", "compute", "instances", "start", VM_NAME, f"--project={PROJECT_ID}", f"--zone={ZONE}", "--quiet"],
                check=True,
            )
            for _ in range(45):
                info = describe_vm()
                if info["status"] == "RUNNING" and info["ip"]:
                    break
                time.sleep(2)
        ip = info["ip"]
        if not ip:
            raise RuntimeError("VM is running but has no external IP")
        t0 = time.time()
        while time.time() - t0 < wait_ssh_sec:
            p = _ssh(ip, "echo READY", capture=True, check=False)
            if p.returncode == 0 and "READY" in p.stdout:
                return ip
            time.sleep(2)
        raise RuntimeError(f"SSH timed out waiting for {SSH_USER}@{ip}")


def maybe_stop_vm(ip: str, force: bool = False) -> bool:
    with _power_lock():
        if not force:
            p = _ssh(
                ip,
                f"echo LOCKS=$(ls -1 {REMOTE_LOCK_DIR}/*.lock 2>/dev/null | wc -l | tr -d ' ') && "
                "echo PROCS=$(pgrep -f '[r]emotion|[c]hrome-headless-shell|[f]fmpeg' 2>/dev/null | wc -l | tr -d ' ')",
                capture=True,
                check=False,
            )
            if p.returncode == 0:
                locks = int((re.search(r"LOCKS=(\d+)", p.stdout) or [0, 0])[1])
                procs = int((re.search(r"PROCS=(\d+)", p.stdout) or [0, 0])[1])
                if locks > 0 or procs > 0:
                    print(f"[CloudRender] Other jobs active (locks={locks}, procs={procs}); keeping VM awake.", flush=True)
                    return False
        print(f"[CloudRender] Stopping VM {VM_NAME} to ensure $0 idle billing...", flush=True)
        subprocess.run(
            ["gcloud", "compute", "instances", "stop", VM_NAME, f"--project={PROJECT_ID}", f"--zone={ZONE}", "--quiet"],
            check=False,
        )
        return True


def verify_mp4(mp4_path: Path) -> bool:
    if not mp4_path.exists() or mp4_path.stat().st_size <= 20_000:
        return False
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(mp4_path)],
        text=True,
        capture_output=True,
    )
    try:
        return p.returncode == 0 and float(p.stdout.strip()) > 0.1
    except Exception:
        return False


def cmd_render(args: argparse.Namespace) -> None:
    proj_dir = Path(args.project).resolve()
    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    if not (proj_dir / "package.json").exists():
        raise FileNotFoundError(f"Remotion project package.json not found in {proj_dir}")

    ip = ensure_vm_running()
    job_id = f"vf_{uuid.uuid4().hex[:10]}"
    lock_file = f"{REMOTE_LOCK_DIR}/{job_id}.lock"
    remote_proj = f"{REMOTE_WORK_DIR}/project"
    remote_out = f"{REMOTE_WORK_DIR}/out/{job_id}_{out_path.name}"

    _ssh(ip, f"mkdir -p {shlex.quote(remote_proj)} {shlex.quote(REMOTE_WORK_DIR + '/out')} {REMOTE_LOCK_DIR} && touch {shlex.quote(lock_file)}")
    try:
        print(f"[CloudRender] Syncing project source & assets -> {ip}:{remote_proj} ...", flush=True)
        tx = _rsync(
            str(proj_dir) + "/",
            f"{SSH_USER}@{ip}:{remote_proj}/",
            delete=False,
            excludes=["node_modules", ".git", ".remotion", "out", "*.log", ".DS_Store"],
            compress=False,
        )
        print(f"[CloudRender] Synced ({tx['sent_mb']} MB sent). Installing deps if needed...", flush=True)
        _ssh(
            ip,
            f"cd {shlex.quote(remote_proj)} && "
            "if [ ! -d node_modules ] || [ package.json -nt node_modules/.vf_deps_stamp ]; then "
            "npm ci --silent || npm install --silent; touch node_modules/.vf_deps_stamp; fi",
        )

        if args.still:
            rcmd = f"npx remotion still {shlex.quote(args.entry)} {shlex.quote(args.comp)} {shlex.quote(remote_out)} --image-format=png --gl=swangle"
        else:
            img_flags = "--image-format=png" if args.png else f"--image-format=jpeg --jpeg-quality={args.jpeg_quality}"
            frame_flag = f"--frames={shlex.quote(args.frames)}" if args.frames else ""
            rcmd = (
                f"npx remotion render {shlex.quote(args.entry)} {shlex.quote(args.comp)} {shlex.quote(remote_out)} "
                f"{img_flags} --gl=swangle --concurrency={args.concurrency} {frame_flag}"
            )

        print(f"[CloudRender] Rendering on 8-vCPU VM: {rcmd}", flush=True)
        _ssh(ip, f"cd {shlex.quote(remote_proj)} && {rcmd}")

        rx = _rsync(f"{SSH_USER}@{ip}:{remote_out}", str(out_path))
        if not args.still and not verify_mp4(out_path):
            raise RuntimeError(f"Downloaded MP4 failed ffprobe integrity check: {out_path}")
        _ssh(ip, f"rm -f {shlex.quote(remote_out)}", check=False)
        print(json.dumps({"status": "PASS", "out": str(out_path), "upload_mb": tx["sent_mb"], "download_mb": rx["recv_mb"]}, ensure_ascii=False, indent=2))
    finally:
        _ssh(ip, f"rm -f {shlex.quote(lock_file)}", check=False)
        if not args.keep_alive:
            maybe_stop_vm(ip, force=False)


def main() -> None:
    ap = argparse.ArgumentParser(description="VideoFactory Generic Cloud Burst Remotion Renderer")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_r = sub.add_parser("render", help="Render a Remotion composition or still on cloud VM")
    p_r.add_argument("--project", required=True, help="Local Remotion project root")
    p_r.add_argument("--entry", default="src/index.ts")
    p_r.add_argument("--comp", required=True)
    p_r.add_argument("--out", required=True)
    p_r.add_argument("--frames", default="", help="Optional frame range, e.g. 0-600")
    p_r.add_argument("--still", action="store_true", help="Render single PNG still instead of MP4")
    p_r.add_argument("--concurrency", type=int, default=6)
    p_r.add_argument("--jpeg-quality", type=int, default=96)
    p_r.add_argument("--png", action="store_true")
    p_r.add_argument("--keep-alive", action="store_true", help="Keep VM awake after render for follow-up jobs")
    p_r.set_defaults(func=cmd_render)

    p_s = sub.add_parser("status", help="Inspect cloud VM power status")
    p_s.set_defaults(func=lambda _: print(json.dumps(describe_vm(), indent=2)))

    p_stop = sub.add_parser("stop", help="Stop cloud VM immediately")
    p_stop.set_defaults(func=lambda _: maybe_stop_vm(describe_vm().get("ip", ""), force=True))

    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
