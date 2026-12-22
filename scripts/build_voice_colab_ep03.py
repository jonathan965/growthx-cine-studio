#!/usr/bin/env python3
"""Build GROWTHx_Cine_Voz_Ep03_Colab.ipynb — 1-click voice-only Colab notebook for Episode 3
("Why You Should QUIT Setting Goals Before 2027", ~4:30-5:20 min).

Outputs directly into /content/drive/MyDrive/You-tube/:
  - ep03_voice.mp3
  - ep03_words.json
  - ep03_subtitles_en.srt
"""
import json
from pathlib import Path

SCRIPT_PATH = Path("/home/antigravity/jonathan965/growthx-cine-studio/episodes/ep03_quit_goals_2027/audio/script.txt")
OUT_NB = Path("/home/antigravity/jonathan965/growthx-cine-studio/notebooks/GROWTHx_Cine_Voz_Ep03_Colab.ipynb")


def md(text: str) -> dict:
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in text.strip().splitlines()],
    }


def code(text: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in text.strip().splitlines()],
    }


def main():
    raw_text = SCRIPT_PATH.read_text(encoding="utf-8").strip()
    paragraphs = [p.strip() for p in raw_text.split("\n\n") if p.strip()]
    assert len(paragraphs) == 14, f"Expected 14 paragraphs, got {len(paragraphs)}"

    word_count = len(raw_text.split())
    print(f"Loaded script.txt: {len(paragraphs)} paragraphs, {word_count} words")

    paragraphs_repr = json.dumps(paragraphs, indent=4, ensure_ascii=False)

    header_md = """# GROWTHx Cine Studio v1.1 — Solo Voz, Sincronía y SRT (`Episodio 3`, ~2–3 min en GPU T4)

Este notebook **audio-primero** genera para **Episodio 3 (*"Why You Should QUIT Setting Goals Before 2027"*)**:
1. **`ep03_voice.mp3`** — Narración en inglés (`Qwen3-TTS`, 48 kHz mono 192 kbps, normalizada a `-15 LUFS`, sin silencios muertos).
2. **`ep03_words.json`** — Marcas de tiempo exactas por palabra (`faster-whisper` en CPU `int8` seguro para Python 3.13 / sin error `libcublas.so.12`).
3. **`ep03_subtitles_en.srt`** — Subtítulos en inglés limpios listos para subir a YouTube Studio (CC).

Los 3 archivos se guardan automáticamente en tu carpeta **`MyDrive/You-tube/`**.
- *(Opcional: si existe `You-tube/voice_ref.wav`, clonará esa voz automáticamente; si no, usa `CustomVoice Ryan` con tono psicológico calmado y firme).*

> **Pasos rápidos:** `Entorno de ejecución → Cambiar tipo de entorno de ejecución → GPU T4` → **`Entorno de ejecución → Ejecutar todo`**.
"""

    cell_install = """from google.colab import drive
drive.mount('/content/drive')

import os
DRIVE_DIR = "/content/drive/MyDrive/You-tube"
os.makedirs(DRIVE_DIR, exist_ok=True)

!nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
!which ffmpeg || apt-get install -y -qq ffmpeg >/dev/null
!pip install -q qwen-tts faster-whisper soundfile
print("✅ Dependencias listas. Carpeta Drive:", DRIVE_DIR)
"""

    cell_generate = f"""import json
import shutil
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel
from faster_whisper import WhisperModel
from IPython.display import Audio, display

DRIVE_DIR = Path("/content/drive/MyDrive/You-tube")
PARAGRAPHS = {paragraphs_repr}
FULL_SCRIPT = "\\n\\n".join(PARAGRAPHS)


def trim_and_cap_silences(
    wav: np.ndarray,
    sr: int,
    thresh_db: float = -38.0,
    max_silence_s: float = 0.30,
    keep_silence_s: float = 0.20,
    edge_pad_s: float = 0.04,
    fade_s: float = 0.015,
) -> np.ndarray:
    \"\"\"Trim outer silence and cap internal pauses (>max_silence_s) with smooth cosine crossfade.\"\"\"
    wav = np.asarray(wav, dtype=np.float32).reshape(-1)
    if len(wav) == 0:
        return wav

    peak = float(np.max(np.abs(wav)))
    if peak < 1e-6:
        return wav

    thresh = peak * (10.0 ** (thresh_db / 20.0))
    win = max(1, int(round(sr * 0.02)))
    kernel = np.ones(win, dtype=np.float64) / float(win)
    sq = wav.astype(np.float64) ** 2
    rms = np.sqrt(np.maximum(0.0, np.convolve(sq, kernel, mode="same")))
    active = rms >= thresh

    if not np.any(active):
        return wav

    idx = np.flatnonzero(active)
    edge_pad = int(round(sr * edge_pad_s))
    start = max(0, int(idx[0]) - edge_pad)
    end = min(len(wav), int(idx[-1]) + 1 + edge_pad)

    sub = wav[start:end]
    sub_active = active[start:end]
    n = len(sub)

    max_sil = int(round(sr * max_silence_s))
    keep_sil = int(round(sr * keep_silence_s))
    fade_len = max(1, min(int(round(sr * fade_s)), keep_sil // 2))

    sil_runs = []
    in_run = False
    run_start = 0
    for i, is_act in enumerate(sub_active):
        if not is_act and not in_run:
            in_run = True
            run_start = i
        elif is_act and in_run:
            in_run = False
            if i - run_start > max_sil:
                sil_runs.append((run_start, i))
    if in_run and (n - run_start > max_sil):
        sil_runs.append((run_start, n))

    if not sil_runs:
        return sub.astype(np.float32, copy=False)

    left_keep = (keep_sil + fade_len) // 2
    right_keep = (keep_sil + fade_len) - left_keep

    t = np.linspace(0.0, np.pi, fade_len, dtype=np.float32)
    fade_out = 0.5 * (1.0 + np.cos(t))

    segments = []
    cursor = 0
    for r0, r1 in sil_runs:
        cut_end = min(r1, r0 + left_keep)
        cut_start = max(cut_end, r1 - right_keep)
        if cut_start - cut_end <= fade_len:
            continue
        segments.append(sub[cursor:cut_end])
        cursor = cut_start

    segments.append(sub[cursor:n])

    out = segments[0].copy()
    for nxt in segments[1:]:
        fl = min(fade_len, len(out), len(nxt))
        if fl > 0:
            fo = fade_out[:fl] if fl == fade_len else 0.5 * (1.0 + np.cos(np.linspace(0.0, np.pi, fl, dtype=np.float32)))
            fi = 1.0 - fo
            overlap = out[-fl:] * fo + nxt[:fl] * fi
            out = np.concatenate([out[:-fl], overlap, nxt[fl:]])
        else:
            out = np.concatenate([out, nxt])

    return np.ascontiguousarray(out, dtype=np.float32)


def fmt_srt_time(sec: float) -> str:
    sec = max(0.0, float(sec))
    ms = int(round(sec * 1000))
    h = ms // 3_600_000
    ms %= 3_600_000
    m = ms // 60_000
    ms %= 60_000
    s = ms // 1000
    ms %= 1000
    return f"{{h:02d}}:{{m:02d}}:{{s:02d}},{{ms:03d}}"


def clean_tokens(raw_words):
    merged = []
    i = 0
    n = len(raw_words)
    while i < n:
        tok = str(raw_words[i].get("w", "")).strip()
        if not tok:
            i += 1
            continue
        t0 = float(raw_words[i]["t0"])
        t1 = float(raw_words[i]["t1"])
        if (
            (tok.isdigit() or ":" in tok)
            and i + 2 < n
            and str(raw_words[i + 1].get("w", "")).strip().lower() in ("a", "p")
            and str(raw_words[i + 2].get("w", "")).strip().lower().startswith(".m.")
        ):
            merid = "AM" if str(raw_words[i + 1]["w"]).strip().lower() == "a" else "PM"
            tail = str(raw_words[i + 2]["w"]).strip()[3:]
            merged.append({{"w": f"{{tok}} {{merid}}{{tail}}", "t0": t0, "t1": float(raw_words[i + 2]["t1"])}})
            i += 3
            continue
        if tok.startswith(("-", ",")) and merged:
            merged[-1]["w"] += tok
            merged[-1]["t1"] = max(merged[-1]["t1"], t1)
        else:
            merged.append({{"w": tok, "t0": t0, "t1": t1}})
        i += 1
    return merged


def wrap_two_lines(words, max_chars: int = 42) -> str:
    text = " ".join(words)
    if len(text) <= max_chars or len(words) <= 2:
        return text
    best_split = len(words) // 2
    best_diff = 999
    for k in range(1, len(words)):
        l1 = " ".join(words[:k])
        l2 = " ".join(words[k:])
        if len(l1) <= max_chars and len(l2) <= max_chars:
            diff = abs(len(l1) - len(l2))
            if diff < best_diff:
                best_diff = diff
                best_split = k
    return " ".join(words[:best_split]) + "\\n" + " ".join(words[best_split:])


def words_to_srt_text(raw_words, max_words: int = 10, max_chars: int = 76) -> str:
    tokens = clean_tokens(raw_words)
    if not tokens:
        return ""
    cues = []
    buf = []
    for idx, tok in enumerate(tokens):
        buf.append(tok)
        joined = " ".join(x["w"] for x in buf)
        nxt_gap = (tokens[idx + 1]["t0"] - tok["t1"]) if idx + 1 < len(tokens) else 9.9
        ends_sentence = tok["w"].endswith((".", "!", "?"))
        ends_clause = tok["w"].endswith((",", ";", ":", "—")) and len(buf) >= 5
        if (
            ends_sentence
            or ends_clause
            or nxt_gap >= 0.45
            or len(buf) >= max_words
            or len(joined) >= max_chars
            or idx == len(tokens) - 1
        ):
            t0 = buf[0]["t0"]
            t1 = max(buf[-1]["t1"], t0 + 0.60)
            if idx + 1 < len(tokens):
                t1 = min(t1, max(t0 + 0.35, tokens[idx + 1]["t0"] - 0.04))
            cues.append((t0, t1, wrap_two_lines([x["w"] for x in buf], max_chars=42)))
            buf = []
    blocks = []
    for i, (t0, t1, text) in enumerate(cues, start=1):
        blocks.append(f"{{i}}\\n{{fmt_srt_time(t0)}} --> {{fmt_srt_time(t1)}}\\n{{text}}\\n")
    return "\\n".join(blocks)


assert torch.cuda.is_available(), "Activa GPU T4 en Entorno de ejecución → Cambiar tipo de entorno de ejecución → GPU T4."

ref_wav = DRIVE_DIR / "voice_ref.wav"
dtype = torch.float16
if ref_wav.exists():
    print("🎙️ Clonando voz de referencia:", ref_wav)
    tts = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cuda:0", dtype=dtype)
    mode = "voice_clone"
else:
    print("🎙️ Generando voz con Qwen3-TTS CustomVoice (Ryan)...")
    tts = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice", device_map="cuda:0", dtype=dtype)
    mode = "custom_voice"

chunks = []
sample_rate = None
for idx, paragraph in enumerate(PARAGRAPHS):
    torch.manual_seed(303 + idx)
    if mode == "voice_clone":
        wavs, sr = tts.generate_voice_clone(
            text=paragraph,
            language="English",
            ref_audio=str(ref_wav),
            ref_text="",
        )
    else:
        wavs, sr = tts.generate_custom_voice(
            text=paragraph,
            language="English",
            speaker="Ryan",
            instruct="Speak with calm, sharp, modern psychology documentary storytelling energy — natural conversational pacing, clear enunciation, subtle intensity on key insights, zero rushing.",
        )
    sample_rate = int(sr)
    cleaned = trim_and_cap_silences(wavs[0], sample_rate)
    chunks.append(cleaned)
    print(f"  Párrafo {{idx + 1:2d}}/{{len(PARAGRAPHS)}}: {{len(wavs[0])/sample_rate:5.2f}}s -> {{len(cleaned)/sample_rate:5.2f}}s")

gap = np.zeros(int(round(sample_rate * 0.26)), dtype=np.float32)
joined = []
for i, ch in enumerate(chunks):
    joined.append(ch)
    if i < len(chunks) - 1:
        joined.append(gap)

full_wav = np.concatenate(joined).astype(np.float32)
raw_wav_path = Path("/content/ep03_raw.wav")
sf.write(str(raw_wav_path), full_wav, sample_rate)

raw_dur = len(full_wav) / float(sample_rate)
atempo = 1.03
est_dur = raw_dur / atempo
if est_dur > 295.0:
    atempo = min(1.16, round(raw_dur / 280.0, 3))
elif est_dur < 245.0:
    atempo = max(0.95, round(raw_dur / 260.0, 3))

print(f"⏱️ Duración cruda: {{raw_dur:.2f}}s -> atempo={{atempo}} (estimada: {{raw_dur/atempo:.2f}}s)")

mp3_out = Path("/content/ep03_voice.mp3")
wav_16k = Path("/content/ep03_voice_16k.wav")

subprocess.run(
    [
        "ffmpeg", "-y", "-i", str(raw_wav_path),
        "-af", f"atempo={{atempo}},loudnorm=I=-15:TP=-1.5:LRA=11,apad=pad_dur=0.6",
        "-ar", "48000", "-ac", "1", "-b:a", "192k",
        str(mp3_out),
    ],
    check=True,
)
subprocess.run(
    ["ffmpeg", "-y", "-i", str(mp3_out), "-ar", "16000", "-ac", "1", str(wav_16k)],
    check=True,
)

audio_np, sr_16k = sf.read(str(wav_16k), dtype="float32")
assert sr_16k == 16000, f"Expected 16kHz WAV, got {{sr_16k}}"
if audio_np.ndim > 1:
    audio_np = audio_np.mean(axis=1)

# Python-3.13-safe faster-whisper via CPU int8 + NumPy float32 (avoids PyAV & libcublas.so.12 crashes)
if torch.cuda.is_available():
    torch.cuda.empty_cache()
print("🔎 Alineando palabras con faster-whisper (CPU int8)...")
whisper = WhisperModel("small.en", device="cpu", compute_type="int8")
segments, _ = whisper.transcribe(audio_np, language="en", word_timestamps=True)

words = []
for seg in segments:
    for w in seg.words or []:
        tok = w.word.strip()
        if tok:
            words.append({{"w": tok, "t0": round(float(w.start), 3), "t1": round(float(w.end), 3)}})

duration = round(
    float(
        subprocess.check_output(
            [
                "ffprobe", "-v", "error",
                "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1",
                str(mp3_out),
            ],
            text=True,
        ).strip()
    ),
    3,
)

words_json = Path("/content/ep03_words.json")
payload = {{
    "audio": "ep03_voice.mp3",
    "duration": duration,
    "atempo": atempo,
    "mode": mode,
    "method": "faster-whisper-numpy-cpu",
    "script": FULL_SCRIPT,
    "words": words,
}}
words_json.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

srt_out = Path("/content/ep03_subtitles_en.srt")
srt_text = words_to_srt_text(words)
srt_out.write_text(srt_text, encoding="utf-8")
n_cues = srt_text.count(" --> ")

shutil.copy2(mp3_out, DRIVE_DIR / "ep03_voice.mp3")
shutil.copy2(words_json, DRIVE_DIR / "ep03_words.json")
shutil.copy2(srt_out, DRIVE_DIR / "ep03_subtitles_en.srt")

print(f"✅ ¡Listo! Duración final: {{duration:.2f}}s ({{duration/60:.2f}} min) | atempo: {{atempo}} | Palabras: {{len(words)}} | Cues SRT: {{n_cues}}")
print("Primeras 8 palabras:", words[:8])
print("Últimas 8 palabras:", words[-8:])
print(f"📁 Guardados en Drive: ep03_voice.mp3, ep03_words.json y ep03_subtitles_en.srt en {{DRIVE_DIR}}")
display(Audio(str(mp3_out)))
"""

    notebook = {
        "nbformat": 4,
        "nbformat_minor": 0,
        "metadata": {
            "colab": {"provenance": [], "gpuType": "T4"},
            "kernelspec": {"name": "python3", "display_name": "Python 3"},
            "language_info": {"name": "python"},
            "accelerator": "GPU",
        },
        "cells": [
            md(header_md),
            code(cell_install),
            code(cell_generate),
        ],
    }

    OUT_NB.parent.mkdir(parents=True, exist_ok=True)
    OUT_NB.write_text(json.dumps(notebook, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Created {OUT_NB} ({OUT_NB.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
