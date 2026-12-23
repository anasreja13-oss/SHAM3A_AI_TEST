"""Five visual identities and the shared drawing helpers (all original artwork)."""
import math
import random
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, features

FONTS = Path(__file__).resolve().parent.parent / "assets" / "fonts"
if not features.check("raqm"):
    raise RuntimeError("Pillow بدون raqm: ثبّت libraqm/libfribidi لعرض العربية")

THEMES = {
    "numbers": {"top": (8, 24, 58), "bottom": (10, 80, 110), "accent": (0, 224, 255), "pattern": "grid"},
    "riddle": {"top": (36, 14, 6), "bottom": (110, 46, 12), "accent": (255, 184, 56), "pattern": "stars"},
    "quiz": {"top": (30, 8, 62), "bottom": (100, 28, 130), "accent": (255, 100, 190), "pattern": "circles"},
    "odd_one": {"top": (4, 42, 34), "bottom": (12, 110, 76), "accent": (190, 255, 80), "pattern": "triangles"},
    "cipher": {"top": (4, 6, 12), "bottom": (10, 44, 30), "accent": (60, 255, 140), "pattern": "code"},
}
WHITE, DARK, GREEN = (255, 255, 255), (18, 16, 30), (34, 170, 90)


@lru_cache(maxsize=64)
def font(size, weight="Bold"):
    return ImageFont.truetype(str(FONTS / f"Tajawal-{weight}.ttf"), size)


def direction(text):
    return "rtl" if any("\u0600" <= c <= "\u06ff" for c in text) else "ltr"


def width_of(draw, text, fnt):
    return draw.textlength(text, font=fnt, direction=direction(text))


def wrap(draw, text, fnt, max_width):
    lines, line = [], ""
    for word in text.split():
        candidate = f"{line} {word}".strip()
        if line and width_of(draw, candidate, fnt) > max_width:
            lines.append(line)
            line = word
        else:
            line = candidate
    return lines + [line] if line else lines


def text_block(draw, text, center_x, top, max_width, size, color=WHITE, weight="Bold", max_lines=4):
    """Centred, auto-shrinking paragraph. Returns the y below it."""
    while True:
        fnt = font(size, weight)
        lines = wrap(draw, text, fnt, max_width)
        if (len(lines) <= max_lines and all(width_of(draw, l, fnt) <= max_width for l in lines)) or size <= 24:
            break
        size -= 4
    for line in lines:
        draw.text((center_x, top), line, font=fnt, fill=color, anchor="ma", direction=direction(line),
                  stroke_width=max(1, size // 28), stroke_fill=(0, 0, 0))
        top += int(size * 1.4)
    return top


def background(kind, width, height):
    theme = THEMES[kind]
    strip = Image.new("RGB", (1, height))
    for y in range(height):
        t = y / height
        strip.putpixel((0, y), tuple(int(a + (b - a) * t) for a, b in zip(theme["top"], theme["bottom"])))
    base = strip.resize((width, height)).convert("RGBA")
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw, rng, color = ImageDraw.Draw(layer), random.Random(kind), theme["accent"] + (34,)
    unit = min(width, height) // 10
    pattern = theme["pattern"]
    if pattern == "grid":
        for x in range(0, width, unit):
            draw.line([(x, 0), (x, height)], fill=color, width=2)
        for y in range(0, height, unit):
            draw.line([(0, y), (width, y)], fill=color, width=2)
    elif pattern == "code":
        for x in range(0, width, unit // 2):
            for y in range(0, height, unit // 2):
                if rng.random() < 0.3:
                    draw.text((x, y), rng.choice("01"), font=font(unit // 3, "Medium"), fill=color)
    else:
        for _ in range(45):
            x, y, r = rng.randrange(width), rng.randrange(height), rng.randint(unit // 6, unit)
            if pattern == "circles":
                draw.ellipse([x - r, y - r, x + r, y + r], outline=color, width=4)
            else:
                points = 3 if pattern == "triangles" else 8
                shape = [(x + (r if pattern == "triangles" or i % 2 == 0 else r / 3) * math.cos(i * 2 * math.pi / points),
                          y + (r if pattern == "triangles" or i % 2 == 0 else r / 3) * math.sin(i * 2 * math.pi / points))
                         for i in range(points)]
                draw.polygon(shape, outline=color)
    return Image.alpha_composite(base, layer)


def candle(draw, x, y, size, flicker=0.0):
    """The channel mark: a candle with a moving flame. (x, y) is the wick."""
    sway = size * 0.06 * math.sin(flicker * 9)
    tall = size * (0.55 + 0.05 * math.sin(flicker * 13))
    draw.ellipse([x - size * .42, y - tall - size * .1, x + size * .42, y + size * .18], fill=(255, 190, 60, 45))
    draw.polygon([(x + sway, y - tall), (x + size * .17, y - size * .18), (x, y), (x - size * .17, y - size * .18)],
                 fill=(255, 160, 30, 255))
    draw.ellipse([x - size * .08, y - size * .25, x + size * .08, y], fill=(255, 245, 180, 255))
    draw.rounded_rectangle([x - size * .2, y + size * .05, x + size * .2, y + size * .8], size * .06,
                           fill=(245, 235, 215, 255))
