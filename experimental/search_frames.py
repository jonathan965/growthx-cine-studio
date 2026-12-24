#!/usr/bin/env python3
"""Search the GROWTHx reusable frame library in Spanish or English before generating new images.

Usage:
  python3 experimental/search_frames.py "phone night exhausted"
  python3 experimental/search_frames.py "celular cama cansado" --no-text --top 6
  python3 experimental/search_frames.py "dopamine brain" --style punchline
"""
import argparse
import json
import re
from pathlib import Path

LIB_PATH = Path(__file__).resolve().parent / "frame_library.json"

# Lightweight ES -> EN synonym expansion so searches work naturally in both languages
SYNONYMS = {
    "celular": ["phone", "smartphone", "scrolling", "distraction"],
    "telefono": ["phone", "smartphone", "scrolling"],
    "teléfono": ["phone", "smartphone", "scrolling"],
    "cama": ["bed", "bedroom", "pillow", "insomnia", "sleep"],
    "cuarto": ["bedroom", "room"],
    "habitacion": ["bedroom", "room"],
    "habitación": ["bedroom", "room"],
    "cansado": ["exhausted", "fatigue", "burnout", "drained", "tired"],
    "agotado": ["exhausted", "fatigue", "burnout", "drained"],
    "sueño": ["sleep", "insomnia", "fatigue", "exhausted", "bed"],
    "noche": ["night", "2am", "midnight", "late_night"],
    "madrugada": ["2am", "midnight", "late_night", "insomnia"],
    "mañana": ["morning", "sunrise", "wake_up", "6am"],
    "manana": ["morning", "sunrise", "wake_up", "6am"],
    "amanecer": ["sunrise", "morning", "hope", "mountain"],
    "calendario": ["calendar", "streak", "consistency", "january", "flying_calendars"],
    "escritorio": ["desk", "laptop", "study", "deep_work"],
    "cuaderno": ["notebook", "journaling", "pen", "planning"],
    "libreta": ["notebook", "journaling", "pen", "planning"],
    "libro": ["book", "reading"],
    "cafe": ["coffee", "cafe"],
    "café": ["coffee", "cafe"],
    "excusas": ["excuses", "self_sabotage", "comfort_trap", "procrastination"],
    "excusa": ["excuses", "self_sabotage"],
    "habito": ["habit", "routine", "consistency", "discipline", "streak"],
    "habitos": ["habit", "routine", "consistency", "discipline", "streak"],
    "hábito": ["habit", "routine", "consistency", "discipline", "streak"],
    "hábitos": ["habit", "routine", "consistency", "discipline", "streak"],
    "disciplina": ["discipline", "consistency", "focus", "gym", "workout"],
    "soledad": ["lonely", "isolation", "monk_mode", "circle"],
    "solo": ["lonely", "isolation", "monk_mode", "empty_room"],
    "amigos": ["friends", "circle", "outgrowing"],
    "enfoque": ["focus", "deep_work", "calm_focus", "study", "timer"],
    "concentracion": ["focus", "deep_work", "calm_focus"],
    "dopamina": ["dopamine", "brain", "reward", "slot_machine", "scrolling"],
    "cerebro": ["brain", "dopamine", "neuroscience", "psychology"],
    "alarma": ["alarm_clock", "6am", "wake_up"],
    "reloj": ["alarm_clock", "time", "timer", "2am"],
    "sofa": ["couch", "living_room", "fake_rest", "tv"],
    "sofá": ["couch", "living_room", "fake_rest", "tv"],
    "descanso": ["rest", "fake_rest", "recovery", "couch"],
    "lluvia": ["rain", "wet_road", "fog"],
    "montana": ["mountain", "sunrise", "climb", "journey"],
    "montaña": ["mountain", "sunrise", "climb", "journey"],
    "camino": ["path", "trail", "road", "journey", "fork_in_road"],
    "gimnasio": ["gym", "workout", "dumbbells"],
    "pesas": ["dumbbells", "gym", "workout"],
    "correr": ["running", "running_track", "endurance"],
    "caminar": ["walking", "street_day", "ten_minutes"],
    "martes": ["tuesday", "boredom", "burnout"],
    "ansiedad": ["anxious", "overthinking", "insomnia", "social_anxiety"],
    "culpa": ["guilty", "regret", "relapse"],
    "esperanza": ["hopeful", "sunrise", "new_day", "peace"],
    "motivacion": ["motivation", "2am_motivation", "motivation_trap"],
    "motivación": ["motivation", "2am_motivation", "motivation_trap"],
    "metas": ["goals", "planning", "new_year", "quit_goals"],
    "futuro": ["future", "horizon", "new_chapter", "2027"],
}


def tokenize(text: str) -> list[str]:
    return [t for t in re.split(r"[^a-z0-9áéíóúñ_]+", text.lower()) if t]


def expand_tokens(tokens: list[str]) -> list[str]:
    expanded = []
    for t in tokens:
        expanded.append(t)
        expanded.extend(SYNONYMS.get(t, []))
    # preserve order, dedupe
    seen = set()
    out = []
    for t in expanded:
        if t not in seen:
            seen.add(t)
            out.append(t)
    return out


def score_frame(frame: dict, query_tokens: list[str]) -> tuple[int, list[str]]:
    fields = {
        "setting": frame.get("setting", "").lower(),
        "emotion": frame.get("emotion", "").lower(),
        "props": " ".join(frame.get("props", [])).lower(),
        "themes": " ".join(frame.get("themes", [])).lower(),
        "description": frame.get("description", "").lower(),
        "path": frame.get("path", "").lower(),
    }
    weights = {"themes": 4, "props": 3, "setting": 3, "emotion": 3, "description": 2, "path": 1}
    total = 0
    matched = []
    for tok in query_tokens:
        hit = False
        for name, w in weights.items():
            if tok in fields[name]:
                total += w
                hit = True
        if hit:
            matched.append(tok)
    return total, matched


def main():
    parser = argparse.ArgumentParser(description="Search reusable GROWTHx episode frames (ES/EN).")
    parser.add_argument("query", nargs="+", help="Search keywords in Spanish or English")
    parser.add_argument("--style", choices=["narrative", "punchline"], default=None)
    parser.add_argument("--no-text", action="store_true", help="Exclude frames with baked-in text")
    parser.add_argument("--include-duplicates", action="store_true", help="Include exact duplicate files")
    parser.add_argument("--top", type=int, default=8, help="Max results to display (default: 8)")
    args = parser.parse_args()

    data = json.loads(LIB_PATH.read_text(encoding="utf-8"))
    raw_tokens = tokenize(" ".join(args.query))
    q_tokens = expand_tokens(raw_tokens)

    candidates = []
    for f in data["frames"]:
        if not args.include_duplicates and f.get("is_duplicate"):
            continue
        if args.style and f.get("style") != args.style:
            continue
        if args.no_text and f.get("has_text_baked"):
            continue
        s, matched = score_frame(f, q_tokens)
        if s > 0:
            candidates.append((s, matched, f))

    candidates.sort(key=lambda x: (-x[0], x[2]["id"]))

    print(f"Query: {' '.join(args.query)} (expanded: {', '.join(q_tokens[:12])})")
    if not candidates:
        print("No matching frames found. Consider generating a new frame.")
        return

    print(f"Showing top {min(args.top, len(candidates))} of {len(candidates)} matches:\n")
    for rank, (score, matched, f) in enumerate(candidates[: args.top], 1):
        txt_flag = " [TEXT]" if f.get("has_text_baked") else ""
        dup_flag = " [DUP]" if f.get("is_duplicate") else ""
        print(f"{rank}. [{f['id']}] score={score} | {f['style']} | {f['setting']} | {f['emotion']}{txt_flag}{dup_flag}")
        print(f"   {f['path']}")
        print(f"   {f['description']} (hits: {', '.join(matched)})")


if __name__ == "__main__":
    main()
