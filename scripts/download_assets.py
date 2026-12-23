"""Ensures all assets exist: regenerates missing audio and downloads missing OFL fonts."""
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from audio import synth  # noqa: E402

FONT_BASE = "https://raw.githubusercontent.com/google/fonts/main/ofl/tajawal/"
FONTS = ["Tajawal-Bold.ttf", "Tajawal-ExtraBold.ttf", "Tajawal-Medium.ttf", "OFL.txt"]


def main():
    folder = ROOT / "assets" / "fonts"
    folder.mkdir(parents=True, exist_ok=True)
    for name in FONTS:
        target = folder / name
        if not target.exists() or target.stat().st_size == 0:
            with urllib.request.urlopen(FONT_BASE + name, timeout=60) as response:
                target.write_bytes(response.read())
    made = synth.ensure_all(ROOT / "assets")
    print(f"الموارد جاهزة (أُنشئ {made} ملف صوتي جديد)")


if __name__ == "__main__":
    main()
