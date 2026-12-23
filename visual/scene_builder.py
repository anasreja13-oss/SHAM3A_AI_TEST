"""Draws each scene's foreground layer and the thumbnail."""
from PIL import Image, ImageDraw

from .templates import DARK, GREEN, THEMES, WHITE, background, candle, direction, font, text_block, width_of

LETTERS = ["أ", "ب", "ج", "د"]


def _chips(draw, items, width, top, unit, accent):
    """Sequence or cipher tiles, ordered right to left."""
    gap, size = unit // 6, unit
    fnt = font(int(size * 0.55), "ExtraBold")
    widths = [max(size, int(width_of(draw, i, fnt)) + unit // 2) for i in items]
    scale = min(1.0, width * 0.9 / (sum(widths) + gap * len(items)))
    size, gap, widths = int(size * scale), int(gap * scale), [int(w * scale) for w in widths]
    fnt = font(int(size * 0.55), "ExtraBold")
    x = (width + sum(widths) + gap * (len(items) - 1)) // 2
    for item, w in zip(items, widths):
        draw.rounded_rectangle([x - w, top, x, top + size], size // 5, fill=(0, 0, 0, 150), outline=accent, width=4)
        draw.text((x - w / 2, top + size / 2), item, font=fnt, fill=WHITE, anchor="mm", direction=direction(item))
        x -= w + gap
    return top + size


def layer(scene, kind, width, height):
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw, accent = ImageDraw.Draw(img), THEMES[kind]["accent"]
    tall = height > width
    unit, cx = min(width, height) // 9, width // 2
    if scene["kind"] in ("intro", "outro"):
        y = text_block(draw, scene["title"], cx, int(height * (0.40 if tall else 0.36)), int(width * .86),
                       int(unit * 1.2), accent, "ExtraBold", 2)
        text_block(draw, scene["text"], cx, y + unit // 2, int(width * .82), int(unit * .62))
        if scene["kind"] == "outro":
            box = [cx - unit * 2.4, height * .76, cx + unit * 2.4, height * .76 + unit]
            draw.rounded_rectangle(box, unit // 3, fill=(215, 30, 40, 255))
            draw.text((cx, height * .76 + unit / 2), "اشترك في القناة", font=font(unit // 2), fill=WHITE,
                      anchor="mm", direction="rtl")
        return img
    ch = scene["challenge"]
    if scene["total"] > 1:
        draw.text((cx, height * (0.07 if tall else 0.04)), f"السؤال {scene['number']} من {scene['total']}",
                  font=font(unit // 2), fill=accent, anchor="ma", direction="rtl")
    y = text_block(draw, ch["question"], cx, int(height * (0.14 if tall else 0.12)), int(width * .86),
                   int(unit * (.82 if tall else .7)), max_lines=4 if tall else 2)
    if ch["items"]:
        y = _chips(draw, ch["items"], width, y + unit // 3, int(unit * 1.05), accent)
    option_w = int(width * (.82 if tall else .5))
    option_h = int(unit * (1.05 if tall else .78))
    y = max(y + unit // 2, int(height * (0.46 if tall else 0.42)))
    y = min(y, int(height * (0.80 if tall else 0.92)) - len(ch["options"]) * int(option_h * 1.18))
    reveal = scene["kind"] == "reveal"
    for letter, option in zip(LETTERS, ch["options"]):
        right = option == ch["answer"]
        fill = GREEN + (255,) if reveal and right else (255, 255, 255, 70 if reveal else 232)
        ink = WHITE if reveal else DARK
        left = cx - option_w // 2
        draw.rounded_rectangle([left, y, left + option_w, y + option_h], option_h // 3, fill=fill,
                               outline=accent if not reveal else None, width=4)
        label = f"{letter})  {option}"
        fnt = font(int(option_h * .48))
        draw.text((cx, y + option_h / 2), label, font=fnt, fill=ink, anchor="mm", direction="rtl")
        y += int(option_h * 1.18)
    if reveal and ch["explanation"]:
        text_block(draw, ch["explanation"], cx, int(height * (0.82 if tall else 0.92)), int(width * .9),
                   int(unit * (.48 if tall else .38)), accent, max_lines=2 if tall else 1)
    return img


def thumbnail(kind, title, challenge, fmt, path):
    width, height = (1080, 1920) if fmt == "short" else (1280, 720)
    img = background(kind, width, height)
    draw, accent = ImageDraw.Draw(img, "RGBA"), THEMES[kind]["accent"]
    unit = min(width, height) // 7
    candle(draw, width // 2, int(height * (.2 if fmt == "short" else .2)), unit * 1.3, 0.3)
    y = text_block(draw, title, width // 2, int(height * (.36 if fmt == "short" else .38)), int(width * .9),
                   int(unit * 1.1), accent, "ExtraBold", 2)
    detail = "  ".join(challenge["items"]) if challenge["items"] else challenge["question"]
    if challenge["items"]:
        _chips(draw, challenge["items"], width, y + unit // 4, unit, accent)
    else:
        text_block(draw, detail, width // 2, y + unit // 4, int(width * .86), int(unit * .55), max_lines=3)
    draw.text((width // 2, height - unit // 3), "هل تعرف الإجابة؟", font=font(int(unit * .5), "ExtraBold"),
              fill=WHITE, anchor="mb", direction="rtl", stroke_width=4, stroke_fill=(0, 0, 0))
    img.convert("RGB").save(path, "JPEG", quality=88)
