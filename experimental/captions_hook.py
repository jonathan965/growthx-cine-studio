#!/usr/bin/env python3
"""Landscape 1920x1080 punchy word-by-word .ass captions (for the opening hook or full video).

Adapted from Ricks Clips Style Kit (`tools/captions.py`) for GROWTHx Cine Studio.
Supports BOTH words.json schemas:
  1) growthx-cine-studio dict: {"words": [{"w": "...", "t0": 0.0, "t1": 0.25}, ...]}
  2) ricksclips raw list:     [{"w": "...", "s": 0.0, "e": 0.25}, ...]

Usage:
  python3 experimental/captions_hook.py episodes/ep02_rewire_brain/audio/words.json out/hook.ass --max-sec 30
  python3 experimental/captions_hook.py episodes/ep02_rewire_brain/audio/words.json out/full.ass --max-sec 0
"""
import argparse
import json
from pathlib import Path


def load_words(src: Path) -> list[dict]:
    data = json.loads(src.read_text(encoding="utf-8"))
    raw = data["words"] if isinstance(data, dict) and "words" in data else data
    if not isinstance(raw, list):
        raise ValueError(f"Unsupported words.json structure in {src}")

    normalized = []
    for item in raw:
        word = str(item.get("w", "")).strip()
        if not word:
            continue
        start = item["t0"] if "t0" in item else item["s"]
        end = item["t1"] if "t1" in item else item["e"]
        normalized.append({"w": word, "s": float(start), "e": float(end)})
    return normalized


def apply_fixes(words: list[dict], fix_spec: str) -> list[dict]:
    if not fix_spec:
        return words
    fixes = {}
    for pair in fix_spec.split(","):
        if "=" not in pair:
            continue
        a, b = pair.split("=", 1)
        fixes[a.strip().lower()] = b.strip()

    # Multi-word fixes ("dopamine reset" -> "dopamine-reset", etc.)
    out = [dict(w) for w in words]
    i = 0
    while i < len(out) - 1:
        two = (out[i]["w"] + " " + out[i + 1]["w"]).lower().strip(".,!?\"'")
        if two in fixes:
            out[i] = {"w": fixes[two], "s": out[i]["s"], "e": out[i + 1]["e"]}
            del out[i + 1]
        else:
            i += 1

    for w in out:
        core = w["w"].strip(".,!?\"'").lower()
        if core in fixes:
            w["w"] = w["w"].lower().replace(core, fixes[core])
    return out


def fmt_ts(t: float) -> str:
    t = max(0.0, t)
    hours = int(t // 3600)
    mins = int((t % 3600) // 60)
    secs = t % 60.0
    return f"{hours}:{mins:02d}:{secs:05.2f}"


def build_ass(words: list[dict], max_sec: float = 30.0, y: int = 860, fontsize: int = 96) -> tuple[str, int]:
    if max_sec and max_sec > 0:
        words = [w for w in words if w["s"] < max_sec]

    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: W,Lilita One,{fontsize},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,1,0,1,8,3,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for k, w in enumerate(words):
        if k + 1 < len(words) and (words[k + 1]["s"] - w["e"]) < 0.4:
            end = words[k + 1]["s"]
        else:
            end = w["e"] + 0.1
        if max_sec and max_sec > 0:
            end = min(end, max_sec)
        if end <= w["s"]:
            end = w["s"] + 0.05
        lines.append(
            f"Dialogue: 0,{fmt_ts(w['s'])},{fmt_ts(end)},W,,0,0,0,,"
            f"{{\\pos(960,{y})\\fscx88\\fscy88\\t(0,70,\\fscx100\\fscy100)}}{w['w']}"
        )
    return head + "\n".join(lines) + "\n", len(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Convert words.json into 1920x1080 Lilita One punchy .ass captions."
    )
    parser.add_argument("src", type=Path, help="Path to words.json")
    parser.add_argument("dst", type=Path, help="Output .ass file")
    parser.add_argument("--max-sec", type=float, default=30.0, help="Limit captions to first N seconds (0 = full video)")
    parser.add_argument("--fix", default="", help='Comma-separated fixes, e.g. "boughs=bows,trapped door=trapdoor"')
    parser.add_argument("--y", type=int, default=860, help="Vertical center position on 1080p canvas (default: 860)")
    parser.add_argument("--fontsize", type=int, default=96, help="Font size in px (default: 96)")
    args = parser.parse_args()

    if not args.src.exists():
        raise FileNotFoundError(f"words.json not found: {args.src}")

    words = load_words(args.src)
    words = apply_fixes(words, args.fix)
    ass_text, count = build_ass(words, max_sec=args.max_sec, y=args.y, fontsize=args.fontsize)

    args.dst.parent.mkdir(parents=True, exist_ok=True)
    args.dst.write_text(ass_text, encoding="utf-8")

    label = f"first {args.max_sec:g}s" if args.max_sec and args.max_sec > 0 else "full video"
    print(f"[Captions] Wrote {count} words ({label}, 1920x1080, y={args.y}, size={args.fontsize}) -> {args.dst}")
    print("\nBurn onto a rendered video with:")
    print(f'  ffmpeg -y -i INPUT.mp4 -vf "ass={args.dst}:fontsdir=experimental/fonts" -c:a copy OUTPUT_CAPTIONED.mp4')


if __name__ == "__main__":
    main()
