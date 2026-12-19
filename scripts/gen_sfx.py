#!/usr/bin/env python3
"""Generate clean, subtle procedural WAV sound effects for GROWTHx Cinematic Narrative Engine:
- pop.wav: soft warm UI pop for text/emphasis reveals
- whoosh.wav: gentle airy transition whoosh for scene cuts
- thud.wav: subtle deep cinematic impact for punchlines
- alarm.wav: classic twin-bell alarm clock burst (gentle mix)
"""
import os
import wave
import numpy as np

SR = 44100


def write_wav(path: str, samples: np.ndarray):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    clipped = np.clip(samples, -1.0, 1.0)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def make_pop() -> np.ndarray:
    dur = 0.095
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = 320.0 + 480.0 * np.exp(-t * 38.0)
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    env = np.sin(np.pi * np.clip(t / 0.012, 0, 1) * 0.5) * np.exp(-t * 34.0)
    return 0.42 * np.sin(phase) * env


def make_whoosh() -> np.ndarray:
    dur = 0.26
    n = int(SR * dur)
    t = np.linspace(0, dur, n, endpoint=False)
    rng = np.random.default_rng(42)
    noise = rng.normal(0.0, 1.0, n)
    smooth = np.convolve(noise, np.ones(30) / 30.0, mode="same")
    body = np.sin(2.0 * np.pi * (130.0 + 160.0 * (t / dur)) * t) * 0.16
    env = np.sin(np.pi * (t / dur)) ** 1.7
    return (smooth * 0.72 + body) * env * 0.36


def make_thud() -> np.ndarray:
    dur = 0.28
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = 54.0 + 110.0 * np.exp(-t * 24.0)
    phase = 2.0 * np.pi * np.cumsum(f) / SR
    env = (1.0 - np.exp(-t * 240.0)) * np.exp(-t * 13.0)
    return 0.56 * np.sin(phase) * env


def make_alarm() -> np.ndarray:
    """Gentle metallic twin-bell alarm ring (~0.75s) for focal alarm shots."""
    dur = 0.75
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    # Rapid hammer strike modulation (~22 Hz) on metallic bell partials
    mod = 0.5 + 0.5 * np.sin(2.0 * np.pi * 22.0 * t)
    bell = (
        0.50 * np.sin(2.0 * np.pi * 1480.0 * t)
        + 0.30 * np.sin(2.0 * np.pi * 2210.0 * t)
        + 0.18 * np.sin(2.0 * np.pi * 3120.0 * t)
    )
    env = np.clip(t / 0.03, 0, 1) * np.clip((dur - t) / 0.12, 0, 1)
    return bell * mod * env * 0.26


def make_ambient_pad(dur: float = 32.0) -> np.ndarray:
    """100% instrumental, loopable dark cinematic ambient pad (D minor -> Bb -> C -> A, zero vocals)."""
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    chords = [
        (146.83, 220.00, 261.63, 349.23),  # Dm7
        (116.54, 174.61, 220.00, 293.66),  # Bbmaj7
        (130.81, 196.00, 261.63, 329.63),  # C
        (110.00, 164.81, 220.00, 261.63),  # Am
    ]
    seg = dur / len(chords)
    sig = np.zeros_like(t)
    for idx, freqs in enumerate(chords):
        t0, t1 = idx * seg, (idx + 1) * seg
        # Smooth crossfade envelope per chord
        env = np.clip((t - t0 + 0.8) / 1.6, 0, 1) * np.clip((t1 - t + 0.8) / 1.6, 0, 1)
        chord_sig = np.zeros_like(t)
        for j, f in enumerate(freqs):
            detune = 1.0 + (0.0025 if j % 2 == 0 else -0.0025)
            w = 0.30 if j == 0 else 0.16
            chord_sig += w * (
                np.sin(2.0 * np.pi * f * t)
                + 0.45 * np.sin(2.0 * np.pi * f * detune * t)
                + 0.12 * np.sin(2.0 * np.pi * (f * 2.0) * t)
            )
        sig += chord_sig * env
    # Subtle slow breathing LFO
    lfo = 0.82 + 0.18 * np.sin(2.0 * np.pi * (t / 8.0))
    sig = sig * lfo * 0.24
    # Seamless loop crossfade at ends
    fade = int(SR * 0.6)
    ramp = np.linspace(0.0, 1.0, fade)
    sig[:fade] *= ramp
    sig[-fade:] *= ramp[::-1]
    return sig


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    sfx_dir = os.path.join(root, "assets", "sfx")
    bg_dir = os.path.join(root, "assets", "backgrounds")
    write_wav(os.path.join(sfx_dir, "pop.wav"), make_pop())
    write_wav(os.path.join(sfx_dir, "whoosh.wav"), make_whoosh())
    write_wav(os.path.join(sfx_dir, "thud.wav"), make_thud())
    write_wav(os.path.join(sfx_dir, "alarm.wav"), make_alarm())
    write_wav(os.path.join(bg_dir, "ambient_pad.wav"), make_ambient_pad(32.0))
    print(f"[SFX] Generated pop, whoosh, thud, alarm + instrumental ambient_pad.wav")


if __name__ == "__main__":
    main()
