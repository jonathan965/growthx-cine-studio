#!/usr/bin/env python3
"""GROWTHx Cinematic Narrative 2D-in-HD Renderer (1920x1080, 24 fps, Colab-ready).

Strict visual rules:
- 85% Wojak Wisdom hybrid narrative frames (2D character integrated inside real HD photo environments)
- 10-15% PsychToons focal-object punchline frames (dark textured bg + 1 focal object + 2-4 giant words)
- ZERO slides, ZERO bullet boxes, ZERO numbered lists, ZERO paragraph subtitles
- Smooth camera motion (zoom_in, zoom_out, pan_left, pan_right, drift_up, alarm_shake)
- Subtle vignette + 1.8% film grain + automatic SFX (whoosh / pop / thud / alarm)
- Phrase-anchored timing ("start": "say:...") via audio/words.json (Qwen3-TTS + faster-whisper)
"""
import argparse
import json
import math
import os
import re
import subprocess
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

try:
    import cv2
except ImportError:
    cv2 = None

try:
    from words_to_srt import export_srt
except ImportError:
    export_srt = None

COLORS = {
    "white": (248, 250, 252),
    "orange": (249, 115, 22),
    "yellow": (250, 204, 21),
    "blue": (59, 130, 246),
    "red": (239, 68, 68),
}


def find_font(bold=True):
    candidates = (
        [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf",
        ]
        if bold
        else [
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        ]
    )
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


FONT_BOLD = find_font(True)
_FONTS = {}


def get_font(size: int):
    if size not in _FONTS:
        _FONTS[size] = ImageFont.truetype(FONT_BOLD, size) if FONT_BOLD else ImageFont.load_default()
    return _FONTS[size]


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_out_back(x: float, overshoot: float = 1.35) -> float:
    x = max(0.0, min(1.0, x))
    c3 = overshoot + 1.0
    return 1.0 + c3 * ((x - 1.0) ** 3) + overshoot * ((x - 1.0) ** 2)


NUM_MAP = {
    "zero": "0", "one": "1", "two": "2", "three": "3", "four": "4", "five": "5",
    "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10",
    "ninety": "90", "hundred": "100", "threehundred": "300",
}
STOP_WORDS = {"the", "a", "an", "and", "or", "to", "of", "in", "on", "at", "for", "is", "are", "was", "it", "you", "your", "that", "this", "so", "then", "but"}


def norm_tok(w: str) -> str:
    t = re.sub(r"[^a-z0-9]", "", str(w).lower())
    return NUM_MAP.get(t, t)


def resolve_time(expr, words, fallback: float = 0.0, min_idx: int = 0) -> tuple[float, int, str]:
    """Monotonic, number-normalized fuzzy phrase matcher against Whisper words.json.
    Returns (timestamp_sec, matched_word_index, debug_match_str).
    """
    if isinstance(expr, (int, float)):
        return float(expr), min_idx, f"fixed:{expr}"
    if not isinstance(expr, str):
        return fallback, min_idx, f"fallback:{fallback}"
    if not expr.startswith("say:"):
        return float(expr), min_idx, f"fixed:{expr}"
    if not words:
        return fallback, min_idx, f"no-words-fallback:{fallback}"

    raw_phrase = expr[4:].strip()
    p_toks = [norm_tok(w) for w in raw_phrase.split() if norm_tok(w)]
    if not p_toks:
        return fallback, min_idx, f"empty-fallback:{fallback}"

    w_norm = [norm_tok(w.get("w", "")) for w in words]
    n = len(w_norm)
    m = len(p_toks)

    # 1) Exact normalized subsequence match from min_idx onward
    for i in range(min_idx, max(min_idx, n - m + 1)):
        if w_norm[i : i + m] == p_toks:
            snippet = " ".join(str(words[j]["w"]) for j in range(i, min(n, i + m)))
            return float(words[i]["t0"]), i, f'exact:"{snippet}"'

    # 2) Fuzzy sliding-window match (handles Whisper splitting "a.m.", "544" -> "five forty four", etc.)
    p_content = [t for t in p_toks if t not in STOP_WORDS] or p_toks
    win_len = max(m + 2, 4)
    best_score = 0.0
    best_i = -1
    for i in range(min_idx, n):
        window = w_norm[i : min(n, i + win_len)]
        if not window:
            continue
        # Count ordered/present content matches + bonus if window starts with first content word
        hits = sum(1 for t in p_content if t in window)
        ratio = hits / len(p_content)
        start_bonus = 0.15 if (window[0] == p_toks[0] or window[0] == p_content[0]) else 0.0
        score = ratio + start_bonus
        if score > best_score and ratio >= 0.5:
            best_score = score
            best_i = i
            if ratio == 1.0 and start_bonus > 0:
                break

    if best_i >= 0:
        # Snap to exact start of first matched phrase token inside the window
        snap_i = best_i
        for j in range(best_i, min(n, best_i + 3)):
            if w_norm[j] in (p_toks[0], p_content[0]):
                snap_i = j
                break
        snippet = " ".join(str(words[j]["w"]) for j in range(snap_i, min(n, snap_i + m + 1)))
        return float(words[snap_i]["t0"]), snap_i, f'fuzzy({best_score:.2f}):"{snippet}"'

    return fallback, min_idx, f"UNMATCHED-fallback:{fallback}"


def make_vignette(w: int, h: int, strength: float = 0.34) -> np.ndarray:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dist = np.sqrt(((xx - w / 2.0) / (w / 2.0)) ** 2 + ((yy - h / 2.0) / (h / 2.0)) ** 2)
    vig = np.clip(1.0 - strength * (dist ** 1.8), 0.45, 1.0)
    return vig[:, :, None]


def make_grain(w: int, h: int, strength: float = 0.018) -> np.ndarray:
    rng = np.random.default_rng(777)
    return rng.normal(0.0, 255.0 * strength, (h, w, 1)).astype(np.float32)


class CineRenderer:
    def __init__(self, spec: dict, base_dir: Path, project_root: Path):
        self.spec = spec
        self.base_dir = base_dir
        self.root = project_root
        self.W = int(spec.get("width", 1920))
        self.H = int(spec.get("height", 1080))
        self.fps = int(spec.get("fps", 24))
        self.grain_strength = float(spec.get("grain", 0.018))
        self.vig = make_vignette(self.W, self.H, float(spec.get("vignette", 0.30)))
        self.grain = make_grain(self.W, self.H, self.grain_strength)
        self.img_cache = {}

        # Load words.json if present (synced with Qwen3-TTS + faster-whisper)
        self.words = []
        self.words_path = None
        words_rel = spec.get("audio", {}).get("words")
        if words_rel:
            wp = self.resolve_path(words_rel)
            if wp.exists():
                self.words_path = wp
                data = json.loads(wp.read_text())
                self.words = data.get("words", [])
                if data.get("duration") and not spec.get("lock_duration"):
                    self.spec_duration = float(data["duration"]) + 0.4
                else:
                    self.spec_duration = float(spec.get("duration", 14.0))
            else:
                self.spec_duration = float(spec.get("duration", 14.0))
        else:
            self.spec_duration = float(spec.get("duration", 14.0))

        self.duration = self.spec_duration
        self.cuts = []
        raw_cuts = spec.get("cuts", [])
        cursor_idx = 0
        for idx, c in enumerate(raw_cuts):
            cc = dict(c)
            fb = float(c.get("fallback_start", idx * 4.5))
            t_start, matched_idx, dbg = resolve_time(c.get("start", fb), self.words, fallback=fb, min_idx=cursor_idx)
            # Keep cuts strictly monotonic even on fallback
            if idx > 0 and t_start < self.cuts[-1]["_start"] + 0.4:
                t_start = self.cuts[-1]["_start"] + 1.5
            cc["_start"] = t_start
            cc["_word_idx"] = matched_idx
            cursor_idx = max(cursor_idx, matched_idx)
            print(f"  Cut {idx:02d} [{Path(cc['image']).stem:18s}] @ {t_start:6.2f}s  ({dbg})")
            txt = (c.get("text") or {}).get("value", "")
            if txt and len(txt.split()) > 4:
                print(f"[Style QA Warning] Cut {idx} text '{txt}' has > 4 words!")
            self.cuts.append(cc)

        for idx, cc in enumerate(self.cuts):
            if "end" in cc:
                t_end, _, _ = resolve_time(cc["end"], self.words, fallback=self.duration, min_idx=cc["_word_idx"])
                cc["_end"] = t_end
            elif idx + 1 < len(self.cuts):
                cc["_end"] = self.cuts[idx + 1]["_start"]
            else:
                cc["_end"] = self.duration
            cc["_dur"] = max(0.3, cc["_end"] - cc["_start"])

            # Resolve optional text reveal timestamp (searching from this cut's word index!)
            if cc.get("text"):
                t_cfg = dict(cc["text"])
                t_fb = cc["_start"] + float(t_cfg.get("fallback_delay", 0.35))
                if isinstance(t_cfg.get("at"), str) and t_cfg["at"].startswith("say:"):
                    t_abs, _, t_dbg = resolve_time(t_cfg["at"], self.words, fallback=t_fb, min_idx=cc["_word_idx"])
                    # Clamp text reveal inside this cut's window so it never misses or fires late
                    if t_abs < cc["_start"] or t_abs > cc["_end"] - 0.25:
                        t_abs = min(cc["_end"] - 0.3, cc["_start"] + 0.35)
                    t_cfg["_at_abs"] = t_abs
                    print(f"    -> Text '{t_cfg.get('value')}' @ {t_abs:6.2f}s ({t_dbg})")
                else:
                    t_cfg["_at_abs"] = cc["_start"] + float(t_cfg.get("at", 0.35))
                cc["text"] = t_cfg

        # Kinetic hook is OFF by default (user adds 0:00–0:10 hook text in editor).
        # Opt in only with "kinetic_hook": {"enabled": true, "cues": [...]}.
        kh_cfg = spec.get("kinetic_hook") or {}
        self.hook_max_end = min(10.0, float(kh_cfg.get("max_end", 8.5)))
        self.hook_cues = []
        if kh_cfg.get("enabled", False):
            hk_idx = 0
            for hc in kh_cfg.get("cues", []):
                fb_s = float(hc.get("fallback_start", 0.0))
                fb_e = float(hc.get("fallback_end", min(self.hook_max_end, fb_s + 3.2)))
                ts, hk_idx, s_dbg = resolve_time(hc.get("start", fb_s), self.words, fallback=fb_s, min_idx=hk_idx)
                te, _, _ = resolve_time(hc.get("end", fb_e), self.words, fallback=fb_e, min_idx=hk_idx)
                ts = max(0.0, min(self.hook_max_end - 0.2, ts))
                te = max(ts + 0.4, min(self.hook_max_end, te))
                self.hook_cues.append({
                    "text": str(hc.get("text", "")).strip(),
                    "start": ts,
                    "end": te,
                    "size": int(hc.get("size", 96)),
                    "y": int(hc.get("y", int(self.H * 0.76))),
                    "wipe_dur": float(hc.get("wipe_dur", 0.48)),
                    "fade_out": float(hc.get("fade_out", 0.28)),
                })
                print(f"  [KineticHook] '{hc.get('text', '')}' @ {ts:.2f}s->{te:.2f}s ({s_dbg})")
        elif kh_cfg:
            print("  [KineticHook] OFF by default (set \"enabled\": true to render 0:00-0:10 hook text)")

        uniq_imgs = len({c.get("image") for c in self.cuts})
        crop_cuts = sum(1 for c in self.cuts if c.get("crop_focus"))
        avg_use = len(self.cuts) / max(1, uniq_imgs)
        print(f"[CineEngine] {len(self.cuts)} cuts, {uniq_imgs} unique imgs ({avg_use:.2f}x avg), {crop_cuts}/{len(self.cuts)} crop_focus, {self.duration:.2f}s (words.json={'loaded' if self.words else 'fallback timings'})")
        if avg_use > 2.8:
            print(f"[Style QA Warning] High image reuse ({avg_use:.2f}x/img). Aim for <= 2.5x with more unique frames.")
        if self.cuts and (crop_cuts / len(self.cuts)) > 0.40:
            print(f"[Style QA Warning] Heavy crop_focus usage ({crop_cuts}/{len(self.cuts)} cuts). Keep <= 35% for subtle Ep01-style motion.")

    def resolve_path(self, rel: str) -> Path:
        p = Path(rel)
        if p.is_absolute():
            return p
        if (self.base_dir / p).exists():
            return self.base_dir / p
        return self.root / p

    def load_frame_overscan(self, rel: str):
        if rel not in self.img_cache:
            p = self.resolve_path(rel)
            im = Image.open(p).convert("RGB")
            # 12% overscan for silky zoom/pan/shake without edge clipping
            ow, oh = int(self.W * 1.12), int(self.H * 1.12)
            src_r = im.width / im.height
            dst_r = ow / oh
            if src_r > dst_r:
                nw = int(im.height * dst_r)
                x0 = (im.width - nw) // 2
                im = im.crop((x0, 0, x0 + nw, im.height))
            else:
                nh = int(im.width / dst_r)
                y0 = (im.height - nh) // 2
                im = im.crop((0, y0, im.width, y0 + nh))
            im_rs = im.resize((ow, oh), Image.LANCZOS)
            self.img_cache[rel] = np.ascontiguousarray(im_rs, dtype=np.uint8) if cv2 else im_rs
        return self.img_cache[rel]

    def render_cut_frame(self, cut: dict, abs_t: float, frame_idx: int, apply_fx: bool = True) -> np.ndarray:
        local_t = max(0.0, abs_t - cut["_start"])
        dur = cut["_dur"]
        prog = max(0.0, min(1.0, local_t / max(0.01, dur)))

        os_src = self.load_frame_overscan(cut["image"])
        os_h, os_w = (os_src.shape[0], os_src.shape[1]) if cv2 else (os_src.height, os_src.width)
        cam = cut.get("camera", "zoom_in")
        max_z_amt = float(self.spec.get("max_zoom_amount", 0.08))
        z_amt = min(max_z_amt, max(0.0, float(cut.get("zoom_amount", 0.06))))
        # Optional crop_focus: [cx, cy, base_zoom] — clamped to keep zooms subtle like Ep01 (override with max_crop_zoom)
        max_crop_zoom = float(self.spec.get("max_crop_zoom", 1.25))
        focus = cut.get("crop_focus")
        raw_base_zoom = float(focus[2]) if (focus and len(focus) >= 3) else 1.0
        base_zoom = min(max_crop_zoom, max(1.0, raw_base_zoom))
        px = float(focus[0]) if (focus and len(focus) >= 2) else 0.5
        py = float(focus[1]) if (focus and len(focus) >= 2) else 0.5

        zoom = base_zoom
        shake_x = 0.0
        shake_y = 0.0

        if cam == "zoom_in":
            zoom = base_zoom + z_amt * prog
            if not focus:
                px = 0.5 + 0.06 * prog
        elif cam == "zoom_out":
            zoom = (base_zoom + z_amt) - z_amt * prog
        elif cam == "pan_left":
            zoom = max(base_zoom, 1.05)
            px = min(0.85, px + 0.18) - 0.36 * prog
        elif cam == "pan_right":
            zoom = max(base_zoom, 1.05)
            px = max(0.15, px - 0.18) + 0.36 * prog
        elif cam == "drift_up":
            zoom = base_zoom + 0.04 + 0.04 * prog
            py = min(0.80, py + 0.12) - 0.24 * prog
        elif cam == "alarm_shake":
            zoom = base_zoom + 0.02 + 0.06 * prog
            if local_t < 0.95:
                amp = 9.0 * (1.0 - local_t / 0.95)
                shake_x = math.sin(local_t * 95.0) * amp
                shake_y = math.cos(local_t * 115.0) * (amp * 0.6)

        crop_w = os_w / zoom
        crop_h = os_h / zoom
        max_x = max(0.0, os_w - crop_w)
        max_y = max(0.0, os_h - crop_h)
        x0 = max(0.0, min(max_x, max_x * px + shake_x))
        y0 = max(0.0, min(max_y, max_y * py + shake_y))

        if cv2:
            ix0, iy0 = int(round(x0)), int(round(y0))
            ix1 = min(os_w, max(ix0 + 2, int(round(x0 + crop_w))))
            iy1 = min(os_h, max(iy0 + 2, int(round(y0 + crop_h))))
            arr_u8 = cv2.resize(os_src[iy0:iy1, ix0:ix1], (self.W, self.H), interpolation=cv2.INTER_LINEAR)
        else:
            frame = os_src.crop((x0, y0, x0 + crop_w, y0 + crop_h)).resize((self.W, self.H), Image.BICUBIC)
            arr_u8 = np.array(frame, dtype=np.uint8)

        t_cfg = cut.get("text")
        has_text = bool(t_cfg and abs_t >= t_cfg["_at_abs"])
        active_hc = None
        if self.hook_cues and abs_t <= self.hook_max_end:
            for hc in self.hook_cues:
                if hc["start"] <= abs_t <= hc["end"] and hc["text"]:
                    active_hc = hc
                    break

        # Ultra-fast path: skip Pillow & float32 completely when frame has no text/hook and FFmpeg applies vignette/grain
        if not apply_fx and not has_text and not active_hc:
            return arr_u8

        arr = arr_u8.astype(np.float32) * self.vig if apply_fx else arr_u8.astype(np.float32)

        # Optional minimal 2-4 word impact text (ZERO boxes, pure Wojak Wisdom / PsychToons typography)
        if has_text:
            img_rgba = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
            ov = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
            draw = ImageDraw.Draw(ov)

            dt = abs_t - t_cfg["_at_abs"]
            pop = ease_out_back(dt / 0.22, overshoot=1.25)
            alpha = int(255 * ease_out_cubic(dt / 0.14))
            base_size = int(t_cfg.get("size", 112))
            font = get_font(max(36, int(base_size * min(1.06, pop))))
            val = str(t_cfg.get("value", ""))
            col = COLORS.get(t_cfg.get("color", "white"), COLORS["white"])
            bbox = draw.textbbox((0, 0), val, font=font)
            tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

            pos = t_cfg.get("pos", "bottom")
            if pos == "center":
                tx, ty = (self.W - tw) // 2, (self.H - th) // 2
            elif pos == "top":
                tx, ty = (self.W - tw) // 2, 95
            elif pos == "top_left":
                tx, ty = 135, 95
            elif pos == "top_right":
                tx, ty = self.W - tw - 135, 95
            elif pos == "bottom_left":
                tx, ty = 135, self.H - th - 110
            elif pos == "bottom_right":
                tx, ty = self.W - tw - 135, self.H - th - 110
            elif pos == "left":
                tx, ty = 135, (self.H - th) // 2 - 40
            elif pos == "right":
                tx, ty = self.W - tw - 135, (self.H - th) // 2 - 40
            else:  # bottom
                tx, ty = (self.W - tw) // 2, self.H - th - 110

            # Clean bold dark stroke + soft drop shadow (NO box!)
            shadow_a = int(alpha * 0.80)
            for ox, oy in [(0, 6), (5, 7), (-3, 0), (3, 0), (0, -3), (0, 3)]:
                draw.text((tx + ox, ty + oy), val, font=font, fill=(10, 12, 18, shadow_a))
            draw.text((tx, ty), val, font=font, fill=(*col, alpha))

            img_rgba.alpha_composite(ov)
            arr = np.array(img_rgba.convert("RGB"), dtype=np.float32)

        # Optional Wojak Wisdom 0:00–0:08 kinetic text hook (pure white #FFFFFF, NO box, soft diffuse black shadow, fade+wipe)
        if active_hc:
            arr = self.composite_kinetic_hook(arr, active_hc, abs_t)

        # Subtle film grain unifying HD photo & 2D character (in FFmpeg during full render)
        if apply_fx and self.grain_strength > 0:
            sx = (frame_idx * 41) % self.W
            sy = (frame_idx * 59) % self.H
            g = np.roll(self.grain, shift=(sy, sx), axis=(0, 1))
            arr = np.clip(arr + g, 0, 255)

        return np.clip(arr, 0, 255).astype(np.uint8)

    def composite_kinetic_hook(self, arr: np.ndarray, hc: dict, abs_t: float) -> np.ndarray:
        """Wojak Wisdom style 0:00-0:08 hook: pure #FFFFFF sans-serif, NO box, soft diffuse black shadow, fade + wipe."""
        dt = abs_t - hc["start"]
        rem = hc["end"] - abs_t
        fade_in = ease_out_cubic(dt / 0.24)
        fade_out = ease_out_cubic(rem / max(0.05, hc["fade_out"])) if rem < hc["fade_out"] else 1.0
        alpha_f = max(0.0, min(1.0, fade_in * fade_out))
        if alpha_f <= 0.01:
            return arr

        wipe_p = ease_out_cubic(dt / max(0.12, hc["wipe_dur"]))
        font = get_font(hc["size"])
        max_w = self.W - 260

        # Wrap into 1-2 balanced lines
        tmp_draw = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
        words = hc["text"].split()
        lines = []
        cur = []
        for w in words:
            cand = " ".join(cur + [w])
            bw = tmp_draw.textbbox((0, 0), cand, font=font)[2]
            if cur and bw > max_w:
                lines.append(" ".join(cur))
                cur = [w]
            else:
                cur.append(w)
        if cur:
            lines.append(" ".join(cur))

        line_h = int(hc["size"] * 1.18)
        total_h = line_h * len(lines)
        start_y = hc["y"] - total_h // 2

        # Soft diffuse black shadow layer (blurred alpha, zero hard box!)
        shadow_layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        s_draw = ImageDraw.Draw(shadow_layer)
        text_layer = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        t_draw = ImageDraw.Draw(text_layer)

        a_txt = int(255 * alpha_f)
        a_shd = int(215 * alpha_f)
        min_x, max_x = self.W, 0
        for i, ln in enumerate(lines):
            bb = t_draw.textbbox((0, 0), ln, font=font)
            lw = bb[2] - bb[0]
            tx = (self.W - lw) // 2
            ty = start_y + i * line_h
            min_x = min(min_x, tx)
            max_x = max(max_x, tx + lw)
            s_draw.text((tx, ty + 6), ln, font=font, fill=(0, 0, 0, a_shd))
            t_draw.text((tx, ty), ln, font=font, fill=(255, 255, 255, a_txt))

        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=14))
        combined = Image.alpha_composite(shadow_layer, text_layer)

        # Progressive left-to-right soft reveal wipe
        if wipe_p < 0.999 and max_x > min_x:
            reveal_x = min_x + int((max_x - min_x + 80) * wipe_p)
            c_arr = np.array(combined, dtype=np.float32)
            xs = np.arange(self.W, dtype=np.float32)[None, :]
            feather = np.clip((reveal_x - xs) / 70.0, 0.0, 1.0)
            c_arr[:, :, 3] *= feather
            combined = Image.fromarray(np.clip(c_arr, 0, 255).astype(np.uint8), "RGBA")

        img_rgba = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
        img_rgba.alpha_composite(combined)
        return np.array(img_rgba.convert("RGB"), dtype=np.float32)

    def collect_sfx(self):
        events = []
        default_sv = float(self.spec.get("audio", {}).get("sfx_volume", 0.45))
        for idx, c in enumerate(self.cuts):
            st = c["_start"]
            if idx > 0 and c.get("auto_whoosh", True):
                events.append((st, c.get("whoosh_name", "whoosh_soft" if (self.root / "assets/sfx/whoosh_soft.wav").exists() else "whoosh"), default_sv * 0.75))
            for s in c.get("sfx", []):
                if isinstance(s.get("at"), str) and s["at"].startswith("say:"):
                    t_ev, _, _ = resolve_time(s["at"], self.words, fallback=st + float(s.get("fallback_delay", 0.0)), min_idx=c["_word_idx"])
                else:
                    t_ev = st + float(s.get("at", 0.0))
                ev_vol = float(s.get("volume", default_sv))
                events.append((t_ev, s["name"], ev_vol))
            if c.get("text") and c["text"].get("sfx"):
                events.append((c["text"]["_at_abs"], c["text"]["sfx"], default_sv))
        return events

    def build_audio(self, tmp_dir: Path) -> Path:
        au = self.spec.get("audio", {})
        inputs = ["-f", "lavfi", "-t", f"{self.duration:.3f}", "-i", "anullsrc=r=48000:cl=stereo"]
        filters = []
        labels = ["[0:a]"]
        idx = 1

        if au.get("voice") and self.resolve_path(au["voice"]).exists():
            inputs += ["-t", f"{self.duration:.3f}", "-i", str(self.resolve_path(au["voice"]))]
            filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.0[va]")
            labels.append("[va]")
            idx += 1

        if au.get("music") and self.resolve_path(au["music"]).exists():
            inputs += ["-stream_loop", "-1", "-t", f"{self.duration:.3f}", "-i", str(self.resolve_path(au["music"]))]
            mv = float(au.get("music_volume", 0.11))
            filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={mv}[ma]")
            labels.append("[ma]")
            idx += 1

        if au.get("ambience") and self.resolve_path(au["ambience"]).exists():
            inputs += ["-stream_loop", "-1", "-t", f"{self.duration:.3f}", "-i", str(self.resolve_path(au["ambience"]))]
            av = float(au.get("ambience_volume", 0.10))
            filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={av}[amb]")
            labels.append("[amb]")
            idx += 1

        sfx_dir = self.root / "assets" / "sfx"
        for k, (ev_t, name, ev_vol) in enumerate(self.collect_sfx()):
            sp = sfx_dir / f"{name}.wav"
            if not sp.exists():
                sp = self.resolve_path(name)
            if not sp.exists() or ev_t < 0 or ev_t >= self.duration:
                continue
            ms = int(round(ev_t * 1000))
            inputs += ["-i", str(sp)]
            lbl = f"s{k}"
            filters.append(f"[{idx}:a]aresample=48000,aformat=channel_layouts=stereo,volume={ev_vol:.3f},adelay={ms}|{ms}[{lbl}]")
            labels.append(f"[{lbl}]")
            idx += 1

        out_a = tmp_dir / "mix.m4a"
        fc = ";".join(filters + [f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0,alimiter=limit=0.95[aout]"])
        subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", fc, "-map", "[aout]", "-c:a", "aac", "-b:a", "192k", str(out_a)], check=True)
        return out_a

    def maybe_export_srt(self, out_mp4: Path, srt_out: Path | None = None):
        if export_srt and self.words_path and self.words_path.exists():
            target = srt_out if srt_out else out_mp4.with_suffix(".srt")
            export_srt(self.words_path, target)

    def render_stills(self, out_mp4: Path):
        stills_dir = out_mp4.parent / f"{out_mp4.stem}_stills"
        stills_dir.mkdir(parents=True, exist_ok=True)
        sample_times = []
        # Sample kinetic hook midpoints first if configured
        for hc in self.hook_cues:
            sample_times.append((0.5 * (hc["start"] + hc["end"]), "hook"))
        for idx, c in enumerate(self.cuts):
            sample_times.append((c["_start"] + c["_dur"] * 0.65, f"cut{idx:02d}_{Path(c['image']).stem}"))

        thumbs = []
        for k, (ts, tag) in enumerate(sample_times):
            c_idx = 0
            for j, c in enumerate(self.cuts):
                if ts >= c["_start"]:
                    c_idx = j
            arr = self.render_cut_frame(self.cuts[c_idx], ts, int(ts * self.fps))
            im = Image.fromarray(arr)
            im.save(stills_dir / f"{k:02d}_{tag}_{ts:.1f}s.jpg", quality=88)
            thumbs.append(im.resize((640, 360), Image.LANCZOS))

        cols = 3
        rows = max(1, math.ceil(len(thumbs) / cols))
        sheet = Image.new("RGB", (cols * 640, rows * 360), (10, 14, 24))
        for i, th in enumerate(thumbs):
            sheet.paste(th, ((i % cols) * 640, (i // cols) * 360))
        sheet_path = stills_dir / "sheet.jpg"
        sheet.save(sheet_path, quality=90)
        print(f"[Stills] Saved {len(thumbs)} frames + contact sheet -> {sheet_path}")

    def remux_audio(self, out_mp4: Path, srt_out: Path | None = None):
        """Fast audio-only remix & remux using ffmpeg -c:v copy (~2s, zero video re-encoding)."""
        if not out_mp4.exists():
            raise FileNotFoundError(f"Cannot --remux-audio: {out_mp4} does not exist yet.")
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            audio_p = self.build_audio(tmp_dir)
            tmp_mp4 = tmp_dir / "remuxed.mp4"
            subprocess.run([
                "ffmpeg", "-y", "-v", "error",
                "-i", str(out_mp4),
                "-i", str(audio_p),
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "copy",
                "-movflags", "+faststart", "-shortest",
                str(tmp_mp4),
            ], check=True)
            tmp_mp4.replace(out_mp4)
            print(f"[Remux] Audio updated with -c:v copy in seconds -> {out_mp4}")
        self.maybe_export_srt(out_mp4, srt_out)

    def render(self, out_mp4: Path, srt_out: Path | None = None):
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        total_frames = max(1, int(round(self.duration * self.fps)))
        with tempfile.TemporaryDirectory() as tmp:
            audio_p = self.build_audio(Path(tmp))
            vf_parts = []
            if float(self.spec.get("vignette", 0.30)) > 0:
                vf_parts.append("vignette=angle=0.32")
            if self.grain_strength > 0:
                vf_parts.append("noise=alls=3:allf=t+u")
            vf_args = ["-vf", ",".join(vf_parts)] if vf_parts else []
            cmd = [
                "ffmpeg", "-y", "-v", "error",
                "-f", "rawvideo", "-pix_fmt", "rgb24",
                "-s", f"{self.W}x{self.H}", "-r", str(self.fps),
                "-i", "-",
                "-i", str(audio_p),
                "-map", "0:v:0", "-map", "1:a:0",
            ] + vf_args + [
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "22",
                "-maxrate", "8M", "-bufsize", "16M", "-movflags", "+faststart",
                "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest",
                str(out_mp4),
            ]
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
            print(f"[Render v1.2] {total_frames} frames ({self.duration:.2f}s @ {self.W}x{self.H} {self.fps}fps, cv2={'ON' if cv2 else 'OFF'}) -> {out_mp4}")
            c_idx = 0
            for i in range(total_frames):
                t = i / self.fps
                while c_idx + 1 < len(self.cuts) and t >= self.cuts[c_idx]["_end"]:
                    c_idx += 1
                frame = self.render_cut_frame(self.cuts[c_idx], t, i, apply_fx=False)
                proc.stdin.write(frame.tobytes())
                if (i + 1) % (self.fps * 15) == 0 or i + 1 == total_frames:
                    print(f"  progress: {i + 1}/{total_frames} ({100.0 * (i + 1) / total_frames:.0f}%)", flush=True)
            proc.stdin.close()
            rc = proc.wait()
            if rc != 0:
                raise RuntimeError(f"ffmpeg failed with {rc}")
            print(f"[Done] {out_mp4}")
        self.maybe_export_srt(out_mp4, srt_out)


def main():
    ap = argparse.ArgumentParser(description="GROWTHx Cine Studio v1.1 Renderer")
    ap.add_argument("spec", help="Path to cinematic episode.json")
    ap.add_argument("out", help="Output MP4 path")
    ap.add_argument("--stills", action="store_true", help="Fast QA contact sheet of hook + all cuts")
    ap.add_argument("--remux-audio", action="store_true", help="Fast audio-only remix with ffmpeg -c:v copy (~2s)")
    ap.add_argument("--srt", default=None, help="Optional custom output path for English .srt CC file")
    args = ap.parse_args()
    sp = Path(args.spec).resolve()
    spec = json.loads(sp.read_text())
    root = Path(__file__).resolve().parent.parent
    renderer = CineRenderer(spec, sp.parent, root)
    srt_p = Path(args.srt).resolve() if args.srt else None
    if args.stills:
        renderer.render_stills(Path(args.out))
    elif args.remux_audio:
        renderer.remux_audio(Path(args.out), srt_p)
    else:
        renderer.render(Path(args.out), srt_p)


if __name__ == "__main__":
    main()
