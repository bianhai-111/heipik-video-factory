# HeipiK Video Factory — Architecture Blueprint

## 1. Design Principles
1. **100% Automated, Zero Manual NLE Clicking**: Every cut, keyframe, foley hit, subtitle, audit, and cloud archive is code-driven and reproducible.
2. **16GB Apple Silicon RAM Protection**: Heavy local ML models (TTS ~6.5GB, Metal Whisper ~500MB, Remotion Chromium PNG+ANGLE `--concurrency=4`) run **strictly sequentially** via a shared file lock (`.local_mlx_tts.lock`), eliminating OOM crashes.
3. **60%+ Token Savings Without Quality Compromise**:
   - Deterministic CLI scripts handle voice QA (`qa_voice_auto.py`), 4×4 contact-sheet verification (`make_contact_sheet.py`), halftone sticker generation (`make_heipik_halftone.py`), Google Flow browser batching (`run_google_flow_batch.mjs`), and triple-green audits (`produce_episode.py`).
   - LLM tokens are reserved exclusively for high-value creative decisions: viral scripting, bespoke topic-pure motion choreography, and visual eye-watch review.
4. **100% Topic-Pure High-Density Motion**: Never recycle unrelated clips from past episodes and never settle for slow-zooming static cards ("audiobook PPT" feel). Every `1.8–2.5s` delivers genuine visual state evolution, real relevant footage, or bespoke Remotion/Canvas kinetics.

## 2. Three-Stage Quality Gates
- **Stage 1 (Framework Gate)**: Topic dedup (`check_dup.py`) → Opening Line #1 + visual beat blueprint + Google Flow shot list → human approval.
- **Stage 1.5 (Millisecond Beat Sheet, Auto)**: Synthesize `--only-20s` audio → single-pass Metal Whisper generates `word_timeline.json` (exact millisecond & 30fps frame numbers per word) → map every impact stamp/foley hit to exact spoken frames.
- **Stage 2 (20s Preview + Mandatory AI Eye-Watch Gate)**: Render `0–600f` from the same source composition (`--image-format=png --gl=angle --concurrency=4`) → pass `motion_diff_audit.py` + `glitch_frame_audit.py` → **AI watches the rendered 20s MP4 end-to-end** to verify zero static PPT stretches, zero lip/word drift, and crisp pacing → deliver to Desktop for human approval.
- **Stage 3 (Full Render + Dual Covers + 72h Cloud Archive)**: Synthesize remaining audio → master to `-11.5 LUFS / <= -0.8 dBTP` → single full render + triple-green audits + 3:4 & 4:3 dual covers → remove temporary 20s preview → register in 72h Google Drive archive queue (auto-uploads final MP4 + covers after 72h, verifies byte integrity, and replaces large local MP4s with `0.3 KB` clickable `.webloc` shortcuts).

## 3. Squeezing Google Subscription Value (Zero Extra API Spend)
- **Google Antigravity + Gemini 4**: Native multimodal video understanding, script direction, and Stage 2 eye-watch QA.
- **Google Flow (Web UI via CDP)**: Zero-polling `run_google_flow_batch.mjs` taps your existing monthly Ultra `10,050` free credits for cinematic 9:16 B-roll.
- **Google Drive**: Automatic categorized cloud archive + `0.3 KB` `.webloc` local shortcuts keep local SSDs spotless even after 100+ episodes.
