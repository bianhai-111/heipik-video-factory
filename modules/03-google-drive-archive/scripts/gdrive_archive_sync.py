#!/usr/bin/env python3
"""
VideoFactory · 通用自动巡检与 Google Drive 分类归档同步器（配合官方 gdrive CLI）

流程：
1. 自动调用同目录 gdrive_archive_queue.py scan，兜底纳入新产出的期数。
2. 确保 Google Drive:/<GDRIVE_ROOT_NAME>/ 及各自定义分类目录存在（幂等不重名）。
3. 对全部已满 3 天（>= 72h）的期数：
   - 先自动清理任何残留的 20s/30s 样片、测试片等非正片附属文件；
   - 逐个上传核心正式资产（仅最终正片 .mp4/.mov + 正式封面 .jpg/.png/.webp），断点幂等不重传；
   - 拉取远端文件清单做「文件名 + 字节数 100% 核验」；
   - 核验通过后在本地生成 0.3 KB `打开Google云盘完整原片.webloc`，并将 >10MB 大视频安全移入废纸篓释放空间。
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Dict, List, Optional

SCRIPTS_DIR = Path(__file__).resolve().parent
QUEUE_SCRIPT = SCRIPTS_DIR / "gdrive_archive_queue.py"
STUDIO_ROOT = Path(os.environ.get("VIDEO_FACTORY_ROOT", "./video-factory")).expanduser()
QUEUE_JSON = STUDIO_ROOT / "registry" / "cloud_archive_queue.json"
DEFAULT_GDRIVE_ROOT = os.environ.get("GDRIVE_ROOT_NAME", "VideoFactory-Archive")
FOLDER_MIME = "application/vnd.google-apps.folder"
ID_RE = re.compile(r"\(ID:\s*([A-Za-z0-9_-]+)\)")


def run_cmd(cmd: List[str], check: bool = True, retries: int = 3) -> subprocess.CompletedProcess:
    last = None
    for attempt in range(1, retries + 1):
        p = subprocess.run(cmd, capture_output=True, text=True)
        last = p
        if p.returncode == 0:
            return p
        err_text = (p.stderr or "") + "\n" + (p.stdout or "")
        is_rate_limit = ("rateLimitExceeded" in err_text or "RATE_LIMIT_EXCEEDED" in err_text)
        wait_s = (15 * attempt) if is_rate_limit else (3 * attempt)
        if attempt < retries:
            print(
                f"  [RETRY {attempt}/{retries}] {' '.join(cmd[:4])} "
                f"({'rate-limit backoff' if is_rate_limit else 'error'}, sleep {wait_s}s): "
                f"{err_text.strip()[:140]}",
                flush=True,
            )
            time.sleep(wait_s)
    if check:
        raise RuntimeError(f"Command failed ({last.returncode}): {' '.join(cmd)}\nSTDOUT: {last.stdout}\nSTDERR: {last.stderr}")
    return last


def gdrive_ls(folder_id: Optional[str] = None) -> List[Dict]:
    cmd = ["gdrive", "readonly", "ls"]
    if folder_id:
        cmd.append(folder_id)
    cmd.append("--json")
    p = run_cmd(cmd, retries=3)
    raw = p.stdout.strip()
    if not raw:
        return []
    return json.loads(raw)


def gdrive_info(file_id: str) -> Dict:
    p = run_cmd(["gdrive", "readonly", "info", file_id, "--json"], retries=3)
    return json.loads(p.stdout.strip())


def gdrive_mkdir(name: str, parent_id: Optional[str] = None) -> str:
    # 幂等检查：先查同级是否已有同名目录
    existing = gdrive_ls(parent_id)
    for item in existing:
        if item.get("mimeType") == FOLDER_MIME and item.get("name") == name:
            return item["id"]
    cmd = ["gdrive", "mutate", "mkdir", name]
    if parent_id:
        cmd.extend(["--parent", parent_id])
    p = run_cmd(cmd, retries=3)
    out = (p.stdout or "") + "\n" + (p.stderr or "")
    m = ID_RE.search(out)
    if m:
        return m.group(1)
    # 兜底重新 ls 取 ID
    for item in gdrive_ls(parent_id):
        if item.get("mimeType") == FOLDER_MIME and item.get("name") == name:
            return item["id"]
    raise RuntimeError(f"无法解析新建文件夹 ID: {name} | output={out}")


def gdrive_upload(local_path: str, parent_id: str) -> str:
    cmd = ["gdrive", "mutate", "upload", local_path, "--parent", parent_id]
    p = run_cmd(cmd, retries=3)
    out = (p.stdout or "") + "\n" + (p.stderr or "")
    m = ID_RE.search(out)
    if m:
        return m.group(1)
    fname = Path(local_path).name
    for item in gdrive_ls(parent_id):
        if item.get("name") == fname and item.get("mimeType") != FOLDER_MIME:
            return item["id"]
    raise RuntimeError(f"上传成功但未找到远端文件 ID: {local_path} | output={out}")


def ensure_drive_taxonomy(data: Dict) -> tuple[str, Dict[str, str]]:
    root_name = data.get("gdrive_root_name") or DEFAULT_GDRIVE_ROOT
    root_id = data.get("gdrive_root_id")
    if not root_id:
        root_id = gdrive_mkdir(root_name)
    series_ids = dict(data.get("gdrive_series_folder_ids", {}))
    changed = root_id != data.get("gdrive_root_id")
    for series_name, fid in list(series_ids.items()):
        if not fid:
            fid = gdrive_mkdir(series_name, parent_id=root_id)
            series_ids[series_name] = fid
            changed = True
    if changed:
        run_cmd([
            sys.executable, str(QUEUE_SCRIPT), "set-drive-ids",
            "--root-id", root_id,
            "--series-ids-json", json.dumps(series_ids, ensure_ascii=False),
        ])
    return root_id, series_ids


def verify_remote_size(file_id: str, expected_bytes: int, remote_item: Optional[Dict] = None) -> tuple[bool, int]:
    sz_raw = (remote_item or {}).get("size")
    if sz_raw is None:
        info = gdrive_info(file_id)
        sz_raw = info.get("size")
    remote_bytes = int(sz_raw) if sz_raw is not None else -1
    return (remote_bytes == expected_bytes), remote_bytes


def main() -> None:
    parser = argparse.ArgumentParser(description="VideoFactory · 满 72h 自动归档 Google Drive 同步脚本")
    parser.add_argument("--dry-run", action="store_true", help="仅打印到期清单，不上传也不清理")
    parser.add_argument("--no-prune", action="store_true", help="上传核验后暂不移出 >10MB 本地大视频")
    parser.add_argument("--max-mb", type=float, default=10.0, help="本地保留大小上限（默认 10 MB）")
    parser.add_argument("--only-key", default="", help="可选：只同步指定 key")
    args = parser.parse_args()

    # 1. 兜底扫描交付目录各分类
    scan_res = run_cmd([sys.executable, str(QUEUE_SCRIPT), "scan"])
    print(scan_res.stdout.strip(), flush=True)

    # 2. 读取到期队列
    due_res = run_cmd([sys.executable, str(QUEUE_SCRIPT), "due", "--json"])
    due_data = json.loads(due_res.stdout)
    ready: List[Dict] = due_data.get("ready_to_upload", [])
    if args.only_key:
        ready = [x for x in ready if x["key"] == args.only_key]

    if not ready:
        print("[OK] 当前没有已满 3 天（>= 72h）待上传的期数。", flush=True)
        return

    print(f"[SYNC] 发现 {len(ready)} 期已满 3 天，准备按分类归档至 Google Drive：", flush=True)
    for it in ready:
        print(f"  - {it['key']} ({it['total_size_mb']} MB, {len(it['deliverables'])} 个文件)", flush=True)

    if args.dry_run:
        print("[DRY-RUN] 预览结束，未执行上传。", flush=True)
        return

    # 3. 确保根目录与分类目录存在
    q_state = json.loads(QUEUE_JSON.read_text(encoding="utf-8"))
    root_name = q_state.get("gdrive_root_name") or DEFAULT_GDRIVE_ROOT
    root_id, series_ids = ensure_drive_taxonomy(q_state)

    # 4. 逐期上传 + 字节核验 + 写 .webloc + 释放 >10MB 大视频
    for it in ready:
        key = it["key"]
        series_folder = it["series_folder"]
        episode = it["episode"]
        # 上传前再次清理任何残留的 20s/30s 样片或测试附属文件
        if it.get("local_dir") and Path(it["local_dir"]).is_dir():
            run_cmd([sys.executable, str(QUEUE_SCRIPT), "cleanup-extras", "--dir", it["local_dir"]], check=False)
        parent_series_id = series_ids.get(series_folder) or gdrive_mkdir(series_folder, parent_id=root_id)
        print(f"\n>>> 开始归档: {key}", flush=True)
        ep_folder_id = gdrive_mkdir(episode, parent_id=parent_series_id)
        print(f"  [FOLDER] Google Drive:/{root_name}/{series_folder}/{episode} (ID: {ep_folder_id})", flush=True)

        existing_items = {x["name"]: x for x in gdrive_ls(ep_folder_id) if x.get("mimeType") != FOLDER_MIME}
        uploaded_ids: Dict[str, str] = {}

        for f in it["deliverables"]:
            fname = f["name"]
            fpath = f["path"]
            expected_bytes = int(f["size_bytes"])
            if not Path(fpath).is_file():
                raise FileNotFoundError(f"本地交付文件缺失: {fpath}")

            if fname in existing_items:
                ok_sz, rbytes = verify_remote_size(existing_items[fname]["id"], expected_bytes, existing_items[fname])
                if ok_sz:
                    print(f"  [SKIP EXISTING VERIFIED] {fname} ({f['size_mb']} MB, ID: {existing_items[fname]['id']})", flush=True)
                    uploaded_ids[fname] = existing_items[fname]["id"]
                    continue

            t0 = time.time()
            print(f"  [UPLOAD] {fname} ({f['size_mb']} MB)...", flush=True)
            fid = gdrive_upload(fpath, ep_folder_id)
            ok_sz, rbytes = verify_remote_size(fid, expected_bytes)
            if not ok_sz:
                raise RuntimeError(f"远端字节校验失败: {fname} local={expected_bytes} remote={rbytes} id={fid}")
            dt = time.time() - t0
            print(f"  [VERIFIED ✅] {fname} | {rbytes} bytes | {dt:.1f}s | ID: {fid}", flush=True)
            uploaded_ids[fname] = fid

        # 回写台账并自动生成 .webloc
        mark_res = run_cmd([
            sys.executable, str(QUEUE_SCRIPT), "mark-uploaded",
            "--key", key,
            "--folder-id", ep_folder_id,
            "--file-ids-json", json.dumps(uploaded_ids, ensure_ascii=False),
            "--root-id", root_id,
            "--series-folder-id", parent_series_id,
        ])
        print(mark_res.stdout.strip(), flush=True)

        # 按 <= 10 MB 策略清理已核验上云的大 .mp4（安全移入废纸篓）
        if not args.no_prune:
            prune_res = run_cmd([
                sys.executable, str(QUEUE_SCRIPT), "prune-large-local",
                "--key", key,
                "--max-mb", str(args.max_mb),
            ])
            print(prune_res.stdout.strip(), flush=True)

    print("\n[ALL DONE ✅] 本轮满 3 天归档任务全部完成！", flush=True)


if __name__ == "__main__":
    main()
