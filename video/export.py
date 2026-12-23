"""Verifies the finished file instead of trusting the exit code."""
import json
import subprocess
from pathlib import Path


class VideoCheckError(RuntimeError):
    pass


def verify(path, width, height, expected_seconds, max_seconds):
    path = Path(path)
    if not path.exists() or path.stat().st_size < 50_000:
        raise VideoCheckError("ملف الفيديو مفقود أو صغير جداً")
    probe = json.loads(subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        check=True, capture_output=True, text=True).stdout)
    streams = {s["codec_type"]: s for s in probe["streams"]}
    if set(streams) < {"video", "audio"}:
        raise VideoCheckError("ينقص مسار الصورة أو الصوت")
    video = streams["video"]
    duration = float(probe["format"]["duration"])
    if (video["width"], video["height"]) != (width, height):
        raise VideoCheckError("أبعاد غير صحيحة")
    if abs(duration - expected_seconds) > 1.5 or duration > max_seconds:
        raise VideoCheckError(f"مدة غير صحيحة: {duration:.1f} ثانية")
    decode = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "null", "-"],
                            capture_output=True, text=True)
    if decode.returncode or decode.stderr.strip():
        raise VideoCheckError(f"تلف أثناء فك الترميز: {decode.stderr[:300]}")
    volume = subprocess.run(["ffmpeg", "-i", str(path), "-vn", "-af", "volumedetect", "-f", "null", "-"],
                            capture_output=True, text=True).stderr
    mean = next((float(l.split("mean_volume:")[1].split()[0]) for l in volume.splitlines() if "mean_volume:" in l), -99)
    if mean < -45:
        raise VideoCheckError("الصوت صامت تقريباً")
    return {"width": width, "height": height, "seconds": round(duration, 1), "mean_volume_db": mean,
            "size_mb": round(path.stat().st_size / 1e6, 1), "video_codec": video["codec_name"],
            "audio_codec": streams["audio"]["codec_name"]}
