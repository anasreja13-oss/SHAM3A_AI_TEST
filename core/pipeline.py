"""The production line shared by both editions. It never publishes anything."""
import json
import shutil
from pathlib import Path

from audio import audio_manager, synth
from audio.tts_engine import Narrator
from content import idea_generator, script_generator
from database.database import dump_json
from video import export, renderer
from visual import scene_builder

ASSETS = Path(__file__).resolve().parent.parent / "assets"


def check_tools():
    missing = [t for t in ("ffmpeg", "ffprobe") if not shutil.which(t)]
    if missing:
        raise RuntimeError("أدوات ناقصة: " + ", ".join(missing))


def produce(settings, db, run_id, day, out_dir, log, fmt=None, kind=None, seed=None):
    """Create video, thumbnail, script and metadata. Returns a result dict."""
    check_tools()
    synth.ensure_all(ASSETS)
    out = Path(out_dir) / run_id
    out.mkdir(parents=True, exist_ok=True)
    if shutil.disk_usage(out).free < 1_500_000_000:
        raise RuntimeError("مساحة التخزين غير كافية")
    seen, used_ids = db.seen()
    fmt, kind, challenges = idea_generator.generate(settings, day, seen, used_ids, fmt, kind, seed)
    log.info("الفكرة: %s / %s (%d سؤال)", kind, fmt, len(challenges))
    block = settings[fmt]
    scenes = script_generator.build_scenes(kind, challenges, fmt, block["think_seconds"])
    meta = script_generator.build_metadata(kind, challenges, fmt, day)
    voices, engine = Narrator(settings["voice"], log).narrate([s["narration"] for s in scenes], out / "audio")
    clock = 0.0
    for scene, voice in zip(scenes, voices):
        if scene["kind"] == "countdown":
            duration = float(scene["seconds"])
        else:
            spoken = len(audio_manager.decode(voice)) / audio_manager.RATE
            tail = {"reveal": 1.4, "outro": 1.6}.get(scene["kind"], 0.6)
            duration = spoken + 0.3 + tail
        duration = round(duration * settings["export"]["fps"]) / settings["export"]["fps"]
        scene.update(start=clock, duration=duration, voice=voice)
        clock += duration
    if clock > block["max_seconds"]:
        raise RuntimeError(f"المدة {clock:.0f}ث تتجاوز الحد؛ قلّل عدد الأسئلة")
    script_path = out / "script.json"
    script_path.write_text(json.dumps(
        {"metadata": meta, "scenes": [{k: v for k, v in s.items() if k != "voice"} for s in scenes]},
        ensure_ascii=False, indent=2), encoding="utf-8")
    db.set_video(run_id, day, "rendering", format=fmt, type=kind, idea=meta["title"],
                 script=dump_json([s["narration"] for s in scenes]))
    mix_path, video_path = out / "mix.wav", out / "video.mp4"
    audio_manager.mix(scenes, kind, ASSETS, settings, mix_path)
    renderer.render(scenes, kind, block["width"], block["height"], mix_path, video_path, settings["export"])
    report = export.verify(video_path, block["width"], block["height"], clock, block["max_seconds"])
    thumb = out / "thumbnail.jpg"
    scene_builder.thumbnail(kind, script_generator.STYLE[kind]["name"], challenges[0], fmt, thumb)
    if not 10_000 < thumb.stat().st_size < 2_000_000:
        raise RuntimeError("الصورة المصغرة غير صالحة")
    mix_path.unlink()
    db.add_challenges(run_id, challenges)
    db.set_video(run_id, day, "rendered", result=dump_json(report))
    log.info("اكتمل الإنتاج: %s", report)
    return {"run_id": run_id, "day": day, "format": fmt, "type": kind, "voice_engine": engine,
            "video": str(video_path), "thumbnail": str(thumb), "script": str(script_path),
            "metadata": meta, "checks": report}
