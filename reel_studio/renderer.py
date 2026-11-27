from __future__ import annotations
import math
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any
from PIL import Image, ImageDraw, ImageFont
from .config import WIDTH, HEIGHT, FPS, BRAND_NAME, PRIMARY, CYAN, PURPLE, FFMPEG, OUTPUT_DIR, BACKGROUND_MUSIC


def _rgb(hex_color: str) -> tuple[int, int, int]:
    value = hex_color.lstrip("#")
    if not re.fullmatch(r"[0-9a-fA-F]{6}", value):
        raise ValueError(f"Invalid colour: {hex_color}")
    return tuple(int(value[i:i+2], 16) for i in (0, 2, 4))


def _font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        Path("C:/Windows/Fonts/seguisb.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf"),
        Path("C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    for path in candidates:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    words = str(text).split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = (current + " " + word).strip()
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _background() -> Image.Image:
    top = _rgb(PRIMARY)
    bottom = (12, 28, 65)
    img = Image.new("RGB", (WIDTH, HEIGHT))
    px = img.load()
    for y in range(HEIGHT):
        t = y / max(1, HEIGHT - 1)
        row = tuple(int(top[c] * (1-t) + bottom[c] * t) for c in range(3))
        for x in range(WIDTH):
            px[x, y] = row
    return img


def _draw_slide(item: dict[str, Any], scene: dict[str, Any], index: int, total: int, scene_seconds: int, out: Path) -> None:
    img = _background()
    d = ImageDraw.Draw(img, "RGBA")
    cyan = _rgb(CYAN)
    purple = _rgb(PURPLE)
    white = (255, 255, 255)
    muted = (190, 205, 225)

    # Ambient rings and branded top label.
    cx, cy = WIDTH // 2, int(HEIGHT * 0.34)
    for radius, color, alpha, stroke in [(260, cyan, 70, 5), (210, purple, 90, 5), (155, white, 28, 3)]:
        d.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), outline=(*color, alpha), width=stroke)
    d.rounded_rectangle((70, 90, 440, 158), radius=28, fill=(255,255,255,18), outline=(*cyan,150), width=2)
    d.text((98, 108), "AI MADE PRACTICAL", font=_font(27), fill=cyan)
    d.rounded_rectangle((70, 190, WIDTH-70, 200), radius=6, fill=(255,255,255,38))
    # Scene progress marker.
    left = 70 + int((WIDTH-140) * ((index+1)/max(total,1)))
    d.rounded_rectangle((70, 190, left, 200), radius=6, fill=cyan)

    title = str(scene.get("heading") or item.get("title") or "AI MADE PRACTICAL")
    body = str(scene.get("body") or "")
    d.rounded_rectangle((cx-120, cy-120, cx+120, cy+120), radius=48, fill=(8,34,72,245), outline=(*cyan,190), width=4)
    d.text((cx, cy), f"{index+1:02d}", font=_font(100), fill=white, anchor="mm")

    title_font = _font(68 if len(title) < 18 else 54)
    title_lines = _wrap(d, title.upper(), title_font, WIDTH-150)
    y = int(HEIGHT * 0.63)
    for line in title_lines:
        d.text((WIDTH//2, y), line, font=title_font, fill=white, anchor="mm")
        y += 92

    body_font = _font(38, False)
    for line in _wrap(d, body, body_font, WIDTH-180):
        d.text((WIDTH//2, y+22), line, font=body_font, fill=muted, anchor="mm")
        y += 58

    d.rounded_rectangle((WIDTH//2-80, HEIGHT-300, WIDTH//2+80, HEIGHT-288), radius=6, fill=purple)
    d.text((WIDTH//2, HEIGHT-195), BRAND_NAME, font=_font(24), fill=white, anchor="mm")
    d.text((WIDTH//2, HEIGHT-135), "PRACTICAL AI. REAL-WORLD RESULTS.", font=_font(18, False), fill=muted, anchor="mm")
    img.save(out, quality=94)


def render_item(item: dict[str, Any]) -> Path:
    required = ["id", "title", "scenes"]
    missing = [key for key in required if not item.get(key)]
    if missing:
        raise ValueError("Missing required queue fields: " + ", ".join(missing))
    scenes = item["scenes"]
    if not isinstance(scenes, list) or not scenes:
        raise ValueError("scenes must be a non-empty list")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    safe_id = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(item["id"]))[:70]
    output = OUTPUT_DIR / f"{safe_id}.mp4"
    voiceover = str(item.get("voiceover_path") or "").strip()
    if voiceover and not Path(voiceover).expanduser().exists():
        raise FileNotFoundError(f"voiceover_path does not exist: {voiceover}")

    with tempfile.TemporaryDirectory(prefix="nimish-reel-") as tmp:
        temp = Path(tmp)
        concat_file = temp / "slides.txt"
        lines: list[str] = []
        for i, scene in enumerate(scenes):
            seconds = max(2, min(15, int(scene.get("seconds", 5))))
            frame = temp / f"scene_{i:02d}.jpg"
            _draw_slide(item, scene, i, len(scenes), seconds, frame)
            lines.append(f"file '{frame.as_posix()}'\nduration {seconds}")
        # concat demuxer needs final file repeated for the last duration.
        lines.append(f"file '{(temp / f'scene_{len(scenes)-1:02d}.jpg').as_posix()}'")
        concat_file.write_text("\n".join(lines), encoding="utf-8")
        total_duration = sum(max(2, min(15, int(s.get("seconds", 5)))) for s in scenes)
        command = [FFMPEG, "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(concat_file)]
        if voiceover:
            command += ["-i", str(Path(voiceover).expanduser())]
        music = BACKGROUND_MUSIC if BACKGROUND_MUSIC and Path(BACKGROUND_MUSIC).exists() else ""
        if music:
            command += ["-stream_loop", "-1", "-i", music]
        command += ["-t", str(total_duration), "-vf", f"scale={WIDTH}:{HEIGHT},format=yuv420p,fps={FPS}", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24"]
        if voiceover and music:
            command += ["-filter_complex", "[1:a]volume=1.0[voice];[2:a]volume=0.12[music];[voice][music]amix=inputs=2:duration=first:dropout_transition=2[a]", "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "128k"]
        elif voiceover:
            command += ["-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "128k"]
        elif music:
            command += ["-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "128k"]
        else:
            command += ["-an"]
        command += ["-movflags", "+faststart", str(output)]
        subprocess.run(command, check=True)
    return output
