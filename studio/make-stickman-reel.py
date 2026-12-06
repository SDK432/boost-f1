#!/usr/bin/env python3
"""
Boost F1 — Stickman F1 + Animated Top-Down Track + Motorsport SFX Reel Engine
1080x1920, 24fps, H.264 + AAC, 0 credits, 100% copyright-free & automatable.

Supported animated scene types:
  - lights_out        : 5 F1 start lights + launch beep SFX + 2 top-down cars blasting off grid + cheering Stickman
  - track_overtake    : Neon spline circuit map + 2 top-down F1 cars racing & overtaking in Turn 1 + sparks + Stickman
  - vsc_drama         : Flashing yellow VSC alert + smoking stopped car + waving flag + pulsing F1 Radio waveform + shocked Stickman
  - duel_bars         : Rival helmeted Stickmen pushing animated head-to-head points bars with sparks at midpoint
  - counter_spotlight : Rolling stat counter (e.g. 001 -> 228) + waving checkered flag + Stickman holding helmet
  - cta               : Animated checkered frame + pointing Stickman + debate CTA + BOOSTF1.COM
"""

import argparse
import asyncio
import json
import math
import random
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 24
FONTS_DIR = Path(r"C:\Windows\Fonts")


def load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for name in candidates:
        p = FONTS_DIR / name
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def ease_out(t: float) -> float:
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3


def ease_in_out(t: float) -> float:
    t = clamp(t)
    return t * t * (3.0 - 2.0 * t)


async def synthesize_voice(text: str, voice: str, rate: str, out_mp3: Path) -> list[dict[str, Any]]:
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate, boundary="WordBoundary")
    words: list[dict[str, Any]] = []
    with open(out_mp3, "wb") as f:
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                start_s = chunk["offset"] / 10_000_000.0
                dur_s = chunk["duration"] / 10_000_000.0
                words.append({
                    "text": chunk["text"],
                    "start": start_s,
                    "end": start_s + max(dur_s, 0.11),
                })
    return words


def get_audio_duration(ffmpeg_bin: str, audio_path: Path) -> float:
    proc = subprocess.run(
        [ffmpeg_bin, "-i", str(audio_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="ignore",
    )
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            part = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = part.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 32.0


def synthesize_sfx_bed(
    duration_s: float,
    scene_windows: list[dict[str, Any]],
    out_wav: Path,
    sr: int = 22050,
) -> None:
    """Procedural motorsport SFX: F1 start light beeps, engine sweep, F1 radio chirp, scene whooshes, rhythmic pulse."""
    n_samples = int(duration_s * sr)
    buf = [0.0] * n_samples

    # 1. Energetic electronic racing beat underneath (128 BPM)
    beat_period = 60.0 / 128.0
    for i in range(n_samples):
        t = i / sr
        beat_pos = (t % beat_period) / beat_period
        kick_env = math.exp(-beat_pos * 18.0)
        kick_f = 95.0 * math.exp(-beat_pos * 12.0) + 46.0
        kick = math.sin(2 * math.pi * kick_f * beat_pos * beat_period) * 0.22 * kick_env
        bass_pulse = math.sin(2 * math.pi * 65.41 * t) * 0.11 * (0.45 + 0.55 * math.sin(2 * math.pi * 2.13 * t))
        hihat = ((math.sin(i * 12.9898) * 43758.5453) % 1.0 - 0.5) * 0.045 * math.exp(-((t % (beat_period / 2.0)) / (beat_period / 2.0)) * 35.0)
        buf[i] = kick + bass_pulse + hihat

    def add_tone(t0: float, dur: float, freq0: float, freq1: float, amp: float, wave_type: str = "sine") -> None:
        i0 = max(0, int(t0 * sr))
        i1 = min(n_samples, int((t0 + dur) * sr))
        phase = 0.0
        for idx in range(i0, i1):
            p = (idx - i0) / max(1, i1 - i0)
            freq = freq0 + (freq1 - freq0) * p
            phase += 2 * math.pi * freq / sr
            env = math.sin(math.pi * p) ** 0.5
            if wave_type == "square":
                s = 1.0 if math.sin(phase) >= 0 else -1.0
                s *= 0.65
            elif wave_type == "saw":
                s = 2.0 * ((phase / (2 * math.pi)) % 1.0) - 1.0
                s *= 0.65
            else:
                s = math.sin(phase)
            buf[idx] += s * amp * env

    # 2. Scene-specific iconic motorsport SFX
    for sc in scene_windows:
        st = sc["start"]
        sd = sc["dur"]
        stype = sc["type"]

        # Transition whoosh
        if st > 0.1:
            add_tone(st - 0.14, 0.28, 180.0, 520.0, 0.22, "saw")

        if stype == "lights_out":
            # 5 red F1 start lights beeps + higher pitch lights-out + engine launch roar
            for b in range(5):
                add_tone(st + 0.15 + b * 0.36, 0.14, 780.0, 780.0, 0.36, "square")
            go_t = st + 0.15 + 5 * 0.36 + 0.12
            add_tone(go_t, 0.26, 1280.0, 1280.0, 0.42, "square")
            # Engine acceleration sweep
            add_tone(go_t + 0.05, 1.35, 130.0, 420.0, 0.28, "saw")

        elif stype == "track_overtake":
            # High-speed pass Doppler sweep at mid-scene
            pass_t = st + sd * 0.45
            add_tone(pass_t - 0.35, 0.7, 360.0, 165.0, 0.28, "saw")
            add_tone(pass_t + 0.15, 0.14, 980.0, 1320.0, 0.25, "sine")

        elif stype == "vsc_drama":
            # Iconic F1 Team Radio double-chirp beep + caution alert
            add_tone(st + 0.20, 0.08, 1750.0, 1750.0, 0.32, "sine")
            add_tone(st + 0.30, 0.10, 1350.0, 1350.0, 0.32, "sine")
            add_tone(st + sd * 0.55, 0.12, 880.0, 660.0, 0.24, "square")

        elif stype == "duel_bars":
            # Clash ding when bars meet
            add_tone(st + 0.85, 0.22, 620.0, 1240.0, 0.30, "sine")

        elif stype == "counter_spotlight":
            # Final chime
            add_tone(st + sd * 0.5, 0.35, 523.25, 1046.5, 0.25, "sine")

    # Normalize & fade
    frames = bytearray()
    for i, val in enumerate(buf):
        t = i / sr
        if t < 0.25:
            val *= t / 0.25
        elif t > duration_s - 0.6:
            val *= max(0.0, (duration_s - t) / 0.6)
        s = max(-32767, min(32767, int(val * 32767 * 0.36)))
        frames.extend(struct.pack("<h", s))

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(frames))


def group_caption_chunks(words: list[dict[str, Any]], max_words: int = 3) -> list[dict[str, Any]]:
    chunks = []
    i = 0
    while i < len(words):
        grp = words[i : i + max_words]
        total_chars = sum(len(w["text"]) for w in grp)
        if total_chars > 17 and len(grp) > 2:
            grp = grp[:2]
        chunks.append({
            "words": grp,
            "start": grp[0]["start"],
            "end": grp[-1]["end"],
        })
        i += len(grp)
    for idx in range(len(chunks) - 1):
        gap = chunks[idx + 1]["start"] - chunks[idx]["end"]
        if 0 < gap < 0.45:
            chunks[idx]["end"] = chunks[idx + 1]["start"]
    return chunks


# ==============================================================================
# PROCEDURAL GRAPHICS PRIMITIVES (CARBON BG, STICKMAN F1, TOP-DOWN F1 CAR, SFX)
# ==============================================================================

def build_dark_telemetry_bg() -> Image.Image:
    """Crisp dark racing pit-wall / tactical board background with subtle grid & glow."""
    img = Image.new("RGB", (W, H), (10, 12, 18))
    d = ImageDraw.Draw(img)

    # Subtle radial vertical gradient feel
    for y in range(0, H, 6):
        dist = abs(y - H * 0.42) / (H * 0.65)
        r = int(16 - 8 * min(1.0, dist))
        g = int(20 - 10 * min(1.0, dist))
        b = int(32 - 16 * min(1.0, dist))
        d.rectangle([0, y, W, y + 6], fill=(r, g, b))

    # Crisp tactical telemetry grid
    for x in range(0, W, 60):
        d.line([(x, 0), (x, H)], fill=(26, 32, 46), width=1)
    for y in range(0, H, 60):
        d.line([(0, y), (W, y)], fill=(26, 32, 46), width=1)

    # Corner racing kerbs accent strips (top & bottom subtle diagonal)
    for i in range(0, W, 90):
        c = (225, 6, 0) if (i // 90) % 2 == 0 else (38, 44, 58)
        d.polygon([(i, H - 18), (i + 70, H - 18), (i + 50, H), (i - 20, H)], fill=c)

    return img


def draw_f1_helmet(
    d: ImageDraw.ImageDraw,
    cx: float,
    cy: float,
    r: float,
    helmet_rgb: tuple[int, int, int],
    stripe_rgb: tuple[int, int, int] = (255, 255, 255),
    facing: int = 1,
    tilt: float = 0.0,
) -> None:
    """Iconic stylized F1 racing helmet (100% original Boost F1 Stickman)."""
    # Outer helmet shell + thick white/dark outline for comic punch
    d.ellipse([cx - r - 4, cy - r - 4, cx + r + 4, cy + r + 4], fill=(245, 248, 255))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=helmet_rgb, outline=(12, 14, 20), width=4)

    # Top racing stripe
    d.arc([cx - r * 0.85, cy - r * 0.85, cx + r * 0.85, cy + r * 0.85], start=210, end=330, fill=stripe_rgb, width=max(4, int(r * 0.16)))

    # Dark aerodynamic visor
    vx0 = cx - r * 0.15 if facing >= 0 else cx - r * 0.92
    vx1 = cx + r * 0.92 if facing >= 0 else cx + r * 0.15
    vy0 = cy - r * 0.32 + tilt * 6
    vy1 = cy + r * 0.24 + tilt * 6
    d.rounded_rectangle([vx0, vy0, vx1, vy1], radius=int(r * 0.2), fill=(15, 22, 34), outline=(230, 240, 255), width=3)

    # Visor neon sheen highlight
    sx0 = vx0 + (vx1 - vx0) * 0.22
    sx1 = vx0 + (vx1 - vx0) * 0.72
    d.line([(sx0, vy0 + 8), (sx1, vy0 + 8)], fill=(120, 235, 255), width=max(3, int(r * 0.1)))

    # Chin guard vent
    cy_vent = cy + r * 0.52
    d.line([(cx + facing * r * 0.2, cy_vent), (cx + facing * r * 0.65, cy_vent)], fill=(20, 24, 34), width=4)


def draw_stickman_f1(
    d: ImageDraw.ImageDraw,
    x: float,
    y: float,
    scale: float,
    t: float,
    pose: str = "talk",
    helmet_rgb: tuple[int, int, int] = (225, 6, 0),
    facing: int = 1,
) -> None:
    """
    Expressive animated Boost F1 Stickman!
    Poses: 'talk', 'cheer', 'point_up', 'shock', 'push_right', 'push_left', 'wave', 'point_down'
    """
    bob = math.sin(t * 10.0) * 6.0 * scale
    wiggle = math.sin(t * 14.0) * 14.0 * scale

    head_r = 44 * scale
    neck_y = y - 165 * scale + bob
    hip_y = y - 62 * scale + bob * 0.5
    head_cy = neck_y - head_r * 0.92

    lw = max(8, int(13 * scale))
    outline_w = lw + 8
    body_col = (248, 250, 255)
    stroke_col = (12, 14, 22)

    def limb(p1: tuple[float, float], p2: tuple[float, float]) -> None:
        d.line([p1, p2], fill=stroke_col, width=outline_w)
        d.line([p1, p2], fill=body_col, width=lw)

    # Legs (bouncy stance)
    l_foot = (x - 36 * scale, y)
    r_foot = (x + 36 * scale, y)
    if pose in ("push_right", "push_left"):
        dir_x = 1 if pose == "push_right" else -1
        l_foot = (x - 52 * scale * dir_x, y)
        r_foot = (x + 28 * scale * dir_x, y)
    limb((x, hip_y), l_foot)
    limb((x, hip_y), r_foot)

    # Torso
    lean = 0.0
    if pose == "push_right":
        lean = 26 * scale
    elif pose == "push_left":
        lean = -26 * scale
    elif pose == "shock":
        lean = -10 * scale * math.sin(t * 24.0)
    shoulder = (x + lean, neck_y + 14 * scale)
    limb((x, hip_y), shoulder)

    # Arms per animated pose
    sx, sy = shoulder
    if pose == "cheer":
        la = (sx - 68 * scale, sy - 65 * scale + wiggle)
        ra = (sx + 68 * scale, sy - 75 * scale - wiggle)
        limb(shoulder, la)
        limb(shoulder, ra)
        # Mini checkered racing flag in right hand!
        fx, fy = ra
        d.line([(fx, fy), (fx + 18 * scale, fy - 75 * scale)], fill=(230, 235, 245), width=max(4, int(5 * scale)))
        wave_dx = math.sin(t * 16.0) * 10 * scale
        for row in range(3):
            for col in range(4):
                fc = (255, 255, 255) if (row + col) % 2 == 0 else (20, 22, 30)
                bx = fx + 18 * scale + col * 15 * scale
                by = fy - 75 * scale + row * 14 * scale + (wave_dx * col / 3.0)
                d.rectangle([bx, by, bx + 15 * scale, by + 14 * scale], fill=fc)

    elif pose == "shock":
        la = (sx - 62 * scale, sy - 78 * scale + abs(wiggle))
        ra = (sx + 62 * scale, sy - 78 * scale + abs(wiggle))
        limb(shoulder, la)
        limb(shoulder, ra)
        # Shock lines around helmet!
        for ang in (-140, -110, -70, -40):
            rad = math.radians(ang)
            p1 = (sx + math.cos(rad) * (head_r + 16 * scale), head_cy + math.sin(rad) * (head_r + 16 * scale))
            p2 = (sx + math.cos(rad) * (head_r + 42 * scale), head_cy + math.sin(rad) * (head_r + 42 * scale))
            d.line([p1, p2], fill=(255, 215, 0), width=max(4, int(5 * scale)))

    elif pose == "point_up":
        la = (sx - 50 * scale, sy + 42 * scale)
        ra = (sx + 78 * scale * facing, sy - 62 * scale + wiggle * 0.5)
        limb(shoulder, la)
        limb(shoulder, ra)

    elif pose == "point_down":
        la = (sx - 52 * scale, sy + 55 * scale + wiggle * 0.4)
        ra = (sx + 52 * scale, sy + 55 * scale - wiggle * 0.4)
        limb(shoulder, la)
        limb(shoulder, ra)

    elif pose == "push_right":
        la = (sx + 68 * scale, sy - 10 * scale + wiggle * 0.3)
        ra = (sx + 74 * scale, sy + 18 * scale - wiggle * 0.3)
        limb(shoulder, la)
        limb(shoulder, ra)

    elif pose == "push_left":
        la = (sx - 68 * scale, sy - 10 * scale + wiggle * 0.3)
        ra = (sx - 74 * scale, sy + 18 * scale - wiggle * 0.3)
        limb(shoulder, la)
        limb(shoulder, ra)

    elif pose == "wave":
        la = (sx - 46 * scale, sy + 44 * scale)
        ra = (sx + 68 * scale, sy - 66 * scale + math.sin(t * 18.0) * 18 * scale)
        limb(shoulder, la)
        limb(shoulder, ra)

    else:  # 'talk'
        la = (sx - 58 * scale, sy + 24 * scale + wiggle * 0.6)
        ra = (sx + 68 * scale * facing, sy - 12 * scale - wiggle * 0.8)
        limb(shoulder, la)
        limb(shoulder, ra)

    # Helmet on top!
    draw_f1_helmet(d, sx, head_cy, head_r, helmet_rgb=helmet_rgb, facing=facing, tilt=math.sin(t * 8.0) * 0.4)


def draw_topdown_f1_car(
    canvas: Image.Image,
    cx: float,
    cy: float,
    angle_deg: float,
    primary_rgb: tuple[int, int, int],
    accent_rgb: tuple[int, int, int],
    scale: float = 1.0,
    sparks: bool = False,
    t: float = 0.0,
) -> None:
    """Crisp, unmistakable top-down F1 race car sprite rotated cleanly to track tangent!"""
    cw, ch = int(220 * scale), int(110 * scale)
    sprite = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(sprite)
    mx, my = cw // 2, ch // 2

    def rbox(x0, y0, x1, y1, fill, rad=6, outline=None, ow=2):
        d.rounded_rectangle([mx + x0 * scale, my + y0 * scale, mx + x1 * scale, my + y1 * scale], radius=max(2, int(rad * scale)), fill=fill, outline=outline, width=ow)

    # Soft shadow under car
    rbox(-74, -36, 86, 40, (0, 0, 0, 115), rad=14)

    # 4 wide racing slick tires (rear + front)
    for tx0, ty0, tx1, ty1 in [
        (-68, -42, -32, -22), (-68, 22, -32, 42),
        (28, -40, 62, -22), (28, 22, 62, 40),
    ]:
        rbox(tx0, ty0, tx1, ty1, (22, 24, 30, 255), rad=6, outline=(80, 86, 100, 255), ow=2)

    # Floor & diffuser
    rbox(-64, -24, 40, 24, (28, 30, 38, 255), rad=6)

    # Rear wing
    rbox(-82, -30, -64, 30, (*primary_rgb, 255), rad=4, outline=(255, 255, 255, 190), ow=2)

    # Main sculpted sidepods & engine cover
    rbox(-62, -22, 24, 22, (*primary_rgb, 255), rad=12, outline=(255, 255, 255, 220), ow=2)
    # Accent aero stripe
    rbox(-48, -14, 18, 14, (*accent_rgb, 235), rad=8)

    # Narrow nosecone pointing right (+X)
    pts = [
        (mx + 14 * scale, my - 13 * scale),
        (mx + 82 * scale, my - 6 * scale),
        (mx + 82 * scale, my + 6 * scale),
        (mx + 14 * scale, my + 13 * scale),
    ]
    d.polygon(pts, fill=(*primary_rgb, 255), outline=(255, 255, 255, 220))

    # Front wing
    rbox(68, -38, 86, 38, (*accent_rgb, 255), rad=4, outline=(255, 255, 255, 220), ow=2)

    # Cockpit & Halo + driver helmet
    rbox(-18, -10, 14, 10, (14, 16, 22, 255), rad=8)
    d.ellipse([mx - 10 * scale, my - 8 * scale, mx + 6 * scale, my + 8 * scale], fill=(255, 255, 255, 255))
    # Glowing red rear rain-light
    rbox(-85, -4, -80, 4, (255, 24, 24, 255), rad=2)

    # Sparks behind rear floor
    if sparks:
        rng = random.Random(int(t * 24) + int(cx))
        for _ in range(10):
            sx = mx - (76 + rng.uniform(0, 34)) * scale
            sy = my + rng.uniform(-22, 22) * scale
            sl = rng.uniform(8, 22) * scale
            d.line([(sx, sy), (sx - sl, sy + rng.uniform(-5, 5) * scale)], fill=(255, rng.randint(185, 245), 60, 240), width=max(2, int(3 * scale)))

    rotated = sprite.rotate(-angle_deg, resample=Image.Resampling.BILINEAR, expand=True)
    rw, rh = rotated.size
    canvas.alpha_composite(rotated, (int(cx - rw / 2), int(cy - rh / 2)))


def sample_polyline(points: list[tuple[float, float]], u: float) -> tuple[float, float, float]:
    """Return (x, y, angle_deg) along a piecewise polyline for u in [0, 1]."""
    u = clamp(u, 0.0, 0.9999)
    segs = []
    total = 0.0
    for i in range(len(points) - 1):
        dx = points[i + 1][0] - points[i][0]
        dy = points[i + 1][1] - points[i][1]
        length = math.hypot(dx, dy)
        segs.append((points[i], points[i + 1], length, math.degrees(math.atan2(dy, dx))))
        total += length
    target = u * total
    acc = 0.0
    for p0, p1, length, ang in segs:
        if acc + length >= target:
            local = (target - acc) / max(length, 1e-6)
            return (p0[0] + (p1[0] - p0[0]) * local, p0[1] + (p1[1] - p0[1]) * local, ang)
        acc += length
    p0, p1, _, ang = segs[-1]
    return (p1[0], p1[1], ang)


def draw_brand_chrome(
    canvas: Image.Image,
    badge_text: str,
    accent_rgb: tuple[int, int, int],
    global_p: float,
    fonts: dict[str, ImageFont.FreeTypeFont],
) -> None:
    d = ImageDraw.Draw(canvas)
    # Top progress bar
    d.rectangle([0, 0, W, 12], fill=(255, 255, 255, 30))
    d.rectangle([0, 0, int(W * global_p), 12], fill=(225, 6, 0, 255))

    # BOOST F1 lockup
    x0, y0 = 54, 68
    d.rectangle([x0 - 14, y0 + 2, x0 - 6, y0 + 50], fill=(225, 6, 0, 255))
    d.text((x0 + 4, y0), "BOOST", font=fonts["brand"], fill=(255, 255, 255, 255))
    bw = d.textbbox((x0 + 4, y0), "BOOST", font=fonts["brand"])[2]
    d.text((bw + 8, y0), "F1", font=fonts["brand"], fill=(225, 6, 0, 255))

    # Right live badge
    if badge_text:
        tag = badge_text.upper()
        tb = d.textbbox((0, 0), tag, font=fonts["meta"])
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        rx1 = W - 54
        rx0 = rx1 - tw - 40
        ry0 = 72
        ry1 = ry0 + th + 20
        d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=8, fill=(14, 16, 24, 225), outline=(*accent_rgb, 240), width=3)
        d.text((rx0 + 20, ry0 + 8), tag, font=fonts["meta"], fill=(255, 255, 255, 255))


def draw_captions(
    canvas: Image.Image,
    chunks: list[dict[str, Any]],
    t: float,
    accent_rgb: tuple[int, int, int],
    fonts: dict[str, ImageFont.FreeTypeFont],
) -> None:
    active = None
    for ch in chunks:
        if ch["start"] <= t <= ch["end"]:
            active = ch
            break
    if not active:
        return

    d = ImageDraw.Draw(canvas)
    font = fonts["caption"]
    space_w = 22
    items = [(w["text"].upper(), w["start"] <= t <= w["end"] + 0.08) for w in active["words"]]

    widths = [d.textbbox((0, 0), txt, font=font)[2] - d.textbbox((0, 0), txt, font=font)[0] for txt, _ in items]
    total_w = sum(widths) + space_w * (len(items) - 1)
    x = (W - total_w) // 2
    y = 1480

    for (txt, is_now), ww in zip(items, widths):
        color = (*accent_rgb, 255) if is_now else (255, 255, 255, 255)
        y_off = -10 if is_now else 0
        d.text((x + 5, y + y_off + 7), txt, font=font, fill=(0, 0, 0, 220))
        d.text((x, y + y_off), txt, font=font, fill=color, stroke_width=8, stroke_fill=(8, 10, 16, 255))
        x += ww + space_w


# ==============================================================================
# ANIMATED ACTION SCENES
# ==============================================================================

def render_scene_lights_out(canvas: Image.Image, sc: dict[str, Any], sp: float, t: float, accent_rgb: tuple[int, int, int], fonts: dict) -> None:
    d = ImageDraw.Draw(canvas)
    local_t = sp * sc["dur"]

    # 1. F1 Gantry + 5 Start Lights!
    d.rounded_rectangle([110, 220, W - 110, 390], radius=22, fill=(18, 20, 28, 245), outline=(70, 78, 96, 255), width=4)
    lit_count = min(5, int(max(0.0, local_t - 0.15) / 0.36) + 1) if local_t >= 0.15 else 0
    lights_out = local_t >= (0.15 + 5 * 0.36 + 0.12)

    for idx in range(5):
        lx = 200 + idx * 170
        ly = 305
        is_on = (not lights_out) and (idx < lit_count)
        if is_on:
            # Red glow halo
            d.ellipse([lx - 58, ly - 58, lx + 58, ly + 58], fill=(225, 6, 0, 75))
            d.ellipse([lx - 42, ly - 42, lx + 42, ly + 42], fill=(255, 24, 24, 255), outline=(255, 160, 160, 255), width=4)
        else:
            d.ellipse([lx - 42, ly - 42, lx + 42, ly + 42], fill=(34, 38, 48, 255), outline=(65, 72, 88, 255), width=3)

    # Big status banner
    status_txt = sc.get("goTitle", "¡LARGADA EN ABU DABI!") if lights_out else sc.get("readyTitle", "SEMÁFOROS EN ROJO...")
    sb = d.textbbox((0, 0), status_txt, font=fonts["scene_title"])
    d.text(((W - (sb[2] - sb[0])) // 2, 425), status_txt, font=fonts["scene_title"], fill=(*accent_rgb, 255) if lights_out else (255, 70, 70, 255), stroke_width=4, stroke_fill=(0, 0, 0, 220))

    # 2. Starting Grid Asphalt Strip
    d.rectangle([0, 560, W, 1020], fill=(24, 28, 36, 255))
    d.line([(0, 560), (W, 560)], fill=(255, 255, 255, 200), width=6)
    d.line([(0, 1020), (W, 1020)], fill=(255, 255, 255, 200), width=6)
    # Dashed center line & grid boxes
    scroll_x = int(max(0.0, local_t - 2.0) * 950) if lights_out else 0
    for gx in range(-120, W + 240, 140):
        xx = gx - (scroll_x % 140)
        d.rectangle([xx, 784, xx + 70, 796], fill=(255, 255, 255, 120))

    # Cars launching!
    car1_rgb = hex_to_rgb(sc.get("car1Color", "#00D2BE"))
    car2_rgb = hex_to_rgb(sc.get("car2Color", "#1D4ED8"))
    launch_p = ease_out((local_t - 2.05) / max(0.8, sc["dur"] - 2.05)) if lights_out else 0.0
    jitter = math.sin(t * 45.0) * 3.0 if not lights_out else 0.0

    # Car 2 (Pole — Red Bull slower launch) vs Car 1 (Mercedes rocket launch!)
    c2_x = 340 + launch_p * 330 + jitter
    c1_x = 240 + launch_p * 620 + jitter

    # Speed lines on launch
    if lights_out:
        for i in range(12):
            ly = 590 + (i * 35) % 390
            lx = (W - int((local_t * 1400 + i * 210) % (W + 300)))
            d.line([(lx, ly), (lx + 140, ly)], fill=(255, 255, 255, 95), width=4)

    draw_topdown_f1_car(canvas, c2_x, 680, 0.0, car2_rgb, (252, 215, 0), scale=1.25, sparks=lights_out, t=t)
    draw_topdown_f1_car(canvas, c1_x, 890, 0.0, (195, 205, 218), car1_rgb, scale=1.25, sparks=lights_out, t=t)

    # Labels above cars
    d.text((c2_x - 85, 585), sc.get("car2Label", "HADJAR · POLE"), font=fonts["mini"], fill=(252, 215, 0, 255))
    d.text((c1_x - 95, 965), sc.get("car1Label", "ANTONELLI · P1!"), font=fonts["mini"], fill=(*car1_rgb, 255))

    # 3. Stickman Narrator cheering below!
    draw_stickman_f1(d, 220, 1370, scale=1.15, t=t, pose="cheer" if lights_out else "talk", helmet_rgb=(225, 6, 0), facing=1)

    # Speech bubble
    bubble = sc.get("bubble", "¡SE APAGAN LOS SEMÁFOROS!") if lights_out else "¡ARRANCA EL FINAL!"
    d.rounded_rectangle([360, 1135, 1010, 1265], radius=24, fill=(250, 252, 255, 248), outline=(225, 6, 0, 255), width=5)
    d.polygon([(360, 1210), (315, 1235), (360, 1245)], fill=(250, 252, 255, 248))
    d.text((395, 1175), bubble, font=fonts["bubble"], fill=(14, 16, 24, 255))


def render_scene_track_overtake(canvas: Image.Image, sc: dict[str, Any], sp: float, t: float, accent_rgb: tuple[int, int, int], fonts: dict) -> None:
    d = ImageDraw.Draw(canvas)

    # Header callout
    title = sc.get("title", "ADELANTAMIENTO EN CURVA 1")
    tb = d.textbbox((0, 0), title, font=fonts["scene_title"])
    d.text(((W - (tb[2] - tb[0])) // 2, 200), title, font=fonts["scene_title"], fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 220))

    # Sweeping Turn 1–3 circuit track (Yas Marina style S-bend)
    track_pts = [
        (140.0, 1080.0),
        (170.0, 740.0),
        (240.0, 520.0),
        (430.0, 420.0),
        (680.0, 450.0),
        (850.0, 580.0),
        (880.0, 820.0),
        (760.0, 1020.0),
    ]
    # Outer neon glow + asphalt ribbon + racing kerbs
    d.line(track_pts, fill=(*accent_rgb, 65), width=155, joint="curve")
    d.line(track_pts, fill=(32, 36, 48, 255), width=128, joint="curve")
    d.line(track_pts, fill=(225, 6, 0, 210), width=132, joint="curve")
    d.line(track_pts, fill=(26, 30, 40, 255), width=116, joint="curve")
    d.line(track_pts, fill=(255, 255, 255, 70), width=4, joint="curve")

    # Turn 1 apex marker
    d.rounded_rectangle([290, 315, 510, 372], radius=10, fill=(225, 6, 0, 235))
    d.text((318, 326), "CURVA 1 · YAS", font=fonts["mini"], fill=(255, 255, 255, 255))

    # Animated cars racing & overtaking at u ~ 0.45!
    p = ease_in_out(sp)
    u_defender = 0.14 + p * 0.68
    u_attacker = 0.06 + p * 0.84  # Overtakes cleanly around Turn 1 apex!

    # Telemetry trail lines behind cars
    car1_rgb = hex_to_rgb(sc.get("car1Color", "#00D2BE"))
    car2_rgb = hex_to_rgb(sc.get("car2Color", "#1D4ED8"))
    trail1 = [sample_polyline(track_pts, max(0.0, u_attacker - k * 0.02))[:2] for k in range(10)]
    trail2 = [sample_polyline(track_pts, max(0.0, u_defender - k * 0.02))[:2] for k in range(10)]
    d.line(trail2, fill=(*car2_rgb, 180), width=12)
    d.line(trail1, fill=(*car1_rgb, 210), width=14)

    x2, y2, a2 = sample_polyline(track_pts, u_defender)
    x1, y1, a1 = sample_polyline(track_pts, u_attacker)
    # Offset laterally during overtake so they run side-by-side cleanly!
    rad1 = math.radians(a1 + 90)
    rad2 = math.radians(a2 - 90)
    sep = 28.0 * math.sin(math.pi * sp)
    x1 += math.cos(rad1) * sep
    y1 += math.sin(rad1) * sep
    x2 += math.cos(rad2) * sep
    y2 += math.sin(rad2) * sep

    draw_topdown_f1_car(canvas, x2, y2, a2, car2_rgb, (252, 215, 0), scale=0.95, sparks=False, t=t)
    draw_topdown_f1_car(canvas, x1, y1, a1, (195, 205, 218), car1_rgb, scale=0.95, sparks=True, t=t)

    # Burst badge right when attacker passes defender!
    if sp > 0.45:
        pop = ease_out((sp - 0.45) / 0.25)
        bx, by = 460, 660 - int(pop * 25)
        d.rounded_rectangle([bx - 165, by - 42, bx + 165, by + 42], radius=16, fill=(*car1_rgb, int(245 * pop)), outline=(255, 255, 255, int(255 * pop)), width=4)
        bt = sc.get("overtakeTag", "¡NUEVO LÍDER P1!")
        bb = d.textbbox((0, 0), bt, font=fonts["bubble"])
        d.text((bx - (bb[2] - bb[0]) // 2, by - 22), bt, font=fonts["bubble"], fill=(10, 12, 18, int(255 * pop)))

    # Stickman pointing at the action!
    draw_stickman_f1(d, 230, 1380, scale=1.1, t=t, pose="point_up", helmet_rgb=(225, 6, 0), facing=1)
    d.rounded_rectangle([380, 1170, 990, 1300], radius=22, fill=(16, 20, 30, 235), outline=(*car1_rgb, 240), width=4)
    d.text((415, 1192), sc.get("statTop", "ANTONELLI → P1"), font=fonts["bubble"], fill=(*car1_rgb, 255))
    d.text((415, 1244), sc.get("statSub", "LE ROBA EL LIDERATO A HADJAR"), font=fonts["mini"], fill=(230, 235, 245, 255))


def render_scene_vsc_drama(canvas: Image.Image, sc: dict[str, Any], sp: float, t: float, accent_rgb: tuple[int, int, int], fonts: dict) -> None:
    d = ImageDraw.Draw(canvas)

    # 1. Flashing F1 Yellow/Black VSC Banner
    flash_on = int(t * 5) % 2 == 0
    bg_bar = (250, 204, 21, 255) if flash_on else (24, 24, 28, 255)
    fg_bar = (12, 14, 18, 255) if flash_on else (250, 204, 21, 255)
    d.rounded_rectangle([70, 200, W - 70, 350], radius=18, fill=bg_bar, outline=(250, 204, 21, 255), width=6)
    vt = sc.get("bannerTitle", "VIRTUAL SAFETY CAR · VUELTA 2")
    vb = d.textbbox((0, 0), vt, font=fonts["scene_title"])
    d.text(((W - (vb[2] - vb[0])) // 2, 244), vt, font=fonts["scene_title"], fill=fg_bar)

    # 2. Stopped smoking car on track shoulder
    d.rectangle([0, 460, W, 860], fill=(24, 28, 36, 255))
    d.rectangle([0, 740, W, 860], fill=(20, 56, 36, 255))  # Trackside grass
    d.line([(0, 740), (W, 740)], fill=(255, 255, 255, 210), width=6)

    # Car pulled off to shoulder
    car_x = 640
    car_y = 755
    draw_topdown_f1_car(canvas, car_x, car_y, 16.0, (235, 242, 250), (37, 99, 235), scale=1.25, sparks=False, t=t)

    # Rising animated smoke puffs!
    for k in range(7):
        puff_p = (t * 0.9 + k * 0.16) % 1.0
        px = car_x - 30 + math.sin(t * 3 + k) * 28
        py = car_y - 35 - puff_p * 230
        pr = 20 + puff_p * 46
        alpha = int(180 * (1.0 - puff_p))
        d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(200, 210, 225, alpha))

    # Alert triangle
    d.polygon([(car_x + 150, 520), (car_x + 95, 620), (car_x + 205, 620)], fill=(250, 204, 21, 255), outline=(0, 0, 0, 255))
    d.text((car_x + 140, 548), "!", font=fonts["scene_title"], fill=(12, 14, 18, 255))
    d.text((90, 520), sc.get("incidentLabel", "LINDBLAD DETENIDO"), font=fonts["bubble"], fill=(250, 204, 21, 255))
    d.text((90, 578), sc.get("incidentSub", "ESTRATEGIAS AL LÍMITE"), font=fonts["mini"], fill=(235, 240, 250, 255))

    # 3. Animated F1 Team Radio Box (iconic graphic!)
    rx0, ry0, rx1, ry1 = 410, 960, 1020, 1280
    d.rounded_rectangle([rx0, ry0, rx1, ry1], radius=20, fill=(14, 18, 28, 242), outline=(250, 204, 21, 235), width=4)
    d.rectangle([rx0, ry0, rx0 + 14, ry1], fill=(250, 204, 21, 255))
    d.text((rx0 + 38, ry0 + 24), sc.get("radioHeader", "TEAM RADIO · BOXES"), font=fonts["mini"], fill=(250, 204, 21, 255))
    d.text((rx0 + 38, ry0 + 68), sc.get("radioQuote", '"¡VSC! REVISEN TEMPERATURAS"'), font=fonts["bubble"], fill=(255, 255, 255, 255))

    # Live dancing audio equalizer bars!
    bar_x0 = rx0 + 42
    bar_y_mid = ry0 + 215
    for b in range(26):
        amp = 14 + int(48 * abs(math.sin(t * 14.0 + b * 0.65) * math.cos(t * 5.0 + b * 0.25)))
        bx = bar_x0 + b * 20
        d.rounded_rectangle([bx, bar_y_mid - amp, bx + 11, bar_y_mid + amp], radius=4, fill=(250, 204, 21, 240))

    # 4. Shocked Stickman!
    draw_stickman_f1(d, 210, 1360, scale=1.18, t=t, pose="shock", helmet_rgb=(225, 6, 0), facing=1)


def render_scene_duel_bars(canvas: Image.Image, sc: dict[str, Any], sp: float, t: float, accent_rgb: tuple[int, int, int], fonts: dict) -> None:
    d = ImageDraw.Draw(canvas)
    anim = ease_out(min(1.0, sp * 1.8))

    # Header
    title = sc.get("title", "456 A 456 · TODO O NADA")
    tb = d.textbbox((0, 0), title, font=fonts["scene_title"])
    d.text(((W - (tb[2] - tb[0])) // 2, 205), title, font=fonts["scene_title"], fill=(255, 255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 220))

    sub = sc.get("subtitle", "CONSTRUCTORES · MILLONES EN JUEGO POR EL P3")
    sb = d.textbbox((0, 0), sub, font=fonts["mini"])
    d.text(((W - (sb[2] - sb[0])) // 2, 285), sub, font=fonts["mini"], fill=(*accent_rgb, 255))

    # Scoreboard clash panel
    left_rgb = hex_to_rgb(sc.get("leftColor", "#2563EB"))
    right_rgb = hex_to_rgb(sc.get("rightColor", "#FF6B00"))
    left_val = int(sc.get("leftVal", 456) * anim)
    right_val = int(sc.get("rightVal", 456) * anim)

    # Big score numbers
    d.text((110, 410), sc.get("leftTeam", "RED BULL"), font=fonts["bubble"], fill=(*left_rgb, 255))
    d.text((110, 470), f"{left_val}", font=fonts["stat_big"], fill=(255, 255, 255, 255))

    rt = sc.get("rightTeam", "MCLAREN")
    rb = d.textbbox((0, 0), rt, font=fonts["bubble"])
    d.text((W - 110 - (rb[2] - rb[0]), 410), rt, font=fonts["bubble"], fill=(*right_rgb, 255))
    rvb = d.textbbox((0, 0), f"{right_val}", font=fonts["stat_big"])
    d.text((W - 110 - (rvb[2] - rvb[0]), 470), f"{right_val}", font=fonts["stat_big"], fill=(255, 255, 255, 255))

    # Center VS badge pulsing
    pulse = 1.0 + 0.08 * math.sin(t * 14.0)
    vr = int(52 * pulse)
    d.ellipse([W // 2 - vr, 505 - vr, W // 2 + vr, 505 + vr], fill=(225, 6, 0, 255), outline=(255, 255, 255, 255), width=5)
    d.text((W // 2 - 30, 476), "VS", font=fonts["bubble"], fill=(255, 255, 255, 255))

    # Head-to-head colliding bars!
    bar_y0, bar_y1 = 700, 785
    bar_half = 440
    l_len = int(bar_half * anim)
    r_len = int(bar_half * anim)
    d.rounded_rectangle([90, bar_y0, W - 90, bar_y1], radius=16, fill=(22, 26, 36, 240), outline=(70, 78, 96, 255), width=3)
    if l_len > 10:
        d.rounded_rectangle([94, bar_y0 + 4, 94 + l_len, bar_y1 - 4], radius=12, fill=(*left_rgb, 255))
    if r_len > 10:
        d.rounded_rectangle([W - 94 - r_len, bar_y0 + 4, W - 94, bar_y1 - 4], radius=12, fill=(*right_rgb, 255))

    # Electric impact sparks at center when bars collide!
    if anim > 0.85:
        rng = random.Random(int(t * 24))
        for _ in range(18):
            ang = rng.uniform(0, 2 * math.pi)
            dist = rng.uniform(20, 120)
            sx = W // 2 + math.cos(ang) * dist
            sy = (bar_y0 + bar_y1) // 2 + math.sin(ang) * dist
            d.line([(W // 2, (bar_y0 + bar_y1) // 2), (sx, sy)], fill=(255, rng.randint(200, 255), 80, 240), width=4)

    # TWO RIVAL STICKMEN PUSHING AGAINST THE CENTER!!
    push_offset = int(anim * 135)
    draw_stickman_f1(d, 210 + push_offset, 1280, scale=1.18, t=t, pose="push_right", helmet_rgb=left_rgb, facing=1)
    draw_stickman_f1(d, W - 210 - push_offset, 1280, scale=1.18, t=t, pose="push_left", helmet_rgb=right_rgb, facing=-1)

    # Floating "$$$" prize-money pill cleanly above the Stickmen
    py = 835 + int(math.sin(t * 8.0) * 12)
    d.rounded_rectangle([W // 2 - 215, py, W // 2 + 215, py + 76], radius=14, fill=(16, 20, 28, 240), outline=(250, 204, 21, 255), width=4)
    mt = "$$$ MILLONES EN JUEGO"
    mb = d.textbbox((0, 0), mt, font=fonts["mini"])
    d.text((W // 2 - (mb[2] - mb[0]) // 2, py + 20), mt, font=fonts["mini"], fill=(250, 204, 21, 255))


def render_scene_counter_spotlight(canvas: Image.Image, sc: dict[str, Any], sp: float, t: float, accent_rgb: tuple[int, int, int], fonts: dict) -> None:
    gold = (234, 179, 8)

    # Translucent warm spotlight cone properly alpha-composited!
    beam = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(beam)
    bd.polygon([(W // 2 - 140, 120), (W // 2 + 140, 120), (W - 60, 1400), (60, 1400)], fill=(234, 179, 8, 34))
    canvas.alpha_composite(beam)
    d = ImageDraw.Draw(canvas)

    # Top title
    title = sc.get("title", "FIN DE UNA ERA EN RED BULL")
    tb = d.textbbox((0, 0), title, font=fonts["scene_title"])
    d.text(((W - (tb[2] - tb[0])) // 2, 210), title, font=fonts["scene_title"], fill=(*gold, 255), stroke_width=4, stroke_fill=(0, 0, 0, 220))

    # Giant rolling counter (1 -> 228!)
    target_num = int(sc.get("number", 228))
    cur_num = max(1, int(target_num * ease_out(min(1.0, sp * 1.45))))
    num_str = str(cur_num)
    nb = d.textbbox((0, 0), num_str, font=fonts["giant_num"])
    d.text(((W - (nb[2] - nb[0])) // 2, 340), num_str, font=fonts["giant_num"], fill=(255, 255, 255, 255), stroke_width=8, stroke_fill=(*gold, 255))

    sub = sc.get("numberLabel", "CARRERAS JUNTOS · 4 TÍTULOS MUNDIALES")
    sb = d.textbbox((0, 0), sub, font=fonts["bubble"])
    d.rounded_rectangle([(W - (sb[2] - sb[0])) // 2 - 30, 650, (W + (sb[2] - sb[0])) // 2 + 30, 725], radius=12, fill=(16, 18, 26, 235), outline=(*gold, 240), width=3)
    d.text(((W - (sb[2] - sb[0])) // 2, 668), sub, font=fonts["bubble"], fill=(*gold, 255))

    # Departing top-down car gliding across lower track strip
    car_x = 180 + ease_in_out(sp) * 720
    draw_topdown_f1_car(canvas, car_x, 910, 0.0, (24, 42, 96), gold, scale=1.3, sparks=True, t=t)

    # Waving Stickman goodbye!
    draw_stickman_f1(d, 260, 1340, scale=1.2, t=t, pose="wave", helmet_rgb=(24, 42, 96), facing=1)
    d.rounded_rectangle([410, 1080, 995, 1230], radius=22, fill=(250, 252, 255, 245), outline=(*gold, 255), width=5)
    d.text((445, 1108), sc.get("quoteLine1", '"NO ES SOLO MI INGENIERO,'), font=fonts["mini"], fill=(16, 18, 26, 255))
    d.text((445, 1158), sc.get("quoteLine2", 'ES MI AMIGO." — VERSTAPPEN'), font=fonts["mini"], fill=(225, 6, 0, 255))


def render_scene_cta(canvas: Image.Image, sc: dict[str, Any], sp: float, t: float, accent_rgb: tuple[int, int, int], fonts: dict) -> None:
    d = ImageDraw.Draw(canvas)
    anim = ease_out(min(1.0, sp * 2.5))

    # Animated checkered top & bottom bars
    shift = int(t * 120) % 72
    for x in range(-72, W + 72, 36):
        col = (255, 255, 255, 220) if ((x // 36) % 2 == 0) else (20, 22, 30, 220)
        d.rectangle([x + shift, 140, x + shift + 36, 176], fill=col)
        d.rectangle([x - shift, H - 176, x - shift + 36, H - 140], fill=col)

    # Big BOOST F1 lockup
    b1 = d.textbbox((0, 0), "BOOST ", font=fonts["cta_brand"])
    b2 = d.textbbox((0, 0), "F1", font=fonts["cta_brand"])
    tw = (b1[2] - b1[0]) + (b2[2] - b2[0])
    bx = (W - tw) // 2
    by = 360
    d.text((bx, by), "BOOST ", font=fonts["cta_brand"], fill=(255, 255, 255, int(255 * anim)))
    d.text((bx + (b1[2] - b1[0]), by), "F1", font=fonts["cta_brand"], fill=(225, 6, 0, int(255 * anim)))

    # Question
    cy = 540
    for line in sc.get("ctaTitle", "¿QUIÉN GANA\nEN ABU DABI?").upper().split("\n"):
        lb = d.textbbox((0, 0), line, font=fonts["cta_title"])
        d.text(((W - (lb[2] - lb[0])) // 2, cy), line, font=fonts["cta_title"], fill=(255, 255, 255, int(255 * anim)))
        cy += 92

    # Pointing Stickman right in center!
    draw_stickman_f1(d, W // 2, 1210, scale=1.45, t=t, pose="point_down", helmet_rgb=(225, 6, 0), facing=1)

    # Pulsing CTA button
    sub = sc.get("ctaSub", "TE LEO EN LOS COMENTARIOS 👇")
    sb = d.textbbox((0, 0), sub, font=fonts["bubble"])
    sw = sb[2] - sb[0]
    by_btn = 1320 + int(math.sin(t * 10.0) * 8)
    d.rounded_rectangle([(W - sw) // 2 - 40, by_btn, (W + sw) // 2 + 40, by_btn + 92], radius=16, fill=(*accent_rgb, 255), outline=(255, 255, 255, 255), width=4)
    d.text(((W - sw) // 2, by_btn + 22), sub, font=fonts["bubble"], fill=(12, 14, 18, 255))

    ub = d.textbbox((0, 0), "BOOSTF1.COM", font=fonts["meta"])
    d.text(((W - (ub[2] - ub[0])) // 2, 1520), "BOOSTF1.COM", font=fonts["meta"], fill=(200, 208, 224, 240))


# ==============================================================================
# PIPELINE ENTRYPOINTS
# ==============================================================================

def run_tts_only(spec_path: Path, audio_dir: Path) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    audio_dir.mkdir(parents=True, exist_ok=True)
    voice_mp3 = audio_dir / "voice.mp3"
    words_json = audio_dir / "words.json"
    words = asyncio.run(
        synthesize_voice(
            text=spec["narration"],
            voice=spec.get("voice", "es-MX-JorgeNeural"),
            rate=spec.get("rate", "+11%"),
            out_mp3=voice_mp3,
        )
    )
    words_json.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"voice_mp3": str(voice_mp3), "words_json": str(words_json), "word_count": len(words)}, ensure_ascii=False))


def build_stickman_reel(spec_path: Path, audio_dir: Path | None = None) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    accent_rgb = hex_to_rgb(spec.get("accentColor", "#00D2BE"))
    out_mp4 = Path(spec["outputMp4"]).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    fonts = {
        "brand": load_font(["seguibli.ttf", "impact.ttf", "arialbd.ttf"], 50),
        "meta": load_font(["bahnschrift.ttf", "segoeuib.ttf", "arialbd.ttf"], 28),
        "scene_title": load_font(["impact.ttf", "seguibl.ttf", "arialbd.ttf"], 56),
        "bubble": load_font(["seguibl.ttf", "arialbd.ttf"], 36),
        "mini": load_font(["bahnschrift.ttf", "segoeuib.ttf", "arialbd.ttf"], 30),
        "caption": load_font(["impact.ttf", "seguibl.ttf", "arialbd.ttf"], 84),
        "stat_big": load_font(["impact.ttf", "seguibl.ttf"], 122),
        "giant_num": load_font(["impact.ttf", "seguibl.ttf"], 250),
        "cta_brand": load_font(["seguibli.ttf", "impact.ttf"], 96),
        "cta_title": load_font(["impact.ttf", "seguibl.ttf"], 72),
    }

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        bed_wav = tmp / "sfx_bed.wav"

        if audio_dir and (audio_dir / "voice.mp3").exists() and (audio_dir / "words.json").exists():
            voice_mp3 = audio_dir / "voice.mp3"
            words = json.loads((audio_dir / "words.json").read_text(encoding="utf-8"))
        else:
            voice_mp3 = tmp / "voice.mp3"
            words = asyncio.run(
                synthesize_voice(
                    text=spec["narration"],
                    voice=spec.get("voice", "es-MX-JorgeNeural"),
                    rate=spec.get("rate", "+11%"),
                    out_mp3=voice_mp3,
                )
            )

        voice_dur = get_audio_duration(ffmpeg_bin, voice_mp3)
        end_card_dur = float(spec.get("endCardSeconds", 3.0))
        total_dur = voice_dur + end_card_dur
        total_frames = int(math.ceil(total_dur * FPS))

        scenes = spec["scenes"]
        weights = [float(s.get("weight", 1.0)) for s in scenes]
        total_w = sum(weights)
        scene_windows = []
        cursor = 0.0
        for s, w in zip(scenes, weights):
            sdur = voice_dur * (w / total_w)
            scene_windows.append({**s, "start": cursor, "end": cursor + sdur, "dur": sdur})
            cursor += sdur

        synthesize_sfx_bed(total_dur, scene_windows, bed_wav)
        chunks = group_caption_chunks(words, max_words=3)
        base_bg = build_dark_telemetry_bg()

        cmd = [
            ffmpeg_bin,
            "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{W}x{H}",
            "-pix_fmt", "rgb24",
            "-r", str(FPS),
            "-i", "-",
            "-i", str(voice_mp3),
            "-i", str(bed_wav),
            "-filter_complex",
            "[1:a]volume=1.22,apad[v];[2:a]volume=0.55[b];[v][b]amix=inputs=2:duration=shortest:dropout_transition=2,dynaudnorm[aout]",
            "-map", "0:v:0",
            "-map", "[aout]",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", "20",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-movflags", "+faststart",
            "-shortest",
            str(out_mp4),
        ]

        badge = spec.get("badge", "BOOST F1")
        cta_sc = {
            "ctaTitle": spec.get("ctaTitle", "¿QUIÉN GANA\nEN ABU DABI?"),
            "ctaSub": spec.get("ctaSub", "TE LEO EN LOS COMENTARIOS"),
        }

        ffmpeg_log = tmp / "ffmpeg.log"
        with open(ffmpeg_log, "wb") as log_fh:
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log_fh)
            assert proc.stdin is not None

            for f_idx in range(total_frames):
                t = f_idx / FPS
                global_p = min(1.0, t / total_dur)
                frame = base_bg.copy().convert("RGBA")

                if t < voice_dur:
                    sc = scene_windows[-1]
                    for item in scene_windows:
                        if item["start"] <= t < item["end"]:
                            sc = item
                            break
                    sp = (t - sc["start"]) / max(sc["dur"], 0.01)
                    stype = sc["type"]

                    if stype == "lights_out":
                        render_scene_lights_out(frame, sc, sp, t, accent_rgb, fonts)
                    elif stype == "track_overtake":
                        render_scene_track_overtake(frame, sc, sp, t, accent_rgb, fonts)
                    elif stype == "vsc_drama":
                        render_scene_vsc_drama(frame, sc, sp, t, accent_rgb, fonts)
                    elif stype == "duel_bars":
                        render_scene_duel_bars(frame, sc, sp, t, accent_rgb, fonts)
                    elif stype == "counter_spotlight":
                        render_scene_counter_spotlight(frame, sc, sp, t, accent_rgb, fonts)

                    # Subtle cut flash
                    if t - sc["start"] < 0.14 and sc["start"] > 0:
                        fa = int(95 * (1.0 - (t - sc["start"]) / 0.14))
                        frame.alpha_composite(Image.new("RGBA", (W, H), (*accent_rgb, fa)))

                    draw_brand_chrome(frame, badge, accent_rgb, global_p, fonts)
                    draw_captions(frame, chunks, t, accent_rgb, fonts)
                else:
                    ep = (t - voice_dur) / max(end_card_dur, 0.01)
                    render_scene_cta(frame, cta_sc, ep, t, accent_rgb, fonts)
                    draw_brand_chrome(frame, badge, accent_rgb, global_p, fonts)

                proc.stdin.write(frame.convert("RGB").tobytes())

            proc.stdin.close()
            ret = proc.wait()

        if ret != 0:
            stderr_out = ffmpeg_log.read_text(encoding="utf-8", errors="ignore")
            raise RuntimeError(f"FFmpeg failed ({ret}):\n{stderr_out[-1200:]}")

    size_mb = round(out_mp4.stat().st_size / (1024 * 1024), 2)
    print(json.dumps({
        "output_mp4": str(out_mp4),
        "duration_s": round(total_dur, 2),
        "frames": total_frames,
        "words_synced": len(words),
        "size_mb": size_mb,
    }, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Boost F1 Stickman + Animated Track Reel Generator")
    parser.add_argument("--spec", required=True, help="Path to stickman-reel-spec.json")
    parser.add_argument("--tts-only", action="store_true", help="Synthesize voice + word timestamps only")
    parser.add_argument("--audio-dir", help="Directory for voice.mp3 and words.json")
    args = parser.parse_args()
    spec_path = Path(args.spec).resolve()
    audio_dir = Path(args.audio_dir).resolve() if args.audio_dir else None
    if args.tts_only:
        if not audio_dir:
            raise SystemExit("--audio-dir is required with --tts-only")
        run_tts_only(spec_path, audio_dir)
    else:
        build_stickman_reel(spec_path, audio_dir=audio_dir)


if __name__ == "__main__":
    main()
