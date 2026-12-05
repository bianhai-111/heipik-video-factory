#!/usr/bin/env python3
"""
VideoFactory · 超低内存自动配音听检 + 毫秒级逐字卡点生成器 (qa_voice_auto.py)
--------------------------------------------------------------------------
核心能力（单次 Metal Whisper 推理一箭双雕，峰值仅 ~0.52GB，与 IndexTTS-2 互斥零增峰值内存！）：
  1. 自动配音质检（省 90% 音频听检 Token）：
     - 中英混合逐字 ASR 比对原台词，标红漏字/多字/错读切片；
     - FFmpeg 声学体检（削波爆音 / 过轻 / 内部异常静音断层 / 语速异常）；
     - 全绿切片无需大模型 read_file 逐条听，仅亲耳复听标红句 + 合轨前 20s！
  2. 【6.0 升级】毫秒级逐字时间轴 (`word_timeline.json`)：
     - 利用 whisper-cli `-ojf` 在同一次推理中零额外成本导出每个中文字/英文词的毫秒起止时间；
     - 若 audio-dir 中存在 `your_tts_or_mic_pipeline.py` 生成的 `timeline.json`，自动叠加每句全局偏移，
       输出全片精确到 30fps 帧号的 `word_timeline.json`（让红章、巨字、荧光笔、Foley 精准卡在关键词出口那一帧！）。

用法：
  python3 qa_voice_auto.py --script script_av.json --audio-dir ./audio
  python3 qa_voice_auto.py --wav clip.wav --text "朋友们今天不聊大模型" --out-words ./words.json
  python3 qa_voice_auto.py --lookup ./audio/word_timeline.json --keyword "大模型"
"""
import argparse
import difflib
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

STUDIO_ROOT = os.path.expanduser(os.environ.get("VIDEO_FACTORY_ROOT", "."))
LOCAL_LOCK = os.path.expanduser(os.environ.get("VOICE_LOCK_FILE", "/tmp/.video_factory_voice.lock"))
WHISPER_MODEL = os.path.expanduser(os.environ.get("WHISPER_MODEL", os.path.join(STUDIO_ROOT, "models", "whisper", "ggml-small-q5_1.bin")))
FPS = 30

CN_NUM_MAP = {
    "零": "0", "〇": "0", "一": "1", "二": "2", "两": "2", "三": "3", "四": "4",
    "五": "5", "六": "6", "七": "7", "八": "8", "九": "9", "十": "", "百": "", "千": "", "万": "", "亿": "",
}
T2S = str.maketrans(
    "這為來時個國會發說長學開關門問間點對從經過點機業實線體無萬億錢賣買頭裡後讓給還進過發現當點數動畫視頻軟件網頁免費開源團隊遊戲開發者獨立真實賬單",
    "这为来时个国会发说长学开关门问间点对从经过点机业实线体无万亿钱买卖头里后让给还进过发现当点数动画视频软件网页免费开源团队游戏开发者独立真实账单",
)


def normalize_text(s: str) -> str:
    s = (s or "").translate(T2S).lower()
    return re.sub(r"[^\w\u4e00-\u9fff]+", "", s)


def normalize_for_diff(s: str) -> str:
    return "".join(CN_NUM_MAP.get(ch, ch) for ch in normalize_text(s))


def acoustic_check(wav_path: str) -> dict:
    dur = 0.0
    try:
        dur = float(
            subprocess.check_output(
                ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", wav_path],
                text=True,
            ).strip()
        )
    except Exception:
        pass

    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", wav_path, "-af", "volumedetect,silencedetect=noise=-38dB:d=0.85", "-f", "null", "-"],
        capture_output=True,
        text=True,
    )
    err = p.stderr
    m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", err)
    m_mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", err)
    silences = [float(x) for x in re.findall(r"silence_duration:\s*([\d.]+)", err)]
    return {
        "duration_sec": round(dur, 2),
        "max_db": float(m_max.group(1)) if m_max else -99.0,
        "mean_db": float(m_mean.group(1)) if m_mean else -99.0,
        "long_silences": [round(x, 2) for x in silences],
    }


def whisper_transcribe_with_words(wav_path: str, whisper_bin: str, model_path: str):
    """Single Metal pass returning (full_text, word_tokens_list)."""
    tmpdir = tempfile.mkdtemp(prefix="vf_asr_")
    try:
        wav16 = os.path.join(tmpdir, "in16k.wav")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-i", wav_path, "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav16],
            check=True,
        )
        out_base = os.path.join(tmpdir, "out")
        subprocess.run(
            [
                whisper_bin, "-m", model_path, "-f", wav16,
                "-l", "zh", "-ojf", "-of", out_base, "-t", "4",
                "--prompt", "以下是简体中文短视频旁白，包含AI、GitHub、Steam、Claude、Stripe等英文词。",
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        jpath = out_base + ".json"
        if not os.path.exists(jpath):
            return "", []
        data = json.load(open(jpath, encoding="utf-8", errors="ignore"))
        full_parts = []
        words = []
        for seg in data.get("transcription", []):
            seg_txt = (seg.get("text") or "").strip()
            if seg_txt:
                full_parts.append(seg_txt)
            for tk in seg.get("tokens", []):
                raw = (tk.get("text") or "").translate(T2S)
                # Skip special control tokens like [_BEG_], [_TT_100]
                if not raw or raw.startswith("[_"):
                    continue
                cleaned = raw.strip()
                if not cleaned:
                    continue
                off = tk.get("offsets") or {}
                s_ms = int(off.get("from", 0))
                e_ms = int(off.get("to", s_ms))
                words.append({
                    "word": cleaned,
                    "start_ms": s_ms,
                    "end_ms": e_ms,
                    "start_frame": round(s_ms / 1000.0 * FPS),
                    "end_frame": round(e_ms / 1000.0 * FPS),
                })
        return "".join(full_parts).translate(T2S), words
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def check_one(cid: str, wav_path: str, expected_text: str, whisper_bin: str, model_path: str, clip_offset_ms: int = 0) -> dict:
    issues = []
    if not os.path.exists(wav_path):
        return {"id": cid, "wav": wav_path, "pass": False, "issues": ["FILE_MISSING"], "words": []}

    ac = acoustic_check(wav_path)
    if ac["duration_sec"] < 0.35:
        issues.append(f"TOO_SHORT({ac['duration_sec']}s)")
    # Broadcast-limited vocals naturally touch -0.1..0.0dB peaks (mean_db ~ -14..-18dB);
    # only flag true brickwalled/overdriven distortion (max>=0.0dB AND excessively hot mean_db>-10dB).
    if ac["max_db"] >= 0.0 and ac["mean_db"] > -10.0:
        issues.append(f"HARD_CLIPPING(max={ac['max_db']}dB,mean={ac['mean_db']}dB)")
    if ac["mean_db"] < -29.0:
        issues.append(f"TOO_QUIET({ac['mean_db']}dB)")
    if ac["long_silences"]:
        issues.append(f"INTERNAL_SILENCE({ac['long_silences']}s)")

    exp_clean = normalize_text(expected_text)
    cps = len(exp_clean) / max(0.2, ac["duration_sec"])
    if len(exp_clean) >= 6 and (cps < 1.8 or cps > 9.5):
        issues.append(f"ABNORMAL_SPEED({cps:.1f} chars/s)")

    heard = ""
    sim = 1.0
    words = []
    if whisper_bin and os.path.exists(model_path):
        try:
            heard, raw_words = whisper_transcribe_with_words(wav_path, whisper_bin, model_path)
            for w in raw_words:
                abs_s = clip_offset_ms + w["start_ms"]
                abs_e = clip_offset_ms + w["end_ms"]
                words.append({
                    "clip_id": cid,
                    "word": w["word"],
                    "start_ms": abs_s,
                    "end_ms": abs_e,
                    "start_frame": round(abs_s / 1000.0 * FPS),
                    "end_frame": round(abs_e / 1000.0 * FPS),
                })
            a = normalize_for_diff(expected_text)
            b = normalize_for_diff(heard)
            sim = difflib.SequenceMatcher(None, a, b).ratio() if a else 1.0
            thresh = 0.72 if re.search(r"[a-zA-Z]{4,}", expected_text) else 0.78
            if sim < thresh:
                issues.append(f"ASR_MISMATCH(sim={sim:.2f})")
        except Exception as e:
            issues.append(f"ASR_ERR({e})")

    return {
        "id": cid,
        "wav": os.path.abspath(wav_path),
        "pass": len(issues) == 0,
        "sim": round(sim, 3),
        "cps": round(cps, 2),
        "acoustic": ac,
        "expected": expected_text,
        "heard": heard,
        "issues": issues,
        "words": words,
    }


def load_clip_offsets_ms(audio_dir: str) -> dict:
    """Read timeline.json produced by your_tts_or_mic_pipeline.py to compute absolute ms offsets."""
    offsets = {}
    tpath = os.path.join(audio_dir, "timeline.json")
    if not os.path.exists(tpath):
        return offsets
    try:
        td = json.load(open(tpath, encoding="utf-8"))
        items = td if isinstance(td, list) else (td.get("clips") or td.get("segments") or td.get("timeline") or [])
        for it in items:
            cid = it.get("id") or it.get("clip_id")
            if not cid:
                continue
            if "start_sec" in it:
                offsets[cid] = int(round(float(it["start_sec"]) * 1000))
            elif "start_frame" in it:
                offsets[cid] = int(round(int(it["start_frame"]) / FPS * 1000))
    except Exception:
        pass
    return offsets


def load_jobs_from_script(script_path: str, audio_dir: str):
    data = json.load(open(script_path, encoding="utf-8"))
    segs = data if isinstance(data, list) else (data.get("segments") or data.get("scenes") or data.get("beats") or [])
    offsets = load_clip_offsets_ms(audio_dir)
    jobs = []
    running_ms = 0
    for idx, seg in enumerate(segs):
        cid = seg.get("id") or seg.get("clip_id") or f"{idx+1:02d}"
        text = seg.get("tts_text") or seg.get("narration") or seg.get("text") or seg.get("vo") or ""
        if not text.strip():
            continue
        candidates = [
            os.path.join(audio_dir, "clips", f"{cid}_sm7b_48k.wav"),
            os.path.join(audio_dir, f"{cid}_sm7b_48k.wav"),
            os.path.join(audio_dir, f"{cid}.wav"),
            os.path.join(audio_dir, f"{cid}_sm7b.wav"),
            os.path.join(audio_dir, f"seg_{idx+1:02d}.wav"),
            os.path.join(audio_dir, f"{idx+1:02d}_{cid}.wav"),
        ]
        found = next((c for c in candidates if os.path.exists(c)), candidates[0])
        off_ms = offsets.get(cid, running_ms)
        jobs.append((cid, found, text, off_ms))
        if os.path.exists(found):
            try:
                dur = float(
                    subprocess.check_output(
                        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", found],
                        text=True,
                    ).strip()
                )
                running_ms = off_ms + int(round(dur * 1000))
            except Exception:
                pass
    return jobs


def lookup_keyword(word_timeline_path: str, keyword: str):
    data = json.load(open(word_timeline_path, encoding="utf-8"))
    words = data.get("words", [])
    target = normalize_text(keyword)
    if not target:
        return []
    raw_matches = []
    n = len(words)
    for i in range(n):
        first_norm = normalize_text(words[i]["word"])
        if not first_norm or target[0] not in first_norm:
            continue
        acc = ""
        for j in range(i, min(n, i + 10)):
            acc += normalize_text(words[j]["word"])
            if target in acc:
                raw_matches.append({
                    "keyword": keyword,
                    "matched_text": "".join(x["word"] for x in words[i : j + 1]),
                    "clip_id": words[i]["clip_id"],
                    "start_ms": words[i]["start_ms"],
                    "end_ms": words[j]["end_ms"],
                    "start_frame": words[i]["start_frame"],
                    "end_frame": words[j]["end_frame"],
                    "_span": j - i + 1,
                })
                break
            if len(acc) > len(target) + 3:
                break
    # Keep tightest match per end_ms
    by_end = {}
    for m in raw_matches:
        k = (m["clip_id"], m["end_ms"])
        if k not in by_end or m["_span"] < by_end[k]["_span"]:
            by_end[k] = m
    out = []
    for m in sorted(by_end.values(), key=lambda x: x["start_ms"]):
        m.pop("_span", None)
        out.append(m)
    return out


def main():
    ap = argparse.ArgumentParser(description="VideoFactory 低内存自动配音听检 + 毫秒级逐字卡点生成器")
    ap.add_argument("--script", help="script_av.json 路径")
    ap.add_argument("--audio-dir", help="切片 WAV 目录")
    ap.add_argument("--wav", help="单条 WAV 路径")
    ap.add_argument("--text", help="单条预期台词")
    ap.add_argument("--model", default=WHISPER_MODEL, help="whisper.cpp ggml 模型路径")
    ap.add_argument("--out-json", help="保存详细质检 JSON")
    ap.add_argument("--out-words", help="保存毫秒级逐字卡点 word_timeline.json 路径")
    ap.add_argument("--lookup", help="在已有 word_timeline.json 中反查关键词精确帧号")
    ap.add_argument("--keyword", help="搭配 --lookup 使用的关键词")
    args = ap.parse_args()

    if args.lookup and args.keyword:
        print(json.dumps(lookup_keyword(args.lookup, args.keyword), ensure_ascii=False, indent=2))
        return

    whisper_bin = shutil.which("whisper-cli") or shutil.which("whisper-cpp") or ""
    if not whisper_bin:
        print("WARNING: whisper-cli not found; running acoustic-only check!", file=sys.stderr)

    os.makedirs(os.path.dirname(LOCAL_LOCK), exist_ok=True)
    with open(LOCAL_LOCK, "w") as lock_f:
        fcntl.flock(lock_f, fcntl.LOCK_EX)
        try:
            results = []
            if args.wav:
                results.append(check_one("single", args.wav, args.text or "", whisper_bin, args.model, 0))
            elif args.script and args.audio_dir:
                jobs = load_jobs_from_script(args.script, args.audio_dir)
                for cid, wp, txt, off_ms in jobs:
                    results.append(check_one(cid, wp, txt, whisper_bin, args.model, off_ms))
            else:
                ap.error("Provide (--script & --audio-dir) OR (--wav & --text) OR (--lookup & --keyword)")
        finally:
            fcntl.flock(lock_f, fcntl.LOCK_UN)

    all_words = []
    for r in results:
        all_words.extend(r.pop("words", []))

    words_out = args.out_words or (os.path.join(args.audio_dir, "word_timeline.json") if args.audio_dir else None)
    if words_out and all_words:
        with open(words_out, "w", encoding="utf-8") as f:
            json.dump({"fps": FPS, "total_words": len(all_words), "words": all_words}, f, ensure_ascii=False, indent=2)

    flagged = [r for r in results if not r["pass"]]
    passed = [r for r in results if r["pass"]]
    summary = {
        "status": "PASS" if not flagged else "NEEDS_EAR_CHECK",
        "total": len(results),
        "passed": len(passed),
        "flagged_count": len(flagged),
        "whisper_active": bool(whisper_bin and os.path.exists(args.model)),
        "word_timeline": os.path.abspath(words_out) if (words_out and all_words) else None,
        "total_word_timestamps": len(all_words),
        "instruction_for_llm": (
            "全部切片 ASR+声学全绿，且已生成毫秒级 word_timeline.json 供关键词卡点！无需逐条 read_file 听切片，仅需听检合轨前 20s。"
            if not flagged
            else f"已生成毫秒级 word_timeline.json；仅需 read_file 亲耳复听以下 {len(flagged)} 条标红切片，其余 {len(passed)} 条已全绿跳过！"
        ),
        "flagged_clips": flagged,
    }
    if args.out_json:
        with open(args.out_json, "w", encoding="utf-8") as f:
            json.dump({"summary": summary, "all_clips": results}, f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    sys.exit(0 if not flagged else 2)


if __name__ == "__main__":
    main()
