#!/usr/bin/env python3
"""build_ep02_json.py — Generate tightly-paced, phrase-anchored episode.json for Episode 2
("How to Trick Your Brain Into Craving Hard Work", 289.08 s) + clean English .srt typos.

Pacing target (for 40%+ retention):
  - Cuts / crop_focus re-framings every 2-3 s during 0:00-0:30
  - Cuts / crop_focus re-framings every 3.5-5.5 s across the remainder of the video
  - Kinetic Wojak Wisdom hook ONLY during 0:00-0:08.88
  - Zero UNMATCHED phrase anchors (every cut uses an exact verified phrase from words.json)
"""
import json
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
EP_DIR = ROOT_DIR / "episodes/ep02_rewire_brain"
WORDS_PATH = EP_DIR / "audio/words.json"
OUT_JSON = EP_DIR / "episode.json"
SRT_PATH = EP_DIR / "subtitles_en.srt"


def main():
    spec = {
        "title": "How to Trick Your Brain Into Craving Hard Work",
        "width": 1920,
        "height": 1080,
        "fps": 24,
        "grain": 0.018,
        "vignette": 0.30,
        "duration": 289.5,
        "audio": {
            "voice": "audio/voice.mp3",
            "words": "audio/words.json",
            "music": "assets/backgrounds/ambient_pad.wav",
            "music_volume": 0.16,
            "ambience": "assets/sfx/night_ambience.wav",
            "ambience_volume": 0.08,
            "sfx_volume": 0.34,
        },
        "kinetic_hook": {
            "max_end": 8.95,
            "cues": [
                {
                    "text": "Your brain isn't broken.",
                    "start": 0.02,
                    "end": 1.48,
                    "fallback_start": 0.02,
                    "fallback_end": 1.48,
                    "size": 92,
                    "y": 875,
                    "wipe_dur": 0.36,
                    "fade_out": 0.18,
                },
                {
                    "text": "just addicted to easy.",
                    "start": 1.56,
                    "end": 4.42,
                    "fallback_start": 1.56,
                    "fallback_end": 4.42,
                    "size": 92,
                    "y": 875,
                    "wipe_dur": 0.42,
                    "fade_out": 0.22,
                },
                {
                    "text": "make hard work feel good.",
                    "start": 4.78,
                    "end": 8.85,
                    "fallback_start": 4.78,
                    "fallback_end": 8.85,
                    "size": 94,
                    "y": 875,
                    "wipe_dur": 0.48,
                    "fade_out": 0.30,
                },
            ],
        },
        "cuts": [
            # === 0:00 - 0:30 (2-3 s rapid pacing!) ===
            {"start": 0.0, "fallback_start": 0.0, "style": "narrative", "image": "frames/01_bed_hook.png", "camera": "zoom_in", "zoom_amount": 0.06, "sfx": [{"name": "notify_soft", "at": 0.20, "volume": 0.26}]},
            {"start": "say:addicted to the easiest", "fallback_start": 1.9, "style": "narrative", "image": "frames/01_bed_hook.png", "crop_focus": [0.64, 0.44, 1.32], "camera": "zoom_in", "zoom_amount": 0.07, "auto_whoosh": False},
            {"start": "say:here's how to flip", "fallback_start": 4.7, "style": "narrative", "image": "frames/01_bed_hook.png", "crop_focus": [0.58, 0.56, 1.48], "camera": "zoom_out", "zoom_amount": 0.08, "sfx": [{"name": "impact_soft", "at": 0.1, "volume": 0.26}]},
            {"start": "say:think about the last", "fallback_start": 9.2, "style": "narrative", "image": "frames/02_desk_resistance.png", "camera": "zoom_in", "zoom_amount": 0.06},
            {"start": "say:opening a book", "fallback_start": 13.3, "style": "narrative", "image": "frames/02_desk_resistance.png", "crop_focus": [0.28, 0.65, 1.36], "camera": "pan_right", "zoom_amount": 0.05, "auto_whoosh": False},
            {"start": "say:building the project", "fallback_start": 15.4, "style": "narrative", "image": "frames/02_desk_resistance.png", "crop_focus": [0.64, 0.36, 1.30], "camera": "zoom_in", "zoom_amount": 0.06, "auto_whoosh": False},
            {"start": "say:within 30 seconds", "fallback_start": 18.3, "style": "narrative", "image": "frames/02_desk_resistance.png", "crop_focus": [0.60, 0.42, 1.46], "camera": "zoom_in", "zoom_amount": 0.07, "auto_whoosh": False},
            {"start": "say:your mind starts bargaining", "fallback_start": 21.2, "style": "narrative", "image": "frames/02_desk_resistance.png", "crop_focus": [0.48, 0.72, 1.44], "camera": "pan_left", "zoom_amount": 0.05, "sfx": [{"name": "notify_soft", "at": 0.35, "volume": 0.24}], "auto_whoosh": False},
            {"start": "say:just one quick video", "fallback_start": 22.7, "style": "narrative", "image": "frames/01_bed_hook.png", "crop_focus": [0.50, 0.62, 1.36], "camera": "zoom_in", "zoom_amount": 0.06},
            {"start": "say:we usually call that", "fallback_start": 25.9, "style": "punchline", "image": "frames/03_cheap_high_obj.png", "camera": "zoom_in", "zoom_amount": 0.08, "sfx": [{"name": "impact_soft", "at": 0.08, "volume": 0.38}], "text": {"value": "CHEAP HIGH", "at": "say:laziness", "fallback_delay": 0.55, "pos": "bottom", "color": "yellow", "size": 118}},
            {"start": "say:we think we lack", "fallback_start": 27.7, "style": "punchline", "image": "frames/03_cheap_high_obj.png", "crop_focus": [0.50, 0.48, 1.24], "camera": "zoom_out", "zoom_amount": 0.06, "auto_whoosh": False},
            {"start": "say:john salomon", "fallback_start": 30.2, "style": "narrative", "image": "frames/04_barrier_choice.png", "camera": "zoom_in", "zoom_amount": 0.06},

            # === ACT 1: Salamone T-maze barrier & drained baseline (0:34 - 1:25) ===
            {"start": "say:researchers placed rats", "fallback_start": 35.6, "style": "narrative", "image": "frames/04_barrier_choice.png", "crop_focus": [0.48, 0.46, 1.24], "camera": "pan_right", "zoom_amount": 0.05, "auto_whoosh": False},
            {"start": "say:climb a small barrier", "fallback_start": 38.7, "style": "narrative", "image": "frames/04_barrier_choice.png", "crop_focus": [0.76, 0.46, 1.38], "camera": "drift_up", "zoom_amount": 0.06, "auto_whoosh": False},
            {"start": "say:or walk straight to", "fallback_start": 40.9, "style": "narrative", "image": "frames/04_barrier_choice.png", "crop_focus": [0.22, 0.46, 1.36], "camera": "zoom_in", "zoom_amount": 0.06, "auto_whoosh": False},
            {"start": "say:normal rats climbed", "fallback_start": 45.7, "style": "narrative", "image": "frames/04_barrier_choice.png", "crop_focus": [0.74, 0.40, 1.30], "camera": "zoom_in", "zoom_amount": 0.07, "auto_whoosh": False},
            {"start": "say:scientists lowered", "fallback_start": 49.4, "style": "narrative", "image": "frames/05_couch_drained.png", "camera": "zoom_in", "zoom_amount": 0.06},
            {"start": "say:suddenly the rats stopped", "fallback_start": 52.0, "style": "narrative", "image": "frames/04_barrier_choice.png", "crop_focus": [0.46, 0.42, 1.34], "camera": "zoom_out", "zoom_amount": 0.06, "auto_whoosh": False},
            {"start": "say:when researchers removed", "fallback_start": 56.8, "style": "narrative", "image": "frames/04_barrier_choice.png", "crop_focus": [0.78, 0.36, 1.40], "camera": "zoom_in", "zoom_amount": 0.08, "auto_whoosh": False},
            {"start": "say:they didn't lose desire", "fallback_start": 60.9, "style": "punchline", "image": "frames/09_rewire_battery_obj.png", "crop_focus": [0.50, 0.60, 1.26], "camera": "zoom_in", "zoom_amount": 0.06, "sfx": [{"name": "impact_soft", "at": 0.1, "volume": 0.34}]},
            {"start": "say:that is exactly what", "fallback_start": 64.6, "style": "narrative", "image": "frames/05_couch_drained.png", "crop_focus": [0.62, 0.40, 1.32], "camera": "zoom_in", "zoom_amount": 0.06},
            {"start": "say:short videos sugar", "fallback_start": 70.7, "style": "narrative", "image": "frames/05_couch_drained.png", "crop_focus": [0.36, 0.68, 1.42], "camera": "pan_right", "zoom_amount": 0.05, "sfx": [{"name": "notify_soft", "at": 0.2, "volume": 0.22}], "auto_whoosh": False},
            {"start": "say:a 20 -minute study", "fallback_start": 75.7, "style": "narrative", "image": "frames/02_desk_resistance.png", "crop_focus": [0.56, 0.42, 1.36], "camera": "zoom_in", "zoom_amount": 0.07},
            {"start": "say:cheap dopamine made", "fallback_start": 81.7, "style": "punchline", "image": "frames/03_cheap_high_obj.png", "crop_focus": [0.50, 0.50, 1.18], "camera": "zoom_in", "zoom_amount": 0.08},

            # === ACT 2: Seesaw & Extreme Monk Mode Failure (1:26 - 2:29) ===
            {"start": "say:stanford psychiatrist", "fallback_start": 86.0, "style": "punchline", "image": "frames/06_seesaw_obj.png", "camera": "zoom_in", "zoom_amount": 0.06, "sfx": [{"name": "impact_soft", "at": 0.12, "volume": 0.38}], "text": {"value": "THE SEESAW", "at": 0.55, "fallback_delay": 0.55, "pos": "bottom", "color": "white", "size": 112}},
            {"start": "say:pleasure and pain live", "fallback_start": 91.2, "style": "punchline", "image": "frames/06_seesaw_obj.png", "crop_focus": [0.50, 0.50, 1.16], "camera": "pan_right", "zoom_amount": 0.05, "auto_whoosh": False},
            {"start": "say:slam the pleasure side", "fallback_start": 96.1, "style": "punchline", "image": "frames/06_seesaw_obj.png", "crop_focus": [0.28, 0.54, 1.38], "camera": "zoom_in", "zoom_amount": 0.06, "auto_whoosh": False},
            {"start": "say:slams the pain side", "fallback_start": 100.6, "style": "punchline", "image": "frames/06_seesaw_obj.png", "crop_focus": [0.74, 0.42, 1.38], "camera": "zoom_in", "zoom_amount": 0.07, "sfx": [{"name": "impact_soft", "at": 0.15, "volume": 0.32}], "auto_whoosh": False},
            {"start": "say:that flat restless emptiness", "fallback_start": 103.6, "style": "narrative", "image": "frames/05_couch_drained.png", "crop_focus": [0.60, 0.38, 1.44], "camera": "zoom_out", "zoom_amount": 0.07},
            {"start": "say:so people panic", "fallback_start": 110.3, "style": "narrative", "image": "frames/07_monk_mode_room.png", "camera": "zoom_in", "zoom_amount": 0.06},
            {"start": "say:no phone no music", "fallback_start": 114.9, "style": "narrative", "image": "frames/07_monk_mode_room.png", "crop_focus": [0.40, 0.42, 1.36], "camera": "zoom_in", "zoom_amount": 0.07, "auto_whoosh": False},
            {"start": "say:stare at a wall", "fallback_start": 117.8, "style": "narrative", "image": "frames/07_monk_mode_room.png", "crop_focus": [0.68, 0.38, 1.38], "camera": "pan_left", "zoom_amount": 0.05, "auto_whoosh": False},
            {"start": "say:by wednesday night", "fallback_start": 119.9, "style": "narrative", "image": "frames/08_relapse_midnight.png", "camera": "zoom_in", "zoom_amount": 0.07, "sfx": [{"name": "notify_soft", "at": 0.4, "volume": 0.25}]},
            {"start": "say:because dopamine isn't", "fallback_start": 125.3, "style": "narrative", "image": "frames/08_relapse_midnight.png", "crop_focus": [0.58, 0.42, 1.34], "camera": "pan_left", "zoom_amount": 0.05, "auto_whoosh": False},
            {"start": "say:neuroscientist wolfram", "fallback_start": 128.1, "style": "punchline", "image": "frames/06_seesaw_obj.png", "camera": "zoom_out", "zoom_amount": 0.06},
            {"start": "say:the gap between what", "fallback_start": 133.2, "style": "narrative", "image": "frames/04_barrier_choice.png", "crop_focus": [0.48, 0.42, 1.22], "camera": "zoom_in", "zoom_amount": 0.06},
            {"start": "say:lock yourself in an empty", "fallback_start": 137.0, "style": "narrative", "image": "frames/07_monk_mode_room.png", "crop_focus": [0.46, 0.44, 1.28], "camera": "zoom_out", "zoom_amount": 0.06},
            {"start": "say:starving it into panic", "fallback_start": 143.7, "style": "narrative", "image": "frames/08_relapse_midnight.png", "crop_focus": [0.54, 0.60, 1.44], "camera": "zoom_in", "zoom_amount": 0.07},
            {"start": "say:you don't delete dopamine", "fallback_start": 146.0, "style": "punchline", "image": "frames/09_rewire_battery_obj.png", "camera": "zoom_in", "zoom_amount": 0.08, "sfx": [{"name": "impact_soft", "at": 0.08, "volume": 0.40}], "text": {"value": "REWIRE", "at": "say:redirect", "fallback_delay": 0.85, "pos": "bottom", "color": "orange", "size": 128}},

            # === ACT 3: Realistic 3-Step Reset (2:29 - 4:17) ===
            {"start": "say:realistic three -step reset", "fallback_start": 149.8, "style": "punchline", "image": "frames/09_rewire_battery_obj.png", "crop_focus": [0.50, 0.46, 1.20], "camera": "zoom_out", "zoom_amount": 0.06, "auto_whoosh": False},
            {"start": "say:step one protect", "fallback_start": 155.3, "style": "narrative", "image": "frames/10_morning_window.png", "camera": "zoom_in", "zoom_amount": 0.06, "sfx": [{"name": "footsteps", "at": 0.25, "volume": 0.22}]},
            {"start": "say:do not touch a feed", "fallback_start": 158.2, "style": "narrative", "image": "frames/10_morning_window.png", "crop_focus": [0.74, 0.56, 1.42], "camera": "zoom_in", "zoom_amount": 0.06, "auto_whoosh": False},
            {"start": "say:let your eyes see daylight", "fallback_start": 164.3, "style": "narrative", "image": "frames/10_morning_window.png", "crop_focus": [0.46, 0.36, 1.32], "camera": "drift_up", "zoom_amount": 0.05, "auto_whoosh": False},
            {"start": "say:your brain sets its sensitivity", "fallback_start": 169.1, "style": "narrative", "image": "frames/10_morning_window.png", "crop_focus": [0.54, 0.42, 1.22], "camera": "pan_left", "zoom_amount": 0.05, "auto_whoosh": False},
            {"start": "say:spike it at seven", "fallback_start": 174.4, "style": "narrative", "image": "frames/01_bed_hook.png", "crop_focus": [0.54, 0.44, 1.30], "camera": "zoom_in", "zoom_amount": 0.06},
            {"start": "say:keep the seesaw level", "fallback_start": 180.7, "style": "punchline", "image": "frames/06_seesaw_obj.png", "camera": "zoom_out", "zoom_amount": 0.05},
            {"start": "say:step two press", "fallback_start": 183.0, "style": "narrative", "image": "frames/11_deep_focus_desk.png", "camera": "zoom_in", "zoom_amount": 0.06, "sfx": [{"name": "impact_soft", "at": 0.12, "volume": 0.28}]},
            {"start": "say:remember the seesaw", "fallback_start": 187.1, "style": "punchline", "image": "frames/06_seesaw_obj.png", "crop_focus": [0.68, 0.44, 1.28], "camera": "zoom_in", "zoom_amount": 0.06},
            {"start": "say:step into 15 minutes", "fallback_start": 191.6, "style": "narrative", "image": "frames/11_deep_focus_desk.png", "crop_focus": [0.62, 0.36, 1.30], "camera": "zoom_in", "zoom_amount": 0.06},
            {"start": "say:no second screen", "fallback_start": 196.7, "style": "narrative", "image": "frames/11_deep_focus_desk.png", "crop_focus": [0.36, 0.62, 1.34], "camera": "pan_right", "zoom_amount": 0.05, "auto_whoosh": False},
            {"start": "say:press the pain side", "fallback_start": 202.6, "style": "narrative", "image": "frames/11_deep_focus_desk.png", "crop_focus": [0.58, 0.48, 1.38], "camera": "zoom_in", "zoom_amount": 0.06, "auto_whoosh": False},
            {"start": "say:what does your brain do", "fallback_start": 206.1, "style": "punchline", "image": "frames/09_rewire_battery_obj.png", "crop_focus": [0.50, 0.50, 1.22], "camera": "drift_up", "zoom_amount": 0.06},
            {"start": "say:steady wave of earned", "fallback_start": 212.5, "style": "narrative", "image": "frames/10_morning_window.png", "crop_focus": [0.46, 0.38, 1.28], "camera": "zoom_out", "zoom_amount": 0.06},
            {"start": "say:friction first reward", "fallback_start": 219.5, "style": "punchline", "image": "frames/09_rewire_battery_obj.png", "camera": "zoom_in", "zoom_amount": 0.08, "sfx": [{"name": "impact_soft", "at": 0.1, "volume": 0.34}]},
            {"start": "say:step three stop rewarding", "fallback_start": 222.5, "style": "narrative", "image": "frames/12_notebook_check.png", "camera": "zoom_in", "zoom_amount": 0.06},
            {"start": "say:our last video on", "fallback_start": 227.3, "style": "narrative", "image": "frames/02_desk_resistance.png", "crop_focus": [0.56, 0.40, 1.26], "camera": "zoom_out", "zoom_amount": 0.05},
            {"start": "say:flip that loop", "fallback_start": 234.4, "style": "narrative", "image": "frames/12_notebook_check.png", "crop_focus": [0.42, 0.68, 1.38], "camera": "zoom_in", "zoom_amount": 0.07, "sfx": [{"name": "impact_soft", "at": 0.1, "volume": 0.28}]},
            {"start": "say:10 pages 20 pushups", "fallback_start": 238.4, "style": "narrative", "image": "frames/12_notebook_check.png", "crop_focus": [0.60, 0.40, 1.30], "camera": "pan_left", "zoom_amount": 0.05, "auto_whoosh": False},
            {"start": "say:the moment you finish", "fallback_start": 241.6, "style": "narrative", "image": "frames/12_notebook_check.png", "crop_focus": [0.50, 0.56, 1.24], "camera": "zoom_in", "zoom_amount": 0.06, "auto_whoosh": False},
            {"start": "say:didn't feel like doing", "fallback_start": 246.1, "style": "narrative", "image": "frames/12_notebook_check.png", "crop_focus": [0.62, 0.36, 1.40], "camera": "zoom_in", "zoom_amount": 0.07, "auto_whoosh": False},
            {"start": "say:research on effort", "fallback_start": 249.0, "style": "narrative", "image": "frames/11_deep_focus_desk.png", "crop_focus": [0.54, 0.42, 1.26], "camera": "zoom_out", "zoom_amount": 0.05},
            {"start": "say:craving the climb", "fallback_start": 254.0, "style": "punchline", "image": "frames/14_reset_mountain_obj.png", "camera": "zoom_in", "zoom_amount": 0.08, "sfx": [{"name": "impact_soft", "at": 0.12, "volume": 0.34}]},

            # === CLOSING & RESET CTA (4:17 - 4:49) ===
            {"start": "say:the first 48 hours", "fallback_start": 257.3, "style": "narrative", "image": "frames/04_barrier_choice.png", "crop_focus": [0.76, 0.40, 1.34], "camera": "drift_up", "zoom_amount": 0.06, "sfx": [{"name": "footsteps", "at": 0.2, "volume": 0.22}]},
            {"start": "say:sound of your baseline", "fallback_start": 262.9, "style": "narrative", "image": "frames/10_morning_window.png", "crop_focus": [0.46, 0.38, 1.22], "camera": "zoom_in", "zoom_amount": 0.07},
            {"start": "say:stick with it for", "fallback_start": 265.5, "style": "narrative", "image": "frames/12_notebook_check.png", "camera": "zoom_out", "zoom_amount": 0.06},
            {"start": "say:be honest with yourself", "fallback_start": 273.6, "style": "narrative", "image": "frames/11_deep_focus_desk.png", "crop_focus": [0.62, 0.38, 1.34], "camera": "zoom_in", "zoom_amount": 0.06},
            {"start": "say:drop the word reset", "fallback_start": 278.7, "style": "punchline", "image": "frames/14_reset_mountain_obj.png", "camera": "zoom_in", "zoom_amount": 0.09, "sfx": [{"name": "impact_soft", "at": 0.22, "volume": 0.42}], "text": {"value": "RESET", "at": "say:reset", "fallback_delay": 0.55, "pos": "bottom", "color": "yellow", "size": 134}},
            {"start": "say:click the video on", "fallback_start": 286.2, "style": "narrative", "image": "frames/01_bed_hook.png", "crop_focus": [0.56, 0.44, 1.22], "camera": "zoom_out", "zoom_amount": 0.05},
        ],
    }

    OUT_JSON.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {OUT_JSON} ({len(spec['cuts'])} cuts)")

    # Fix minor Whisper proper-noun / ASR spellings in subtitles_en.srt cleanly
    if SRT_PATH.exists():
        srt = SRT_PATH.read_text(encoding="utf-8")
        replacements = {
            "John Salomon": "John Salamone",
            "Anna Lemke": "Anna Lembke",
            "Wolfram Sultz": "Wolfram Schultz",
            "dragon concrete": "dragging concrete",
            "height playlist": "hype playlist",
            "you'd finished": "you'd finish",
        }
        changed = 0
        for old, new in replacements.items():
            if old in srt:
                srt = srt.replace(old, new)
                changed += 1
        SRT_PATH.write_text(srt, encoding="utf-8")
        print(f"Cleaned {changed} ASR caption spellings in {SRT_PATH}")


if __name__ == "__main__":
    main()
