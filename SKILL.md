---
name: growthx-cine-studio
description: Produce long-form (3–6 min, 1920x1080 @ 24 fps) cinematic 2D-in-HD narrative YouTube videos in English for GROWTHx (@GROWTH-y4s) in the exact style of "The 2 AM Motivation Trap (And How to Break It)" — 85% Wojak Wisdom 2D-character-in-HD-photo narrative frames + 10–15% PsychToons focal-object punchlines, Qwen3-TTS + Python-3.13-safe faster-whisper alignment on Google Colab, CPU SFX via earshot, 0:00–0:08 kinetic hook typography, .srt CC export, and high-CTR single-scene thumbnails.
---

# GROWTHx Cine Studio (`v1.0+`)

End-to-end production skill and cinematic long-form engine (`1920×1080`, `24 fps`, English, 3–6 min) for **GROWTHx** (`@GROWTH-y4s`), proven on Episode 1 (*"The 2 AM Motivation Trap (And How to Break It)"*, `4:06`).

> **Core Visual Identity (Strict Rules):**
> - **85 % Wojak Wisdom hybrid narrative frames:** Our 2D orange-beanie protagonist integrated naturally inside moody, cinematic HD photo environments (`16:9`).
> - **10–15 % PsychToons focal-object punchline frames:** Clean dark textured background + 1 iconic focal object + 2–4 giant bold words.
> - **ZERO slides, ZERO bullet boxes, ZERO numbered lists, ZERO paragraph subtitles.**
> - Subtle camera motion on every cut (`zoom_in`, `zoom_out`, `pan_left`, `pan_right`, `drift_up`, `alarm_shake`), default `zoom_amount: 0.06` (max `0.08`). Keep `crop_focus: [cx, cy, zoom]` subtle (`<= 1.25x`) and sparse (`<= 35 %` of cuts), matching Episode 1's natural pacing (~7–10 s per cut).
> - Subtle cinematic vignette (`0.30`) + `1.8 %` shifting film grain unifying 2D art and HD photography.

---

## Repository Structure

```text
growthx-cine-studio/
├── SKILL.md                             # Reusable Antigravity skill instructions (this file)
├── README.md                            # Quickstart & CLI guide
├── scripts/
│   ├── render_cine.py                   # Main 1920x1080 @ 24 fps cinematic narrative renderer
│   ├── generate_voice_long.py           # Qwen3-TTS + Python-3.13-safe faster-whisper alignment
│   ├── gen_sfx.py                       # Lightweight procedural fallback SFX generator
│   └── render_long.py                   # Legacy explainer renderer (kept for reference)
├── notebooks/
│   ├── GROWTHx_Cine_Colab.ipynb         # 1-click Google Colab Tesla T4 voice + render notebook
│   └── GROWTHx_Long_Studio_Colab.ipynb  # Legacy long-form Colab notebook
├── assets/
│   ├── backgrounds/                     # ambient_pad.wav + reference mountain backdrop
│   ├── character/                       # Reference poses (explaining.png, thinking.png, shocked.png)
│   └── sfx/                             # Base SFX (alarm.wav, pop.wav, thud.wav, whoosh.wav)
└── episodes/
    ├── ep01_day3_trap/                  # Complete reference episode ("The 2 AM Motivation Trap")
    │   ├── episode.json                 # Full 4:06 phrase-anchored cut sheet
    │   ├── audio/script.txt             # Complete English narration script
    │   └── frames/                      # 12 illustrated 16:9 narrative & punchline PNGs
    └── cine_test/                       # 14-second 3-cut fast QA test episode
```

---

## Mandatory Production Rules (Validated from Real Episode 1 YouTube Studio Data)

Real performance from Episode 1 (*"The 2 AM Motivation Trap"*, first 17 h: `1,600` impressions, `56.1 %` Browse + `36.7 %` Suggested, `100 %` likes, `66.4 %` PC/TV big-screen viewers, `28.8 %` English CC viewers) locks in **5 non-negotiable rules** for Episode 2 and beyond:

1. **Audio First + Instant Remux (`ffmpeg -c:v copy`):**
   - Always generate and validate `audio/voice.mp3` + `audio/words.json` **BEFORE** launching the video render.
   - Write spoken-friendly times/numbers in TTS prompts (e.g., `"6 AM"` instead of `"6:00 AM"`, `"six fifteen"` instead of `"6:15"`) so Qwen3-TTS never stutters.
   - If audio, music, or SFX levels need tweaks after rendering, re-mix audio and remux with `ffmpeg -i video.mp4 -i mixed_audio.m4a -c:v copy -c:a copy` (takes ~2 seconds — never re-render frames just to fix audio).

2. **Free CPU Sound Effects with `earshot` (`https://github.com/Leonxlnx/earshot`):**
   - Install CPU-only package: `pip install "earshot @ git+https://github.com/Leonxlnx/earshot"` (MIT/CC0, no GPU, no paid APIs).
   - Generate subtle, scene-matched SFX (`alarm`, `footsteps`, `whoosh_soft`, `night_ambience`, soft phrase impacts) and trigger them via `"sfx": [{"name": "...", "at": ...}]` in `episode.json`.
   - Prioritize clean, warm, non-fatiguing audio mixed for **PC & TV** (`66.4 %` of viewers watch on big screens).

3. **Kinetic Text Hook (`0:00 – 0:10`) — OFF by Default:**
   - **Leave `kinetic_hook` disabled by default** — the user adds opening hook titles manually in their own editor for better control and lower token usage.
   - Only add `"kinetic_hook": {"enabled": true, "cues": [...]}` if the user explicitly asks to render it (pure white sans-serif `#FFFFFF`, no box, soft shadow, cleared after 0:08–0:10).

4. **Always Deliver English `.srt` Subtitles:**
   - Generate `episodes/<ep>/subtitles_en.srt` directly from `audio/words.json` (natural 5–8 word phrases, `<= 42` chars per line, `HH:MM:SS,mmm`) so the user can upload accurate English CC to YouTube Studio (`28.8 %` of channel views use English CC).

5. **High-CTR Thumbnail Rule (Target `3.5 % – 6 %+` CTR):**
   - **1 single foreground close-up scene** (high visual tension/emotion readable at mobile size).
   - **NO split-screen**, **NO top pills/badges**.
   - Maximum **2–3 giant words in the top-left corner** with high contrast.
   - Keep the **bottom-right corner 100 % clear** for YouTube's duration timestamp badge.

---

## Step-by-Step Workflow for a New Episode (`ep02_...`)

### Step 1 — Script (`episodes/<ep>/audio/script.txt`)
- Write a natural, conversational English psychological narrative (~550–750 words for a 3.5–4.5 min episode).
- Open straight into relatable tension in the first 8 seconds (zero channel intro, zero "hey guys").
- Include concrete real-world contrasts, 1–2 memorable stories/metaphors, and an honest closing comment-trigger question.

### Step 2 — Voice & Word Alignment First (`Colab Tesla T4`)
- Run `notebooks/GROWTHx_Cine_Colab.ipynb` (voice cell) or `scripts/generate_voice_long.py` on Colab Tesla T4.
- Uses **Qwen3-TTS** + **Python-3.13-safe `faster-whisper`** (passing a 16 kHz float32 NumPy array from `soundfile` to avoid PyAV crashes, CPU `int8` to avoid `libcublas.so.12`).
- Listen to/inspect `audio/voice.mp3` and `audio/words.json` before moving to video render.
- Export `episodes/<ep>/subtitles_en.srt` from `audio/words.json`.

### Step 3 — Visual Frames (`episodes/<ep>/frames/`)
- **Calculate the image budget from duration:** aim for ~1 unique `16:9` (`1920×1080`) frame every **12–15 s** (keeping average reuse **`<= 2.5×`**, e.g. ~18–24 unique frames for a 4–5 min video):
  - `85 %` narrative 2D-character-in-HD-photo scenes (`style: "narrative"`).
  - `10–15 %` dark PsychToons focal-object punchline scenes (`style: "punchline"`).
- **Generate frames directly first** when within Antigravity's practical session/quota limit.
- **Fallback only when strictly necessary:** if the required count risks running short on quota/tokens, give the user a numbered list of copy-paste prompts (`01_...png`, `02_...png`, ...) so they can generate the remaining frames in Gemini and upload them to Google Drive (`You-tube/`).

### Step 4 — Phrase-Anchored Cut Sheet (`episodes/<ep>/episode.json`)
- Anchor every cut using `"start": "say:<unique spoken phrase>"` with a numeric `"fallback_start"`.
- Follow **Episode 1 subtle pacing** (~7–10 s average cut length): gentle `zoom_amount` (`0.04–0.07`, default `0.06`), `crop_focus` capped at **`<= 1.25×`** and used sparingly (`<= 35 %` of cuts).
- Add `earshot` SFX events per cut. Keep `kinetic_hook` omitted/disabled unless explicitly requested.

### Step 5 — Fast Visual QA (`--stills`) & Render
```bash
# 1. Inspect every cut in seconds before full render
python3 scripts/render_cine.py episodes/<ep>/episode.json out/<ep>.mp4 --stills

# 2. Full 1920x1080 @ 24 fps render (or run in Colab GPU)
python3 scripts/render_cine.py episodes/<ep>/episode.json out/<ep>.mp4
```

### Step 6 — Thumbnail & YouTube Upload Pack
- Deliver 1 single-scene high-CTR `16:9` thumbnail (2–3 giant words top-left, clean bottom-right), `subtitles_en.srt`, title options, GROWTHx description (`@bygrowthx`, channel link, music/SFX credits), and tags.
