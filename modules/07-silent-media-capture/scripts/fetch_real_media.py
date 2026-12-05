#!/usr/bin/env python3
"""
VideoFactory v3.0 · Silent CLI Media & Anti-429 B-Roll Fetcher (fetch_real_media.py)
------------------------------------------------------------------------------------
1. Fetch high-res real photos & multi-photo packs from Wikimedia Commons / Wikipedia.
2. Quietly download & slice 3–10s 1080p 30fps H.264 B-roll clips via `yt-dlp` + `ffmpeg`
   with polite anti-429 rate-limiting and multi-client fallback (ZERO browser windows opened!).
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request

UA = "VideoFactoryMediaFetcher/3.0 (https://github.com/bianhai-111/heipik-video-factory)"


def http_get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download_file(url: str, out_path: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = resp.read()
    with open(out_path, "wb") as f:
        f.write(data)
    print(f"OK downloaded {len(data):,} bytes -> {out_path}")


def search_wikimedia_photo(query: str, out_path: str, min_width: int = 800, limit: int = 10) -> None:
    params = urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrnamespace": "6",
        "gsrlimit": str(limit),
        "prop": "imageinfo",
        "iiprop": "url|size|mime|extmetadata",
        "iiurlwidth": "1400",
    })
    url = f"https://commons.wikimedia.org/w/api.php?{params}"
    data = http_get_json(url)
    pages = list(data.get("query", {}).get("pages", {}).values())
    if not pages:
        raise RuntimeError(f"No Wikimedia results for: {query}")

    candidates = []
    for p in pages:
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime not in ("image/jpeg", "image/png", "image/webp"):
            continue
        w = info.get("width", 0)
        h = info.get("height", 0)
        if w < min_width or h < 500:
            continue
        dl_url = info.get("thumburl") or info.get("url")
        title = p.get("title", "")
        candidates.append((p.get("index", 99), w * h, title, dl_url, info.get("url")))

    if not candidates:
        raise RuntimeError(f"No suitable high-res photo found on Wikimedia for: {query}")

    candidates.sort(key=lambda x: x[0])
    chosen = candidates[0]
    print(f"Chosen Wikimedia: {chosen[2]} -> {chosen[3]}")
    download_file(chosen[3], out_path)


def fetch_video_broll(query_or_url: str, out_path: str, start_sec: float = 5.0, duration: float = 6.0) -> None:
    """Silent CLI video slicer with polite single-stream pacing to avoid YouTube HTTP 429."""
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    tmp_raw = out_path + ".raw.mp4"
    target = query_or_url if query_or_url.startswith("http") else f"ytsearch1:{query_or_url}"
    end_sec = start_sec + duration + 1.0

    base_args = [
        "yt-dlp",
        "-f", "bestvideo[height<=1080][ext=mp4]/best[height<=1080][ext=mp4]/bestvideo[height<=1080]",
        "--download-sections", f"*{start_sec}-{end_sec}",
        "--force-keyframes-at-cuts",
        "--sleep-requests", "1.5",
        "--retries", "3",
        "--fragment-retries", "3",
        "--concurrent-fragments", "1",
        "--no-playlist",
        "-o", tmp_raw,
    ]
    attempts = [
        base_args + [target],
        base_args + ["--extractor-args", "youtube:player_client=android_vr,ios,web", "--sleep-interval", "2", target],
    ]
    last_err = None
    for idx, cmd in enumerate(attempts, 1):
        if os.path.exists(tmp_raw):
            os.remove(tmp_raw)
        print(f"Running silent yt-dlp (attempt {idx}/{len(attempts)}):", " ".join(cmd))
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode == 0 and os.path.exists(tmp_raw) and os.path.getsize(tmp_raw) > 10_000:
            last_err = None
            break
        last_err = (res.stderr or res.stdout or f"exit {res.returncode}")[-500:]
        print(f"  WARN attempt {idx} failed: {last_err}", file=sys.stderr)
    if last_err is not None:
        raise RuntimeError(f"Silent yt-dlp failed after retries: {last_err}")

    ff_cmd = [
        "ffmpeg", "-y", "-i", tmp_raw,
        "-t", str(duration),
        "-an", "-r", "30",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20", "-pix_fmt", "yuv420p",
        out_path,
    ]
    subprocess.run(ff_cmd, check=True)
    if os.path.exists(tmp_raw):
        os.remove(tmp_raw)
    print(f"OK B-roll clip -> {out_path}")


def fetch_wikipedia_portrait(person_name: str, out_path: str, thumb_size: int = 1400) -> None:
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "titles": person_name,
        "prop": "pageimages",
        "pithumbsize": str(thumb_size),
    })
    data = http_get_json(url)
    page = next(iter(data.get("query", {}).get("pages", {}).values()), {})
    thumb = page.get("thumbnail", {})
    if not thumb.get("source"):
        raise RuntimeError(f"No Wikipedia portrait found for: {person_name}")
    print(f"Chosen Wikipedia portrait for {person_name} -> {thumb['source']}")
    download_file(thumb["source"], out_path)


def search_wikimedia_multi(query: str, out_dir: str, count: int = 5, min_width: int = 800) -> None:
    """Fetch multiple distinct photos of the same subject/person to prevent visual repetition."""
    os.makedirs(out_dir, exist_ok=True)
    params = urllib.parse.urlencode({
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrnamespace": "6",
        "gsrlimit": str(max(count * 3, 15)),
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": "1400",
    })
    data = http_get_json(f"https://commons.wikimedia.org/w/api.php?{params}")
    pages = list(data.get("query", {}).get("pages", {}).values())
    candidates = []
    for p in pages:
        infos = p.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        if info.get("mime", "") not in ("image/jpeg", "image/png", "image/webp"):
            continue
        if info.get("width", 0) < min_width or info.get("height", 0) < 500:
            continue
        dl_url = info.get("thumburl") or info.get("url")
        candidates.append((p.get("index", 99), p.get("title", ""), dl_url))

    candidates.sort(key=lambda x: x[0])
    saved = 0
    for _, title, dl_url in candidates:
        if saved >= count:
            break
        ext = ".png" if dl_url.lower().endswith(".png") else ".jpg"
        out_path = os.path.join(out_dir, f"opt_{saved + 1:02d}{ext}")
        try:
            print(f"[{saved + 1}/{count}] {title} -> {dl_url}")
            download_file(dl_url, out_path)
            saved += 1
        except Exception as e:
            print(f"Skip {title}: {e}", file=sys.stderr)
    if saved == 0:
        raise RuntimeError(f"No multi-photo results downloaded for: {query}")
    print(f"OK downloaded {saved} distinct photos into {out_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="VideoFactory Silent Real Media Fetcher")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_port = sub.add_parser("portrait", help="Fetch crisp Wikipedia infobox portrait")
    p_port.add_argument("person_name", help="English Wikipedia page title")
    p_port.add_argument("-o", "--out", required=True)

    p_img = sub.add_parser("photo", help="Search & download high-res Wikimedia Commons photo")
    p_img.add_argument("query")
    p_img.add_argument("-o", "--out", required=True)
    p_img.add_argument("--min-width", type=int, default=800)

    p_multi = sub.add_parser("multi-photo", help="Fetch multiple distinct photos of the same subject")
    p_multi.add_argument("query")
    p_multi.add_argument("-o", "--out-dir", required=True)
    p_multi.add_argument("--count", type=int, default=5)
    p_multi.add_argument("--min-width", type=int, default=800)

    p_vid = sub.add_parser("video", help="Download & trim real B-roll clip via polite anti-429 yt-dlp")
    p_vid.add_argument("target", help="URL or search query")
    p_vid.add_argument("-o", "--out", required=True)
    p_vid.add_argument("--start", type=float, default=5.0)
    p_vid.add_argument("--duration", type=float, default=6.0)

    args = parser.parse_args()
    if args.cmd == "portrait":
        fetch_wikipedia_portrait(args.person_name, args.out)
    elif args.cmd == "photo":
        search_wikimedia_photo(args.query, args.out, args.min_width)
    elif args.cmd == "multi-photo":
        search_wikimedia_multi(args.query, args.out_dir, args.count, args.min_width)
    elif args.cmd == "video":
        fetch_video_broll(args.target, args.out, args.start, args.duration)


if __name__ == "__main__":
    main()
