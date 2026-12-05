#!/usr/bin/env python3
"""
VideoFactory · 通用「发后留存 72h -> Google Drive 分类归档」调度队列管理器

职责：
1. 多窗口并发安全（fcntl 文件锁），将成片目录登记到 registry/cloud_archive_queue.json。
2. 默认锁定 72 小时留存期（方便多平台手动/定时分发），满 3 天自动归档至 Google One 云盘。
3. 严格白名单：仅上传正式成片（.mp4/.mov）与正式封面（.jpg/.png/.webp），自动跳过测试/样片/临时文件；
   核验上云成功后在原位生成 0.3 KB `.webloc` 快捷方式，双击直达云端原片，彻底解放本地硬盘。
"""

import argparse
import datetime
import fcntl
import json
import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

STUDIO_ROOT = Path(os.environ.get("VIDEO_FACTORY_ROOT", "./video-factory")).expanduser()
DESKTOP_ROOT = Path(os.environ.get("VIDEO_DELIVERY_DIR", "./Desktop/Video-Delivery")).expanduser()
QUEUE_PATH = STUDIO_ROOT / "registry" / "cloud_archive_queue.json"
LOCK_PATH = STUDIO_ROOT / "registry" / ".cloud_archive_queue.lock"
GDRIVE_ROOT_NAME = os.environ.get("GDRIVE_ROOT_NAME", "VideoFactory-Archive")
RETENTION_HOURS = int(os.environ.get("ARCHIVE_RETENTION_HOURS", "72"))
TZ_CN = datetime.timezone(datetime.timedelta(hours=8))

SKIP_PREFIXES = (".", "preview_", "tmp_", "_tmp", "preflight_", "test_", "draft_")
SKIP_NAMES = {".DS_Store", "Thumbs.db", "打开Google云盘完整原片.webloc"}
# 严格白名单：仅上传「最终正片 + 正式封面」，不上传 .md/.txt/.srt/样片/测试片等附属文件
VIDEO_EXTS = {".mp4", ".mov"}
COVER_EXTS = {".jpg", ".jpeg", ".png", ".webp"}
ALLOWED_EXTS = VIDEO_EXTS | COVER_EXTS

EXTRA_NAME_KEYWORDS = (
    "样片", "preview", "20s", "30s", "前20秒", "前30秒",
    "测试", "test", "草稿", "draft", "contact_sheet", "preflight",
    "对比", "old", "bak", "tmp", "demo",
)
SKIP_DIR_KEYWORDS = ("对比", "测试", "样片", "preview", "test", "tmp", "声音测试")


def is_non_final_extra(name: str) -> bool:
    low = name.lower()
    if any(name.startswith(pref) for pref in SKIP_PREFIXES):
        return True
    return any(kw in low for kw in EXTRA_NAME_KEYWORDS)


def is_skip_dir(dir_name: str) -> bool:
    low = dir_name.lower()
    return dir_name.startswith(".") or any(kw in low for kw in SKIP_DIR_KEYWORDS)


def now_cn() -> datetime.datetime:
    return datetime.datetime.now(TZ_CN)


def parse_dt(val: str) -> datetime.datetime:
    dt = datetime.datetime.fromisoformat(val)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=TZ_CN)
    return dt


def format_dt(dt: datetime.datetime) -> str:
    return dt.astimezone(TZ_CN).isoformat(timespec="seconds")


def resolve_series(series_arg: str, ep_dir: Optional[Path] = None) -> tuple[str, str]:
    """支持任意自定义分类文件夹名；未指定时自动取上级目录名（零硬编码私有栏目）。"""
    key = (series_arg or "").strip()
    if not key and ep_dir is not None:
        key = ep_dir.parent.name or "default"
    if not key:
        key = "default"
    code = key.split("-", 1)[0] if "-" in key else key
    return code, key


def collect_deliverable_files(ep_dir: Path) -> List[Dict]:
    """仅收集可上传至 Google Drive 的核心正式资产：最终正片 (.mp4/.mov) + 正式封面 (.jpg/.png/.webp)。
    严禁包含任何 20s/30s 样片、测试片、预检图或 .md/.txt/.srt 附属文件。"""
    files = []
    if not ep_dir.exists():
        return files
    for p in sorted(ep_dir.iterdir()):
        if not p.is_file():
            continue
        name = p.name
        if name in SKIP_NAMES or is_non_final_extra(name):
            continue
        if p.suffix.lower() not in ALLOWED_EXTS:
            continue
        st = p.stat()
        files.append({
            "name": name,
            "path": str(p),
            "size_bytes": st.st_size,
            "size_mb": round(st.st_size / (1024 * 1024), 2),
        })
    return files


def has_final_video(ep_dir: Path) -> bool:
    if not ep_dir.is_dir():
        return False
    for p in ep_dir.iterdir():
        if p.is_file() and p.suffix.lower() in VIDEO_EXTS and not is_non_final_extra(p.name):
            return True
    return False


def cleanup_episode_extras(ep_dir: Path, dry_run: bool = False, include_docs: bool = False, hard_delete: bool = False) -> List[Dict]:
    """清理单期目录内的 20s/30s 样片、测试片、预检图等非正片附属文件（默认安全移入 ~/.Trash，传 hard_delete=True 则直接删除）。"""
    import shutil

    removed = []
    if not ep_dir.is_dir():
        return removed
    trash_dir = Path.home() / ".Trash"
    trash_dir.mkdir(exist_ok=True)
    doc_exts = {".md", ".txt", ".srt", ".json"}
    for p in sorted(ep_dir.iterdir()):
        if not p.is_file() or p.name in SKIP_NAMES or p.name.startswith("."):
            continue
        should_remove = is_non_final_extra(p.name)
        if include_docs and p.suffix.lower() in doc_exts:
            should_remove = True
        if not should_remove:
            continue
        sz = p.stat().st_size
        info = {"file": p.name, "path": str(p), "size_mb": round(sz / (1024 * 1024), 2)}
        if dry_run:
            print(f"  [DRY-RUN CLEAN] {p} ({info['size_mb']} MB)")
        elif hard_delete:
            p.unlink()
            print(f"  [DELETED] {p.name} ({info['size_mb']} MB)")
        else:
            dest = trash_dir / f"{ep_dir.name}__{p.name}"
            if dest.exists():
                dest = trash_dir / f"{ep_dir.name}__{int(now_cn().timestamp())}__{p.name}"
            shutil.move(str(p), str(dest))
            info["trash"] = str(dest)
            print(f"  [CLEANED -> Trash] {p.name} ({info['size_mb']} MB)")
        removed.append(info)
    return removed


def latest_mtime_cn(ep_dir: Path) -> datetime.datetime:
    mtimes = []
    for p in ep_dir.iterdir():
        if p.is_file() and not p.name.startswith("."):
            mtimes.append(p.stat().st_mtime)
    ts = max(mtimes) if mtimes else ep_dir.stat().st_mtime
    return datetime.datetime.fromtimestamp(ts, TZ_CN)


def load_queue_unlocked() -> Dict:
    if not QUEUE_PATH.exists():
        return {
            "schema_version": "3.4",
            "retention_hours": RETENTION_HOURS,
            "gdrive_root_name": GDRIVE_ROOT_NAME,
            "gdrive_root_id": None,
            "gdrive_series_folder_ids": {},
            "local_cleanup_policy": "keep_under_10mb_plus_webloc_after_verified_upload",
            "local_keep_max_mb": 10.0,
            "updated_at": format_dt(now_cn()),
            "items": {},
        }
    return json.loads(QUEUE_PATH.read_text(encoding="utf-8"))


def save_queue_unlocked(data: Dict) -> None:
    QUEUE_PATH.parent.mkdir(parents=True, exist_ok=True)
    data["updated_at"] = format_dt(now_cn())
    tmp = QUEUE_PATH.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(tmp, QUEUE_PATH)


def with_locked_queue(fn):
    LOCK_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCK_PATH, "w", encoding="utf-8") as lf:
        fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            data = load_queue_unlocked()
            res = fn(data)
            save_queue_unlocked(data)
            return res
        finally:
            fcntl.flock(lf.fileno(), fcntl.LOCK_UN)


def item_key(series_folder: str, episode: str) -> str:
    return f"{series_folder}/{episode}"


def cmd_register(args: argparse.Namespace) -> None:
    ep_dir = Path(args.dir).expanduser().resolve()
    code, series_folder = resolve_series(getattr(args, "series", ""), ep_dir=ep_dir)
    if not ep_dir.exists():
        raise FileNotFoundError(f"目录不存在: {ep_dir}")
    episode = args.episode.strip() or ep_dir.name
    pub_dt = parse_dt(args.published_at) if args.published_at else now_cn()
    retention_h = args.retention_hours if args.retention_hours is not None else RETENTION_HOURS
    archive_dt = pub_dt + datetime.timedelta(hours=retention_h)
    key = item_key(series_folder, episode)

    # v3.0 安全留存铁律：登记入队时绝不提前删除 20s/30s 样片与测试附属文件！
    # 样片与正片一并在本地留满 72h，待 gdrive_archive_sync.py 上云字节校验通过后再统一清理。
    if getattr(args, "cleanup_now", False) and has_final_video(ep_dir):
        cleaned = cleanup_episode_extras(ep_dir, dry_run=False, include_docs=getattr(args, "include_docs", False))
        if cleaned:
            print(f"[CLEAN] 已按 --cleanup-now 清理 {len(cleaned)} 个样片/测试附属文件")

    def _op(data: Dict):
        prev = data["items"].get(key, {})
        status = prev.get("status", "holding_for_x")
        if status == "archived_to_gdrive" and not args.force:
            return prev
        files = collect_deliverable_files(ep_dir)
        entry = {
            "key": key,
            "series_code": code,
            "series_folder": series_folder,
            "episode": episode,
            "local_dir": str(ep_dir),
            "gdrive_target_path": f"{GDRIVE_ROOT_NAME}/{series_folder}/{episode}",
            "published_at": format_dt(pub_dt),
            "archive_after": format_dt(archive_dt),
            "retention_hours": retention_h,
            "status": status if status == "archived_to_gdrive" else "holding_for_x",
            "x_posted": prev.get("x_posted", False),
            "deliverables": files,
            "total_size_mb": round(sum(f["size_bytes"] for f in files) / (1024 * 1024), 2),
            "gdrive_folder_id": prev.get("gdrive_folder_id"),
            "gdrive_file_ids": prev.get("gdrive_file_ids", {}),
            "uploaded_at": prev.get("uploaded_at"),
            "notes": args.notes or prev.get("notes", ""),
        }
        data["items"][key] = entry
        return entry

    entry = with_locked_queue(_op)
    print(f"[REGISTERED] {entry['key']}")
    print(f"  发布时间: {entry['published_at']}")
    print(f"  满3天归档时间: {entry['archive_after']}")
    print(f"  目标 Google Drive: Google Drive:/{entry['gdrive_target_path']}/")
    print(f"  待归档成品文件 ({len(entry['deliverables'])} 个, {entry['total_size_mb']} MB):")
    for f in entry["deliverables"]:
        print(f"    - {f['name']} ({f['size_mb']} MB)")


def cmd_scan(args: argparse.Namespace) -> None:
    added = []
    refreshed = []

    def _op(data: Dict):
        # 清理历史误入队的对比/测试/样片目录（只保留正片期数）
        for k in list(data["items"].keys()):
            it = data["items"][k]
            if it.get("status") != "archived_to_gdrive" and is_skip_dir(it.get("episode", "")):
                del data["items"][k]
        if DESKTOP_ROOT.is_dir():
            for sdir in sorted(DESKTOP_ROOT.iterdir()):
                if not sdir.is_dir() or is_skip_dir(sdir.name):
                    continue
                series_folder = sdir.name
                code = series_folder.split("-", 1)[0] if "-" in series_folder else series_folder
                for ep_dir in sorted(sdir.iterdir()):
                    if not ep_dir.is_dir() or is_skip_dir(ep_dir.name):
                        continue
                    files = collect_deliverable_files(ep_dir)
                    if not files:
                        continue
                    key = item_key(series_folder, ep_dir.name)
                    if key not in data["items"]:
                        pub_dt = latest_mtime_cn(ep_dir)
                        archive_dt = pub_dt + datetime.timedelta(hours=RETENTION_HOURS)
                        data["items"][key] = {
                            "key": key,
                            "series_code": code,
                            "series_folder": series_folder,
                            "episode": ep_dir.name,
                            "local_dir": str(ep_dir),
                            "gdrive_target_path": f"{GDRIVE_ROOT_NAME}/{series_folder}/{ep_dir.name}",
                            "published_at": format_dt(pub_dt),
                            "archive_after": format_dt(archive_dt),
                            "retention_hours": RETENTION_HOURS,
                            "status": "holding_for_x",
                            "x_posted": False,
                            "deliverables": files,
                            "total_size_mb": round(sum(f["size_bytes"] for f in files) / (1024 * 1024), 2),
                            "gdrive_folder_id": None,
                            "gdrive_file_ids": {},
                            "uploaded_at": None,
                            "notes": "auto-discovered by scan",
                        }
                        added.append(key)
                    else:
                        entry = data["items"][key]
                        entry["deliverables"] = files
                        entry["total_size_mb"] = round(sum(f["size_bytes"] for f in files) / (1024 * 1024), 2)
                        refreshed.append(key)

    with_locked_queue(_op)
    print(f"[SCAN COMPLETE] 新增入队: {len(added)} | 刷新文件清单: {len(refreshed)}")
    for k in added:
        print(f"  + {k}")


def cmd_due(args: argparse.Namespace) -> None:
    now = now_cn()
    data = load_queue_unlocked()
    due_list, hold_list, done_list = [], [], []
    for key in sorted(data["items"].keys()):
        it = data["items"][key]
        if it["status"] == "archived_to_gdrive":
            done_list.append(it)
            continue
        arch_dt = parse_dt(it["archive_after"])
        if now >= arch_dt:
            due_list.append((it, (now - arch_dt).total_seconds() / 3600))
        else:
            hold_list.append((it, (arch_dt - now).total_seconds() / 3600))

    if args.json:
        print(json.dumps({
            "checked_at": format_dt(now),
            "ready_to_upload": [x[0] for x in due_list],
            "holding_for_x": [x[0] for x in hold_list],
            "archived_to_gdrive": done_list,
        }, ensure_ascii=False, indent=2))
        return

    print(f"=== VideoFactory Google 云盘 72h 归档巡检 ({format_dt(now)}) ===")
    print(f"\n[🚀 已满 3 天 · 待立即上传 Google Drive ({len(due_list)} 期)]")
    if not due_list:
        print("  (暂无到期项)")
    for it, overdue_h in due_list:
        print(f"  • {it['key']} | {it['total_size_mb']} MB ({len(it['deliverables'])} 文件) | 发布: {it['published_at'][:16]} | 已超出3天 +{overdue_h:.1f}h")
        print(f"    -> 目标云盘: Google Drive:/{it['gdrive_target_path']}/")

    print(f"\n[⏳ 3 天本地留存期内 · 保留供多平台分发 ({len(hold_list)} 期)]")
    if not hold_list:
        print("  (暂无留存期项)")
    for it, remain_h in hold_list:
        print(f"  • {it['key']} | {it['total_size_mb']} MB | 发布: {it['published_at'][:16]} | 距自动归档还剩 {remain_h:.1f}h ({it['archive_after'][:16]})")

    print(f"\n[✅ 已完成 Google Drive 分类归档 ({len(done_list)} 期)]")
    for it in done_list:
        print(f"  • {it['key']} | 归档于 {it.get('uploaded_at')} | Drive Folder ID: {it.get('gdrive_folder_id')}")


def write_webloc(ep_dir: Path, folder_id: str) -> Path:
    url = f"https://drive.google.com/drive/folders/{folder_id}"
    webloc_path = ep_dir / "打开Google云盘完整原片.webloc"
    content = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
        '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
        '<plist version="1.0">\n'
        '<dict>\n'
        '\t<key>URL</key>\n'
        f'\t<string>{url}</string>\n'
        '</dict>\n'
        '</plist>\n'
    )
    webloc_path.write_text(content, encoding="utf-8")
    return webloc_path


def cmd_mark_uploaded(args: argparse.Namespace) -> None:
    file_ids = json.loads(args.file_ids_json) if args.file_ids_json else {}

    def _op(data: Dict):
        if args.key not in data["items"]:
            raise KeyError(f"队列中未找到 key: {args.key}")
        it = data["items"][args.key]
        it["status"] = "archived_to_gdrive"
        it["gdrive_folder_id"] = args.folder_id
        it["gdrive_folder_url"] = f"https://drive.google.com/drive/folders/{args.folder_id}"
        it["gdrive_file_ids"] = file_ids
        it["uploaded_at"] = format_dt(now_cn())
        if args.root_id:
            data["gdrive_root_id"] = args.root_id
        if args.series_folder_id:
            data["gdrive_series_folder_ids"][it["series_folder"]] = args.series_folder_id
        data["local_cleanup_policy"] = "keep_under_10mb_plus_webloc_after_verified_upload"
        data["local_keep_max_mb"] = 10.0
        ep_dir = Path(it["local_dir"])
        if ep_dir.is_dir():
            wb = write_webloc(ep_dir, args.folder_id)
            it["webloc_path"] = str(wb)
        return it

    it = with_locked_queue(_op)
    print(f"[ARCHIVED ✅] {it['key']} -> {it['gdrive_folder_url']} at {it['uploaded_at']}")
    if it.get("webloc_path"):
        print(f"  [WEBLOC] 已生成云盘快捷入口: {it['webloc_path']}")


def cmd_prune_large_local(args: argparse.Namespace) -> None:
    """安全释放已核验上云且体积 > max_mb 的大视频文件（移至 ~/.Trash，保留 <=10MB 轻量文件与 .webloc）"""
    import shutil

    max_bytes = int(args.max_mb * 1024 * 1024)
    trash_dir = Path.home() / ".Trash"
    trash_dir.mkdir(exist_ok=True)
    data = load_queue_unlocked()
    targets = [args.key] if args.key else sorted(data["items"].keys())
    moved = []

    for key in targets:
        it = data["items"].get(key)
        if not it or it.get("status") != "archived_to_gdrive":
            continue
        if not it.get("gdrive_folder_id") or not it.get("gdrive_file_ids"):
            print(f"[SKIP] {key}: 缺少云端校验 ID，拒绝清理本地文件")
            continue
        ep_dir = Path(it["local_dir"])
        if not ep_dir.is_dir():
            continue
        write_webloc(ep_dir, it["gdrive_folder_id"])
        for p in sorted(ep_dir.iterdir()):
            if not p.is_file() or p.name.startswith("."):
                continue
            if p.suffix.lower() not in {".mp4", ".mov"}:
                continue
            sz = p.stat().st_size
            if sz <= max_bytes:
                print(f"[KEEP <= {args.max_mb}MB] {p.name} ({sz/1024/1024:.2f} MB)")
                continue
            # 确认正式交付件确实已在 gdrive_file_ids 中登记（或仅为 20s 样片）
            is_preview = ("样片" in p.name or "20s" in p.name.lower() or p.name.startswith("preview_"))
            if not is_preview and p.name not in it["gdrive_file_ids"]:
                print(f"[SKIP UNVERIFIED] {p.name} 未在云端已核验清单中，保留不清理")
                continue
            dest = trash_dir / f"{it['episode']}__{p.name}"
            if dest.exists():
                dest = trash_dir / f"{it['episode']}__{int(now_cn().timestamp())}__{p.name}"
            if args.dry_run:
                print(f"[DRY-RUN -> Trash] {p} ({sz/1024/1024:.2f} MB)")
            else:
                shutil.move(str(p), str(dest))
                moved.append({"key": key, "file": p.name, "size_mb": round(sz / 1024 / 1024, 2), "trash": str(dest)})
                print(f"[MOVED TO TRASH] {p.name} ({sz/1024/1024:.2f} MB) -> {dest}")

    if not args.dry_run and moved:
        def _record(d: Dict):
            for m in moved:
                d["items"][m["key"]].setdefault("local_pruned_files", []).append(m)
        with_locked_queue(_record)
        total_freed = sum(m["size_mb"] for m in moved)
        print(f"[FREED] 共安全释放 {total_freed:.2f} MB（已移入废纸篓，桌面均保留 .webloc 云盘入口及 <= {args.max_mb}MB 轻量文件）")


def cmd_cleanup_extras(args: argparse.Namespace) -> None:
    """清理指定期数目录（或桌面全部已有正片的期数）中的 20s/30s 样片、测试片及附属文件。"""
    targets: List[Path] = []
    if args.dir:
        targets.append(Path(args.dir).expanduser().resolve())
    elif args.all_finished:
        if DESKTOP_ROOT.is_dir():
            for sdir in sorted(DESKTOP_ROOT.iterdir()):
                if not sdir.is_dir() or is_skip_dir(sdir.name):
                    continue
                for ep_dir in sorted(sdir.iterdir()):
                    if ep_dir.is_dir() and not is_skip_dir(ep_dir.name) and has_final_video(ep_dir):
                        targets.append(ep_dir)
    else:
        raise ValueError("请提供 --dir <目录> 或 --all-finished")

    total = 0
    total_mb = 0.0
    for ep_dir in targets:
        print(f"[CHECK] {ep_dir}")
        removed = cleanup_episode_extras(
            ep_dir,
            dry_run=args.dry_run,
            include_docs=args.include_docs,
            hard_delete=args.hard,
        )
        total += len(removed)
        total_mb += sum(x["size_mb"] for x in removed)
    print(f"[CLEANUP DONE] 共{'预计' if args.dry_run else ''}清理 {total} 个样片/测试附属文件，释放 {total_mb:.2f} MB")


def cmd_set_drive_ids(args: argparse.Namespace) -> None:
    series_ids = json.loads(args.series_ids_json) if args.series_ids_json else {}

    def _op(data: Dict):
        if args.root_id:
            data["gdrive_root_id"] = args.root_id
        for k, v in series_ids.items():
            data["gdrive_series_folder_ids"][k] = v

    with_locked_queue(_op)
    print("[OK] 已更新 Google Drive 根目录与分类 Folder ID 映射。")


def main() -> None:
    parser = argparse.ArgumentParser(description="VideoFactory · 72h 留存 -> Google Drive 分类归档队列工具")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_reg = sub.add_parser("register", help="成片发布后登记入 72h 留存归档队列")
    p_reg.add_argument("--series", default="", help="可选：自定义云盘分类文件夹名（留空自动取 --dir 上级目录名）")
    p_reg.add_argument("--episode", default="", help="期数文件夹名（默认取 --dir 目录名）")
    p_reg.add_argument("--dir", required=True, help="桌面成品期数目录路径")
    p_reg.add_argument("--published-at", default="", help="发布 ISO 时间（默认当前时间）")
    p_reg.add_argument("--retention-hours", type=int, default=None, help="留存小时数（默认 72h = 3天）")
    p_reg.add_argument("--notes", default="", help="备注")
    p_reg.add_argument("--force", action="store_true", help="即使已归档也重新登记")
    p_reg.add_argument("--no-cleanup", action="store_true", help="跳过自动清理样片/测试文件")
    p_reg.add_argument("--include-docs", action="store_true", help="连同 .md/.txt/.srt 附属文档一起清理")
    p_reg.set_defaults(func=cmd_register)

    p_clean = sub.add_parser("cleanup-extras", help="删除 20s/30s 样片、测试片、预检图等一切非正片附属文件")
    p_clean.add_argument("--dir", default="", help="指定要清理的期数目录")
    p_clean.add_argument("--all-finished", action="store_true", help="一键扫荡交付目录下所有已有正片的期数目录")
    p_clean.add_argument("--include-docs", action="store_true", help="同时清理 .md/.txt/.srt 等附属文档")
    p_clean.add_argument("--hard", action="store_true", help="直接永久删除（默认安全移至废纸篓）")
    p_clean.add_argument("--dry-run", action="store_true", help="仅预览待清理文件，不实际删除")
    p_clean.set_defaults(func=cmd_cleanup_extras)

    p_scan = sub.add_parser("scan", help="自动扫描交付目录下各分类子目录并补录未登记期数")
    p_scan.set_defaults(func=cmd_scan)

    p_due = sub.add_parser("due", help="查看已满 3 天待传 / 留存期内 / 已归档三类清单")
    p_due.add_argument("--json", action="store_true", help="输出 JSON 格式")
    p_due.set_defaults(func=cmd_due)

    p_mark = sub.add_parser("mark-uploaded", help="上传并核验 Google Drive 后回写归档完成状态")
    p_mark.add_argument("--key", required=True, help="队列项 key，格式: <分类文件夹>/<期数文件夹>")
    p_mark.add_argument("--folder-id", required=True, help="Google Drive 远端期数文件夹 ID")
    p_mark.add_argument("--file-ids-json", default="{}", help="已上传文件名到 Drive File ID 的 JSON 映射")
    p_mark.add_argument("--root-id", default="", help="可选：回写 Google Drive 根目录 ID")
    p_mark.add_argument("--series-folder-id", default="", help="可选：回写对应分类文件夹 ID")
    p_mark.set_defaults(func=cmd_mark_uploaded)

    p_ids = sub.add_parser("set-drive-ids", help="保存 Google Drive 根目录与分类 Folder ID")
    p_ids.add_argument("--root-id", default="", help="Google Drive 归档根目录 ID")
    p_ids.add_argument("--series-ids-json", default="{}", help="分类名到 Folder ID 的 JSON 映射")
    p_ids.set_defaults(func=cmd_set_drive_ids)

    p_prune = sub.add_parser("prune-large-local", help="对已核验上云的期数：生成 .webloc 快捷入口并将 >10MB 的大视频安全移至废纸篓")
    p_prune.add_argument("--key", default="", help="可选：只处理指定 key；留空处理所有已核验上云期数")
    p_prune.add_argument("--max-mb", type=float, default=10.0, help="本地保留大小阈值（默认 10 MB）")
    p_prune.add_argument("--dry-run", action="store_true", help="仅预览不实际移动")
    p_prune.set_defaults(func=cmd_prune_large_local)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
