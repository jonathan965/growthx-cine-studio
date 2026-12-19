#!/usr/bin/env python3
"""words_to_srt.py — Convert Whisper words.json into clean English YouTube Studio CC (.srt).
Groups natural 5-8 word lines (<=42 chars/line, max 2 lines/cue) with exact HH:MM:SS,mmm timestamps.
"""
import argparse
import json
from pathlib import Path


def fmt_srt_time(sec: float) -> str:
    sec = max(0.0, float(sec))
    ms = int(round(sec * 1000))
    h = ms // 3_600_000
    ms %= 3_600_000
    m = ms // 60_000
    ms %= 60_000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def clean_tokens(raw_words: list[dict]) -> list[dict]:
    """Merge Whisper time splits ('6', 'a', '.m.' -> '6 AM') and hyphen/comma attachments."""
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
            merged.append({"w": f"{tok} {merid}{tail}", "t0": t0, "t1": float(raw_words[i + 2]["t1"])})
            i += 3
            continue
        if tok.startswith(("-", ",")) and merged:
            merged[-1]["w"] += tok
            merged[-1]["t1"] = max(merged[-1]["t1"], t1)
        else:
            merged.append({"w": tok, "t0": t0, "t1": t1})
        i += 1
    return merged


def wrap_two_lines(words: list[str], max_chars: int = 42) -> str:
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
    return " ".join(words[:best_split]) + "\n" + " ".join(words[best_split:])


def words_to_srt_text(raw_words: list[dict], max_words: int = 10, max_chars: int = 76) -> str:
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
        blocks.append(f"{i}\n{fmt_srt_time(t0)} --> {fmt_srt_time(t1)}\n{text}\n")
    return "\n".join(blocks)


def export_srt(words_json_path: Path, out_srt_path: Path) -> Path:
    data = json.loads(words_json_path.read_text(encoding="utf-8"))
    srt = words_to_srt_text(data.get("words", []))
    out_srt_path.parent.mkdir(parents=True, exist_ok=True)
    out_srt_path.write_text(srt, encoding="utf-8")
    n_cues = srt.count(" --> ")
    print(f"[SRT] Exported {n_cues} English CC cues -> {out_srt_path}")
    return out_srt_path


def main():
    ap = argparse.ArgumentParser(description="Convert Whisper words.json to English .srt for YouTube Studio")
    ap.add_argument("words_json", help="Path to audio/words.json")
    ap.add_argument("out_srt", nargs="?", help="Output .srt path (defaults to subtitles_en.srt beside audio/)")
    args = ap.parse_args()
    wp = Path(args.words_json).resolve()
    out = Path(args.out_srt).resolve() if args.out_srt else wp.parent.parent / "subtitles_en.srt"
    export_srt(wp, out)


if __name__ == "__main__":
    main()
