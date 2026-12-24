#!/usr/bin/env python3
"""Trim dead air from narration WITHOUT clipping words, consonants, or breaths.

Adapted from Ricks Clips Style Kit (`tools/tighten_voice.py`).
Works with both ElevenLabs and Qwen3-TTS outputs.

Usage:
  python3 experimental/tighten_voice.py voice.mp3 voice_tight.wav
  python3 experimental/tighten_voice.py voice.mp3 voice_tight.mp3 --speed 1.0 --keep 0.12

Rules:
- Only cuts gaps strictly below -58 dB (true silence), never from whisper timestamps.
- Keeps 90 ms of guard around every loud frame so soft word tails are untouched.
- Supports both .wav and .mp3 output (.mp3 encoded via ffmpeg at 192k).
- Re-run faster-whisper alignment on the tightened output before rendering.
"""
import argparse
import io
import subprocess
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf


SR = 48000
THR_DB = -58.0
GUARD_SEC = 0.09
WIN_SEC = 0.01


def tighten_audio(src: Path, dst: Path, speed: float = 1.0, keep: float = 0.12):
    cmd = [
        "ffmpeg", "-v", "error", "-i", str(src),
        "-af", f"atempo={speed}",
        "-ac", "1", "-ar", str(SR),
        "-f", "wav", "-",
    ]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    y, _ = sf.read(io.BytesIO(raw), dtype="float32")

    n = int(WIN_SEC * SR)
    frames = len(y) // n
    if frames == 0:
        raise ValueError(f"Audio too short or empty: {src}")

    rms = np.sqrt(np.mean(y[: frames * n].reshape(frames, n) ** 2, axis=1) + 1e-12)
    loud = 20.0 * np.log10(rms) > THR_DB

    g = int(GUARD_SEC / WIN_SEC)
    keep_mask = np.convolve(loud.astype(int), np.ones(2 * g + 1, int), "same") > 0

    out = []
    i = 0
    while i < frames:
        j = i
        while j < frames and keep_mask[j] == keep_mask[i]:
            j += 1
        seg = y[i * n: j * n]
        if not keep_mask[i] and 0 < i and j < frames:
            k = min(len(seg), int(keep * SR))
            h = k // 2
            seg = np.concatenate([seg[:h], seg[len(seg) - (k - h):]])
        out.append(seg)
        i = j

    z = np.concatenate(out + [y[frames * n:]])
    dst.parent.mkdir(parents=True, exist_ok=True)

    if dst.suffix.lower() == ".mp3":
        with tempfile.TemporaryDirectory() as tmp:
            tmp_wav = Path(tmp) / "tight.wav"
            sf.write(str(tmp_wav), z, SR)
            subprocess.run(
                [
                    "ffmpeg", "-y", "-v", "error", "-i", str(tmp_wav),
                    "-c:a", "libmp3lame", "-b:a", "192k", str(dst),
                ],
                check=True,
            )
    else:
        sf.write(str(dst), z, SR)

    saved = (len(y) - len(z)) / SR
    print(f"[Tighten] {len(y)/SR:.2f}s -> {len(z)/SR:.2f}s (removed {saved:.2f}s dead air, speed={speed}x, keep>={keep}s)")
    print(f"[Tighten] Saved -> {dst}")


def main():
    parser = argparse.ArgumentParser(description="Silence-only narration trimmer (-58 dB, 90 ms guard).")
    parser.add_argument("src", type=Path, help="Input audio file (.mp3 or .wav)")
    parser.add_argument("dst", type=Path, help="Output audio file (.wav or .mp3)")
    parser.add_argument("--speed", type=float, default=1.0, help="atempo speed multiplier (default: 1.0)")
    parser.add_argument("--keep", type=float, default=0.12, help="Minimum gap kept between phrases in seconds (default: 0.12)")
    args = parser.parse_args()

    if not args.src.exists():
        raise FileNotFoundError(f"Input file not found: {args.src}")

    tighten_audio(args.src, args.dst, speed=args.speed, keep=args.keep)


if __name__ == "__main__":
    main()
