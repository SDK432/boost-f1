#!/usr/bin/env python3
"""
Boost F1 — Automated Vertical Reel Generator (1080x1920, 30fps, H.264 + AAC)
Zero paid video credits required.
Combines:
- Natural Spanish neural narration (edge-tts) with exact word-level timestamps
- Multi-scene cinematic Ken Burns (zoom/pan) over Boost F1 16:9 cover & 3:4 poster assets
- Animated broadcast-style telemetry / points comparison overlays
- Word-by-word kinetic sports captions (CapCut / ESPN style)
- Subtle synthesized racing sub-bass & transition whoosh audio bed
"""

import argparse
import asyncio
import json
import math
import os
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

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


def ease_in_out(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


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
                    "end": start_s + max(dur_s, 0.12),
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
    return 30.0


def synthesize_audio_bed(duration_s: float, cut_times: list[float], out_wav: Path, sr: int = 22050) -> None:
    """Subtle dark cinematic racing pulse + soft transition whooshes (copyright-free)."""
    n_samples = int(duration_s * sr)
    frames = bytearray()
    beat_hz = 2.0  # 120 BPM subtle pulse

    for i in range(n_samples):
        t = i / sr
        # Deep cinematic drone + rhythmic low pulse
        env = 0.65 + 0.35 * math.sin(2 * math.pi * beat_hz * t)
        sub = math.sin(2 * math.pi * 55.0 * t) * 0.16 * env
        fifth = math.sin(2 * math.pi * 82.41 * t) * 0.08 * (0.5 + 0.5 * math.sin(2 * math.pi * 0.25 * t))
        hi = math.sin(2 * math.pi * 110.0 * t) * 0.03 * env
        val = sub + fifth + hi

        # Soft whoosh accent on scene transitions
        for ct in cut_times:
            dt = t - ct
            if -0.22 <= dt <= 0.28:
                w_env = math.exp(-((dt / 0.11) ** 2))
                sweep = math.sin(2 * math.pi * (140.0 + 220.0 * (dt + 0.22)) * t)
                val += sweep * 0.14 * w_env

        # Fade in/out
        if t < 0.6:
            val *= t / 0.6
        elif t > duration_s - 0.8:
            val *= max(0.0, (duration_s - t) / 0.8)

        sample = max(-32767, min(32767, int(val * 32767 * 0.32)))
        frames.extend(struct.pack("<h", sample))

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
        # Avoid breaking right before very short connectors if possible, or cap line length
        total_chars = sum(len(w["text"]) for w in grp)
        if total_chars > 18 and len(grp) > 2:
            grp = grp[:2]
        chunks.append({
            "words": grp,
            "start": grp[0]["start"],
            "end": grp[-1]["end"],
        })
        i += len(grp)
    # Extend each chunk end smoothly to next chunk start (up to 0.45s gap)
    for idx in range(len(chunks) - 1):
        gap = chunks[idx + 1]["start"] - chunks[idx]["end"]
        if 0 < gap < 0.45:
            chunks[idx]["end"] = chunks[idx + 1]["start"]
    return chunks


def render_ken_burns(img: Image.Image, progress: float, motion: str, focus_x: float = 0.5, focus_y: float = 0.5) -> Image.Image:
    iw, ih = img.size
    target_ratio = W / H
    src_ratio = iw / ih

    # Base crop box that fills 9:16
    if src_ratio > target_ratio:
        base_h = ih
        base_w = ih * target_ratio
    else:
        base_w = iw
        base_h = iw / target_ratio

    p = ease_in_out(progress)
    if motion == "zoom_in":
        zoom = 1.0 + 0.14 * p
        cx = focus_x * iw
        cy = focus_y * ih
    elif motion == "zoom_out":
        zoom = 1.15 - 0.14 * p
        cx = focus_x * iw
        cy = focus_y * ih
    elif motion == "pan_right":
        zoom = 1.08
        margin_x = max(0.0, (iw - base_w / zoom) / 2.0)
        cx = iw / 2.0 - margin_x * 0.85 + (margin_x * 1.7) * p
        cy = focus_y * ih
    elif motion == "pan_left":
        zoom = 1.08
        margin_x = max(0.0, (iw - base_w / zoom) / 2.0)
        cx = iw / 2.0 + margin_x * 0.85 - (margin_x * 1.7) * p
        cy = focus_y * ih
    else:
        zoom = 1.04 + 0.08 * p
        cx = focus_x * iw
        cy = focus_y * ih

    cw = base_w / zoom
    ch = base_h / zoom
    left = max(0.0, min(iw - cw, cx - cw / 2.0))
    top = max(0.0, min(ih - ch, cy - ch / 2.0))
    cropped = img.crop((left, top, left + cw, top + ch))
    return cropped.resize((W, H), Image.Resampling.BILINEAR)


def make_vignette_overlay() -> Image.Image:
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    # Top gradient for header legibility
    for y in range(0, 360):
        alpha = int(190 * (1.0 - y / 360.0) ** 1.4)
        draw.line([(0, y), (W, y)], fill=(5, 5, 8, alpha))
    # Bottom gradient for captions legibility
    for y in range(H - 760, H):
        ratio = (y - (H - 760)) / 760.0
        alpha = int(225 * (ratio ** 1.35))
        draw.line([(0, y), (W, y)], fill=(5, 5, 8, alpha))
    return overlay


def draw_brand_chrome(
    canvas: Image.Image,
    badge_text: str,
    accent_rgb: tuple[int, int, int],
    global_progress: float,
    fonts: dict[str, ImageFont.FreeTypeFont],
) -> None:
    draw = ImageDraw.Draw(canvas)
    # Top progress bar
    draw.rectangle([0, 0, W, 10], fill=(255, 255, 255, 35))
    draw.rectangle([0, 0, int(W * global_progress), 10], fill=(225, 6, 0, 255))

    # Top-left BOOST F1 lockup
    x0, y0 = 56, 72
    draw.rectangle([x0 - 14, y0 + 2, x0 - 6, y0 + 48], fill=(225, 6, 0, 255))
    draw.text((x0 + 4, y0), "BOOST", font=fonts["brand"], fill=(255, 255, 255, 255))
    bw = draw.textbbox((x0 + 4, y0), "BOOST", font=fonts["brand"])[2]
    draw.text((bw + 8, y0), "F1", font=fonts["brand"], fill=(225, 6, 0, 255))

    # Top-right category/GP tag
    if badge_text:
        tag = badge_text.upper()
        tb = draw.textbbox((0, 0), tag, font=fonts["meta"])
        tw, th = tb[2] - tb[0], tb[3] - tb[1]
        px, py = 20, 10
        rx1 = W - 56
        rx0 = rx1 - tw - px * 2
        ry0 = 76
        ry1 = ry0 + th + py * 2
        draw.rounded_rectangle([rx0, ry0, rx1, ry1], radius=8, fill=(12, 12, 16, 195), outline=(*accent_rgb, 210), width=2)
        draw.text((rx0 + px, ry0 + py - 2), tag, font=fonts["meta"], fill=(255, 255, 255, 245))


def draw_scoreboard_card(
    canvas: Image.Image,
    card: dict[str, Any],
    scene_p: float,
    accent_rgb: tuple[int, int, int],
    fonts: dict[str, ImageFont.FreeTypeFont],
) -> None:
    anim = ease_out_cubic(min(1.0, scene_p * 2.4))
    y_offset = int((1.0 - anim) * 45)
    alpha_scale = anim

    box_w = W - 112
    box_x0 = 56
    box_y0 = 420 + y_offset
    box_h = 370

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(
        [box_x0, box_y0, box_x0 + box_w, box_y0 + box_h],
        radius=20,
        fill=(10, 12, 18, int(218 * alpha_scale)),
        outline=(255, 255, 255, int(45 * alpha_scale)),
        width=2,
    )
    # Left red accent bar
    d.rounded_rectangle([box_x0, box_y0, box_x0 + 10, box_y0 + box_h], radius=4, fill=(*accent_rgb, int(255 * alpha_scale)))

    # Card title
    d.text((box_x0 + 38, box_y0 + 28), card["title"].upper(), font=fonts["card_title"], fill=(*accent_rgb, int(255 * alpha_scale)))
    if card.get("subtitle"):
        d.text((box_x0 + 38, box_y0 + 72), card["subtitle"], font=fonts["card_sub"], fill=(210, 214, 222, int(235 * alpha_scale)))

    # Animated bars
    rows = card.get("rows", [])
    max_val = max((r["value"] for r in rows), default=1)
    ry = box_y0 + 135
    for r in rows:
        bar_rgb = hex_to_rgb(r["color"])
        label = r["label"].upper()
        val_txt = f"{r['value']} {r.get('unit', 'PTS')}"
        d.text((box_x0 + 38, ry), label, font=fonts["row_label"], fill=(255, 255, 255, int(250 * alpha_scale)))
        vb = d.textbbox((0, 0), val_txt, font=fonts["row_val"])
        d.text((box_x0 + box_w - 38 - (vb[2] - vb[0]), ry), val_txt, font=fonts["row_val"], fill=(255, 255, 255, int(250 * alpha_scale)))

        bar_y0 = ry + 48
        bar_y1 = bar_y0 + 26
        bar_full_w = box_w - 76
        d.rounded_rectangle([box_x0 + 38, bar_y0, box_x0 + 38 + bar_full_w, bar_y1], radius=8, fill=(255, 255, 255, int(28 * alpha_scale)))
        fill_w = max(24, int(bar_full_w * (r["value"] / max_val) * anim))
        d.rounded_rectangle([box_x0 + 38, bar_y0, box_x0 + 38 + fill_w, bar_y1], radius=8, fill=(*bar_rgb, int(245 * alpha_scale)))
        ry += 105

    canvas.alpha_composite(layer)


def draw_stat_callout(
    canvas: Image.Image,
    callout: dict[str, Any],
    scene_p: float,
    accent_rgb: tuple[int, int, int],
    fonts: dict[str, ImageFont.FreeTypeFont],
) -> None:
    anim = ease_out_cubic(min(1.0, scene_p * 2.5))
    y_shift = int((1.0 - anim) * 35)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)

    big = callout["big"].upper()
    sub = callout.get("sub", "").upper()
    bb = d.textbbox((0, 0), big, font=fonts["stat_big"])
    bw = bb[2] - bb[0]
    bx = (W - bw) // 2
    by = 230 + y_shift

    # Shadow + big stat
    d.text((bx + 6, by + 6), big, font=fonts["stat_big"], fill=(0, 0, 0, int(200 * anim)))
    d.text((bx, by), big, font=fonts["stat_big"], fill=(*accent_rgb, int(255 * anim)), stroke_width=4, stroke_fill=(0, 0, 0, int(220 * anim)))

    if sub:
        sb = d.textbbox((0, 0), sub, font=fonts["stat_sub"])
        sw = sb[2] - sb[0]
        sx = (W - sw) // 2
        sy = by + (bb[3] - bb[1]) + 42
        d.rounded_rectangle([sx - 26, sy - 10, sx + sw + 26, sy + (sb[3] - sb[1]) + 18], radius=8, fill=(8, 10, 14, int(210 * anim)))
        d.text((sx, sy), sub, font=fonts["stat_sub"], fill=(255, 255, 255, int(245 * anim)))

    canvas.alpha_composite(layer)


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

    draw = ImageDraw.Draw(canvas)
    font = fonts["caption"]
    space_w = 22
    items = [(w["text"].upper(), w["start"] <= t <= w["end"] + 0.08) for w in active["words"]]

    widths = []
    for txt, _ in items:
        bb = draw.textbbox((0, 0), txt, font=font)
        widths.append(bb[2] - bb[0])
    total_w = sum(widths) + space_w * (len(items) - 1)

    x = (W - total_w) // 2
    y = 1365

    for (txt, is_now), ww in zip(items, widths):
        color = (*accent_rgb, 255) if is_now else (255, 255, 255, 255)
        y_off = -8 if is_now else 0
        # Drop shadow
        draw.text((x + 5, y + y_off + 7), txt, font=font, fill=(0, 0, 0, 210))
        draw.text((x, y + y_off), txt, font=font, fill=color, stroke_width=7, stroke_fill=(8, 8, 12, 255))
        x += ww + space_w


def draw_end_card(
    blurred_base: Image.Image,
    cta_title: str,
    cta_sub: str,
    p: float,
    accent_rgb: tuple[int, int, int],
    fonts: dict[str, ImageFont.FreeTypeFont],
) -> Image.Image:
    blurred = blurred_base.copy()
    dark = Image.new("RGBA", (W, H), (6, 7, 11, int(195 * ease_out_cubic(min(1.0, p * 3.0)))))
    blurred.alpha_composite(dark)
    d = ImageDraw.Draw(blurred)

    anim = ease_out_cubic(min(1.0, p * 2.5))
    y_shift = int((1.0 - anim) * 30)

    # Centered BOOST F1 big lockup
    b_font = fonts["cta_brand"]
    b1 = d.textbbox((0, 0), "BOOST ", font=b_font)
    b2 = d.textbbox((0, 0), "F1", font=b_font)
    tw = (b1[2] - b1[0]) + (b2[2] - b2[0])
    bx = (W - tw) // 2
    by = 640 + y_shift
    d.text((bx, by), "BOOST ", font=b_font, fill=(255, 255, 255, int(255 * anim)))
    d.text((bx + (b1[2] - b1[0]), by), "F1", font=b_font, fill=(225, 6, 0, int(255 * anim)))

    # Red divider
    d.rectangle([W // 2 - 120, by + 115, W // 2 + 120, by + 121], fill=(*accent_rgb, int(255 * anim)))

    # Wrapped CTA title
    lines = cta_title.upper().split("\n")
    cy = by + 165
    for line in lines:
        lb = d.textbbox((0, 0), line, font=fonts["cta_title"])
        lw = lb[2] - lb[0]
        d.text(((W - lw) // 2, cy), line, font=fonts["cta_title"], fill=(255, 255, 255, int(255 * anim)))
        cy += 84

    # CTA subtitle
    sb = d.textbbox((0, 0), cta_sub, font=fonts["cta_sub"])
    sw = sb[2] - sb[0]
    d.rounded_rectangle([(W - sw) // 2 - 32, cy + 32, (W + sw) // 2 + 32, cy + 104], radius=12, fill=(*accent_rgb, int(240 * anim)))
    d.text(((W - sw) // 2, cy + 48), cta_sub, font=fonts["cta_sub"], fill=(255, 255, 255, int(255 * anim)))

    # Website URL footer
    url_txt = "BOOSTF1.COM"
    ub = d.textbbox((0, 0), url_txt, font=fonts["meta"])
    d.text(((W - (ub[2] - ub[0])) // 2, 1650), url_txt, font=fonts["meta"], fill=(190, 195, 205, int(220 * anim)))

    return blurred


def run_tts_only(spec_path: Path, audio_dir: Path) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    audio_dir.mkdir(parents=True, exist_ok=True)
    voice_mp3 = audio_dir / "voice.mp3"
    words_json = audio_dir / "words.json"
    words = asyncio.run(
        synthesize_voice(
            text=spec["narration"],
            voice=spec.get("voice", "es-MX-JorgeNeural"),
            rate=spec.get("rate", "+8%"),
            out_mp3=voice_mp3,
        )
    )
    words_json.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"voice_mp3": str(voice_mp3), "words_json": str(words_json), "word_count": len(words)}, ensure_ascii=False))


def build_reel(spec_path: Path, audio_dir: Path | None = None) -> None:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
    accent_rgb = hex_to_rgb(spec.get("accentColor", "#FF6B00"))

    out_mp4 = Path(spec["outputMp4"]).resolve()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    fonts = {
        "brand": load_font(["seguibli.ttf", "impact.ttf", "arialbd.ttf"], 50),
        "meta": load_font(["bahnschrift.ttf", "segoeuib.ttf", "arialbd.ttf"], 28),
        "caption": load_font(["impact.ttf", "seguibl.ttf", "arialbd.ttf"], 86),
        "card_title": load_font(["bahnschrift.ttf", "segoeuib.ttf", "arialbd.ttf"], 32),
        "card_sub": load_font(["segoeuib.ttf", "arialbd.ttf"], 28),
        "row_label": load_font(["seguibl.ttf", "arialbd.ttf"], 34),
        "row_val": load_font(["bahnschrift.ttf", "arialbd.ttf"], 34),
        "stat_big": load_font(["impact.ttf", "seguibl.ttf"], 132),
        "stat_sub": load_font(["bahnschrift.ttf", "segoeuib.ttf"], 32),
        "cta_brand": load_font(["seguibli.ttf", "impact.ttf"], 88),
        "cta_title": load_font(["impact.ttf", "seguibl.ttf"], 66),
        "cta_sub": load_font(["segoeuib.ttf", "arialbd.ttf"], 34),
    }

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        bed_wav = tmp / "bed.wav"

        if audio_dir and (audio_dir / "voice.mp3").exists() and (audio_dir / "words.json").exists():
            voice_mp3 = audio_dir / "voice.mp3"
            words = json.loads((audio_dir / "words.json").read_text(encoding="utf-8"))
        else:
            voice_mp3 = tmp / "voice.mp3"
            words = asyncio.run(
                synthesize_voice(
                    text=spec["narration"],
                    voice=spec.get("voice", "es-MX-JorgeNeural"),
                    rate=spec.get("rate", "+8%"),
                    out_mp3=voice_mp3,
                )
            )
        voice_dur = get_audio_duration(ffmpeg_bin, voice_mp3)
        end_card_dur = float(spec.get("endCardSeconds", 2.8))
        total_dur = voice_dur + end_card_dur
        total_frames = int(math.ceil(total_dur * FPS))

        scenes = spec["scenes"]
        weights = [float(s.get("weight", 1.0)) for s in scenes]
        total_w = sum(weights)
        scene_windows = []
        cursor = 0.0
        cut_times = []
        for s, w in zip(scenes, weights):
            sdur = voice_dur * (w / total_w)
            img = Image.open(s["image"]).convert("RGB")
            if s.get("darken"):
                img = ImageEnhance.Brightness(img).enhance(float(s["darken"]))
            scene_windows.append({
                **s,
                "img": img,
                "start": cursor,
                "end": cursor + sdur,
                "dur": sdur,
            })
            cursor += sdur
            cut_times.append(cursor)

        synthesize_audio_bed(total_dur, cut_times, bed_wav)
        chunks = group_caption_chunks(words, max_words=3)
        vignette = make_vignette_overlay()

        # Pipe raw RGB frames directly into ffmpeg + mix voice & subtle audio bed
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
            "[1:a]volume=1.18,apad[v];[2:a]volume=0.42[b];[v][b]amix=inputs=2:duration=shortest:dropout_transition=2,dynaudnorm[aout]",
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

        ffmpeg_log = tmp / "ffmpeg.log"
        with open(ffmpeg_log, "wb") as log_fh:
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log_fh)
            assert proc.stdin is not None

            badge = spec.get("badge", "BOOST F1")
            blurred_end_base = None
            for f_idx in range(total_frames):
                t = f_idx / FPS
                global_p = min(1.0, t / total_dur)

                if t < voice_dur:
                    sc = scene_windows[-1]
                    for item in scene_windows:
                        if item["start"] <= t < item["end"]:
                            sc = item
                            break
                    sp = (t - sc["start"]) / max(sc["dur"], 0.01)
                    frame = render_ken_burns(
                        sc["img"],
                        sp,
                        motion=sc.get("motion", "zoom_in"),
                        focus_x=float(sc.get("focusX", 0.5)),
                        focus_y=float(sc.get("focusY", 0.5)),
                    ).convert("RGBA")

                    # Subtle punch-in flash on scene cut
                    if t - sc["start"] < 0.16 and sc["start"] > 0:
                        flash_a = int(110 * (1.0 - (t - sc["start"]) / 0.16))
                        flash = Image.new("RGBA", (W, H), (*accent_rgb, flash_a))
                        frame.alpha_composite(flash)

                    frame.alpha_composite(vignette)
                    if sc.get("hideChrome"):
                        d_bar = ImageDraw.Draw(frame)
                        d_bar.rectangle([0, 0, W, 10], fill=(255, 255, 255, 35))
                        d_bar.rectangle([0, 0, int(W * global_p), 10], fill=(225, 6, 0, 255))
                    else:
                        draw_brand_chrome(frame, badge, accent_rgb, global_p, fonts)

                    if sc.get("callout"):
                        draw_stat_callout(frame, sc["callout"], sp, accent_rgb, fonts)
                    if sc.get("scoreboard"):
                        draw_scoreboard_card(frame, sc["scoreboard"], sp, accent_rgb, fonts)

                    draw_captions(frame, chunks, t, accent_rgb, fonts)
                    out_rgb = frame.convert("RGB")
                else:
                    ep = (t - voice_dur) / max(end_card_dur, 0.01)
                    if blurred_end_base is None:
                        last_sc = scene_windows[-1]
                        blurred_end_base = render_ken_burns(
                            last_sc["img"],
                            1.0,
                            motion=last_sc.get("motion", "zoom_in"),
                            focus_x=float(last_sc.get("focusX", 0.5)),
                            focus_y=float(last_sc.get("focusY", 0.5)),
                        ).convert("RGBA").filter(ImageFilter.GaussianBlur(radius=14))
                    frame = draw_end_card(
                        blurred_end_base,
                        spec.get("ctaTitle", "¿QUIÉN SE QUEDA\nCON EL TERCER PUESTO?"),
                        spec.get("ctaSub", "TE LEO EN LOS COMENTARIOS"),
                        ep,
                        accent_rgb,
                        fonts,
                    )
                    out_rgb = frame.convert("RGB")

                proc.stdin.write(out_rgb.tobytes())

            proc.stdin.close()
            ret = proc.wait()
        if ret != 0:
            stderr_out = ffmpeg_log.read_text(encoding="utf-8", errors="ignore")
            raise RuntimeError(f"FFmpeg failed ({ret}):\n{stderr_out[-1200:]}")

    # Optional Facebook copy file
    if spec.get("facebookCopy") and spec.get("outputCopy"):
        copy_path = Path(spec["outputCopy"]).resolve()
        copy_path.parent.mkdir(parents=True, exist_ok=True)
        copy_path.write_text(spec["facebookCopy"].strip() + "\n", encoding="utf-8")

    size_mb = round(out_mp4.stat().st_size / (1024 * 1024), 2)
    print(json.dumps({
        "output_mp4": str(out_mp4),
        "duration_s": round(total_dur, 2),
        "frames": total_frames,
        "words_synced": len(words),
        "size_mb": size_mb,
    }, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a Boost F1 9:16 vertical Reel MP4.")
    parser.add_argument("--spec", required=True, help="Path to reel-spec.json")
    parser.add_argument("--tts-only", action="store_true", help="Only synthesize Spanish voiceover + word timings")
    parser.add_argument("--audio-dir", help="Directory to save/load pre-synthesized voice.mp3 and words.json")
    args = parser.parse_args()
    spec_path = Path(args.spec).resolve()
    audio_dir = Path(args.audio_dir).resolve() if args.audio_dir else None
    if args.tts_only:
        if not audio_dir:
            raise SystemExit("--audio-dir is required with --tts-only")
        run_tts_only(spec_path, audio_dir)
    else:
        build_reel(spec_path, audio_dir=audio_dir)


if __name__ == "__main__":
    main()
