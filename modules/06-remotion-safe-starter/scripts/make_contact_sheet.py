#!/usr/bin/env python3
"""
VideoFactory · 素材/抽帧一键拼联系表工具 (make_contact_sheet.py)
------------------------------------------------------------
核心省 Token 原理（零视觉降级）：
  以前：大模型逐张 `read_file` 看 20–30 张素材/视频截帧 -> 灌入 30 倍多模态图片 Token 且污染后续每步历史。
  现在：本脚本用极低内存（<40MB）将文件夹图片或视频按需抽帧，拼成带编号/分辨率/低分红标提醒的 4x4 联系表，
       大模型只需 `read_file` 1–2 张联系表即可一次完成全量选图与验片！

用法：
  # 1. 拼图片目录为编号联系表（每张最多 16 格）
  python3 make_contact_sheet.py --dir ./real_assets --out ./_sheets/assets_sheet.jpg

  # 2. 对目录中所有视频每秒/指定点抽帧拼联系表（写代码前定死干净无字幕区间）
  python3 make_contact_sheet.py --videos ./real_assets/*.mp4 --step 2.0 --out ./_sheets/videos_sheet.jpg

  # 3. 拼指定图片列表
  python3 make_contact_sheet.py --files a.jpg b.png c.jpg --out ./_sheets/pick.jpg
"""
import argparse
import glob
import json
import math
import os
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont

IMG_EXTS = (".jpg", ".jpeg", ".png", ".webp")
VID_EXTS = (".mp4", ".mov", ".webm", ".mkv")


def load_font(size: int):
    for p in [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Helvetica.ttc",
    ]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def probe_video_duration(path: str) -> float:
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", path,
            ],
            text=True,
        ).strip()
        return float(out)
    except Exception:
        return 0.0


def probe_video_size(path: str):
    try:
        out = subprocess.check_output(
            [
                "ffprobe", "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=width,height", "-of", "csv=p=0", path,
            ],
            text=True,
        ).strip()
        w, h = out.split(",")
        return int(w), int(h)
    except Exception:
        return 0, 0


def build_sheet(tiles, out_path: str, cols: int = 4, cell_w: int = 380, cell_h: int = 280, title: str = ""):
    if not tiles:
        return []
    per_page = cols * 4  # max 16 tiles per sheet
    pages = math.ceil(len(tiles) / per_page)
    saved = []
    f_title = load_font(22)
    f_lbl = load_font(16)
    f_meta = load_font(14)

    base, ext = os.path.splitext(out_path)
    if not ext:
        ext = ".jpg"
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)

    for p in range(pages):
        chunk = tiles[p * per_page : (p + 1) * per_page]
        rows = math.ceil(len(chunk) / cols)
        hdr_h = 46 if title else 16
        label_h = 42
        pad = 12
        W = cols * (cell_w + pad) + pad
        H = hdr_h + rows * (cell_h + label_h + pad) + pad
        canvas = Image.new("RGB", (W, H), (15, 18, 24))
        draw = ImageDraw.Draw(canvas)
        if title:
            page_txt = f" ({p+1}/{pages})" if pages > 1 else ""
            draw.text((pad, 10), f"{title}{page_txt}", fill=(242, 246, 252), font=f_title)

        for idx, item in enumerate(chunk):
            r, c = divmod(idx, cols)
            ox = pad + c * (cell_w + pad)
            oy = hdr_h + r * (cell_h + label_h + pad)
            low_res = item.get("low_res", False)
            border_col = (239, 68, 68) if low_res else (56, 68, 92)
            draw.rectangle([ox - 1, oy - 1, ox + cell_w + 1, oy + cell_h + label_h + 1], fill=(24, 29, 40), outline=border_col, width=2)

            try:
                im = Image.open(item["img_path"]).convert("RGB")
                im.thumbnail((cell_w - 8, cell_h - 8), Image.LANCZOS)
                px = ox + (cell_w - im.width) // 2
                py = oy + (cell_h - im.height) // 2
                canvas.paste(im, (px, py))
            except Exception:
                draw.text((ox + 12, oy + cell_h // 2), "READ ERROR", fill=(239, 68, 68), font=f_lbl)

            # Badge index
            badge = f"#{item['num']:02d}"
            draw.rectangle([ox + 6, oy + 6, ox + 56, oy + 32], fill=(15, 23, 42))
            draw.text((ox + 12, oy + 9), badge, fill=(250, 204, 21), font=f_lbl)
            if low_res:
                draw.rectangle([ox + cell_w - 84, oy + 6, ox + cell_w - 6, oy + 32], fill=(220, 38, 38))
                draw.text((ox + cell_w - 78, oy + 9), "<720p!", fill=(255, 255, 255), font=f_meta)

            draw.text((ox + 6, oy + cell_h + 4), item["label"][:34], fill=(235, 240, 248), font=f_lbl)
            draw.text((ox + 6, oy + cell_h + 24), item["meta"][:40], fill=(148, 163, 184), font=f_meta)

        page_out = out_path if pages == 1 else f"{base}_p{p+1:02d}{ext}"
        canvas.save(page_out, quality=88)
        saved.append(page_out)
    return saved


def main():
    ap = argparse.ArgumentParser(description="VideoFactory 省Token素材与视频抽帧联系表生成器")
    ap.add_argument("--dir", help="递归扫描图片目录")
    ap.add_argument("--files", nargs="+", help="显式指定图片文件列表")
    ap.add_argument("--videos", nargs="+", help="指定视频文件列表（按时间抽帧拼表）")
    ap.add_argument("--step", type=float, default=2.0, help="视频抽帧步长秒数（默认 2.0s，每片最多抽 6 帧）")
    ap.add_argument("--max-per-video", type=int, default=4, help="每段视频最多抽几帧（默认 4）")
    ap.add_argument("--cols", type=int, default=4, help="列数（默认 4）")
    ap.add_argument("--out", required=True, help="输出联系表 jpg 路径")
    ap.add_argument("--title", default="VideoFactory 素材联系表", help="联系表标题")
    args = ap.parse_args()

    tiles = []
    manifest = []
    tmpdir = tempfile.mkdtemp(prefix="heipik_sheet_")

    try:
        # Collect images
        img_paths = []
        if args.dir:
            for root, _, files in os.walk(args.dir):
                for fn in sorted(files):
                    if fn.startswith("_") or fn.startswith("."):
                        continue
                    if fn.lower().endswith(IMG_EXTS):
                        img_paths.append(os.path.join(root, fn))
        if args.files:
            for pattern in args.files:
                img_paths.extend(sorted(glob.glob(pattern)) or ([pattern] if os.path.exists(pattern) else []))

        for p in img_paths:
            try:
                with Image.open(p) as im:
                    w, h = im.size
            except Exception:
                w, h = 0, 0
            num = len(tiles) + 1
            low_res = (max(w, h) < 720)
            rel = os.path.relpath(p, args.dir) if args.dir else os.path.basename(p)
            tiles.append({
                "num": num,
                "img_path": p,
                "label": rel,
                "meta": f"{w}x{h} | {os.path.getsize(p)//1024}KB",
                "low_res": low_res,
            })
            manifest.append({"num": num, "type": "image", "path": os.path.abspath(p), "w": w, "h": h, "low_res": low_res})

        # Collect videos
        vid_paths = []
        if args.videos:
            for pattern in args.videos:
                vid_paths.extend(sorted(glob.glob(pattern)) or ([pattern] if os.path.exists(pattern) else []))
        elif args.dir:
            for root, _, files in os.walk(args.dir):
                for fn in sorted(files):
                    if fn.lower().endswith(VID_EXTS):
                        vid_paths.append(os.path.join(root, fn))

        for vp in vid_paths:
            dur = probe_video_duration(vp)
            vw, vh = probe_video_size(vp)
            low_res = (min(vw, vh) < 720) if (vw and vh) else False
            if dur <= 0.2:
                continue
            n_frames = min(args.max_per_video, max(1, int(dur / max(0.5, args.step)) + 1))
            stamps = [round(dur * (i + 0.15) / n_frames, 2) for i in range(n_frames)]
            base_name = os.path.basename(vp)
            for t in stamps:
                num = len(tiles) + 1
                frame_out = os.path.join(tmpdir, f"v_{num:03d}.jpg")
                subprocess.run(
                    ["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", vp, "-vframes", "1", "-q:v", "3", frame_out],
                    check=False,
                )
                if os.path.exists(frame_out):
                    tiles.append({
                        "num": num,
                        "img_path": frame_out,
                        "label": f"{base_name} @{t:.1f}s",
                        "meta": f"VID {vw}x{vh} | dur={dur:.1f}s",
                        "low_res": low_res,
                    })
                    manifest.append({
                        "num": num, "type": "video_frame", "path": os.path.abspath(vp),
                        "timestamp_sec": t, "w": vw, "h": vh, "duration_sec": round(dur, 2), "low_res": low_res,
                    })

        sheets = build_sheet(tiles, args.out, cols=args.cols, title=args.title)
        manifest_path = os.path.splitext(args.out)[0] + "_manifest.json"
        with open(manifest_path, "w", encoding="utf-8") as f:
            json.dump({"sheets": sheets, "total_tiles": len(tiles), "items": manifest}, f, ensure_ascii=False, indent=2)

        low_cnt = sum(1 for m in manifest if m["low_res"])
        print(json.dumps({
            "status": "OK",
            "total_tiles": len(tiles),
            "low_res_warnings": low_cnt,
            "sheets": sheets,
            "manifest": manifest_path,
        }, ensure_ascii=False, indent=2))
    finally:
        import shutil
        shutil.rmtree(tmpdir, ignore_errors=True)


if __name__ == "__main__":
    main()
