"""Animates scene layers frame by frame and pipes them to FFmpeg."""
import math
import random
import subprocess

from PIL import Image, ImageDraw

from visual import scene_builder
from visual.templates import THEMES, WHITE, background, candle, font


def ease(t):
    return 1 - (1 - max(0.0, min(1.0, t))) ** 3


def render(timeline, kind, width, height, audio_path, out_path, export):
    fps = export["fps"]
    total = timeline[-1]["start"] + timeline[-1]["duration"]
    base = background(kind, width, height).convert("RGB")
    accent = THEMES[kind]["accent"]
    rng = random.Random(kind)
    sparks = [(rng.randrange(width), rng.randrange(height), rng.uniform(20, 90), rng.randint(2, 6))
              for _ in range(35)]
    unit = min(width, height) // 9
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
           "-r", str(fps), "-i", "-", "-i", str(audio_path), "-c:v", "libx264", "-preset", export["preset"],
           "-crf", str(export["crf"]), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", export["audio_bitrate"],
           "-af", "loudnorm=I=-15:TP=-1.5:LRA=11", "-ar", "44100", "-shortest", "-movflags", "+faststart",
           str(out_path)]
    process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    frame_no = 0
    try:
        for scene in timeline:
            layer = scene_builder.layer(scene, kind, width, height)
            end_frame = round((scene["start"] + scene["duration"]) * fps)
            while frame_no < end_frame:
                now = frame_no / fps
                local = now - scene["start"]
                frame = base.copy()
                draw = ImageDraw.Draw(frame, "RGBA")
                for x, y, speed, r in sparks:
                    py = (y - speed * now) % height
                    draw.ellipse([x - r, py - r, x + r, py + r], fill=accent + (90,))
                if scene["kind"] in ("intro", "outro"):
                    portrait = height > width
                    candle(draw, width // 2, int(height * (.24 if portrait else .2)),
                           unit * (2 if portrait else 1.45) * (0.6 + 0.4 * ease(local / 0.6)), now)
                else:
                    candle(draw, int(unit * .7), int(unit * .9), unit * .8, now)
                if scene["kind"] == "countdown":
                    # keep the question on screen and add a shrinking timer ring
                    frame.paste(layer, (0, 0), layer)
                    draw = ImageDraw.Draw(frame, "RGBA")
                    tall = height > width
                    cx, cy = (width // 2, int(height * .87)) if tall else (int(width * .87), int(height * .62))
                    radius = int(unit * .85)
                    left = max(0.0, scene["duration"] - local)
                    box = [cx - radius, cy - radius, cx + radius, cy + radius]
                    draw.ellipse(box, fill=(0, 0, 0, 160))
                    draw.arc(box, -90, -90 + 360 * left / scene["duration"], fill=accent, width=radius // 6)
                    pulse = 1 + 0.12 * max(0.0, math.cos(2 * math.pi * local))
                    draw.text((cx, cy), str(math.ceil(left) or 1), font=font(int(radius * pulse), "ExtraBold"),
                              fill=WHITE, anchor="mm")
                else:
                    # slide-up and fade-in transition
                    progress = ease(local / 0.4)
                    mask = layer.getchannel("A")
                    if progress < 1:
                        mask = mask.point(lambda a, p=progress: int(a * p))
                    frame.paste(layer, (0, int((1 - progress) * unit)), mask)
                draw = ImageDraw.Draw(frame, "RGBA")
                draw.rectangle([0, height - 10, int(width * now / total), height], fill=accent)
                process.stdin.write(frame.tobytes())
                frame_no += 1
        process.stdin.close()
        errors = process.stderr.read().decode(errors="replace")
        if process.wait() != 0:
            raise RuntimeError(f"FFmpeg فشل: {errors[-800:]}")
    except BrokenPipeError:
        raise RuntimeError(f"FFmpeg توقف: {process.stderr.read().decode(errors='replace')[-800:]}")
    finally:
        if process.poll() is None:
            process.kill()
