#!/usr/bin/env python3
"""gen_sfx_earshot.py — Generate free, CPU-only, CC0/MIT cinematic SFX via Leonxlnx/earshot.
Outputs clean 48 kHz WAVs into assets/sfx/ for GROWTHx Cine Studio (no GPU, no paid APIs).
"""
import argparse
import subprocess
from pathlib import Path

DEFAULT_PACK = [
    ("whoosh_soft.wav", "a soft dark cinematic whoosh, 450 ms, not harsh", ["--lufs", "-18"]),
    ("impact_soft.wav", "a soft deep thump impact for a title, not harsh", ["--lufs", "-16"]),
    ("footsteps.wav", "footsteps on a wooden floor, soft", ["--dur", "2.0", "--lufs", "-19"]),
    ("alarm_soft.wav", "a desk bell alarm clock ring, not too loud", ["--lufs", "-17"]),
    ("notify_soft.wav", "a soft phone notification chime", ["--lufs", "-18"]),
    ("night_ambience.wav", "quiet rain on a window at night", ["--dur", "24", "--lufs", "-24"]),
]


def render_sound(prompt: str, out_path: Path, extra_args: list[str] | None = None):
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["earshot", "make", prompt, "-o", str(out_path)] + (extra_args or [])
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"earshot failed for '{prompt}': {res.stderr.strip() or res.stdout.strip()}")
    first_line = (res.stdout.strip().splitlines() or ["ok"])[0]
    print(f"  [earshot] {out_path.name:20s} <- {first_line}")


def main():
    ap = argparse.ArgumentParser(description="Generate CPU-only cinematic SFX pack with earshot")
    ap.add_argument("--out-dir", default=None, help="Output directory (defaults to assets/sfx)")
    ap.add_argument("--prompt", default=None, help="Generate a single custom sound prompt")
    ap.add_argument("--name", default="custom.wav", help="Filename when using --prompt")
    ap.add_argument("--dur", default=None, help="Optional duration in seconds for --prompt")
    ap.add_argument("--lufs", default="-18", help="Target LUFS for --prompt")
    args = ap.parse_args()

    root = Path(__file__).resolve().parent.parent
    out_dir = Path(args.out_dir).resolve() if args.out_dir else root / "assets" / "sfx"

    if args.prompt:
        extra = ["--lufs", str(args.lufs)]
        if args.dur:
            extra += ["--dur", str(args.dur)]
        render_sound(args.prompt, out_dir / args.name, extra)
        return

    print(f"[earshot] Generating GROWTHx Cine Studio v1.1 SFX pack -> {out_dir}")
    for fname, prompt, extra in DEFAULT_PACK:
        render_sound(prompt, out_dir / fname, extra)
    print("[earshot] Done!")


if __name__ == "__main__":
    main()
