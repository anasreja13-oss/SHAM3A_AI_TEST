import wave

import numpy as np
import pytest

from audio import audio_manager, synth
from audio.tts_engine import Narrator
from core import pipeline
from database.database import Database
from video.export import VideoCheckError, verify


def fake_audio(path, seconds=1.0):
    t = np.arange(int(44100 * seconds)) / 44100
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(44100)
        w.writeframes((np.sin(2 * np.pi * 300 * t) * 12000).astype(np.int16).tobytes())


def test_all_sounds_decode():
    files = list((pipeline.ASSETS).rglob("*.ogg"))
    assert len(files) == 18
    for f in files:
        assert np.abs(audio_manager.decode(f)).max() > 0.3, f.name


def test_synth_rebuilds_missing(tmp_path):
    assert synth.ensure_all(tmp_path) == 18 and synth.ensure_all(tmp_path) == 0


def test_tts_falls_back_to_offline_voice(tmp_path, settings, log, monkeypatch):
    from audio import tts_engine
    def down(*_):
        raise ConnectionError("offline")
    monkeypatch.setattr(tts_engine, "_edge", down)
    paths, engine = Narrator(settings["voice"], log, sleep=lambda _: None).narrate(["مرحبا بكم في قناة شمعة", ""], tmp_path)
    assert engine == "espeak-ng" and paths[0].stat().st_size > 1000 and paths[1] is None


def test_real_video_is_produced_and_checked(tmp_path, settings, log, monkeypatch):
    def narrate(self, texts, folder):
        folder.mkdir(parents=True, exist_ok=True)
        out = []
        for i, text in enumerate(texts):
            if text:
                fake_audio(folder / f"{i}.wav")
            out.append(folder / f"{i}.wav" if text else None)
        return out, "test-tone"
    monkeypatch.setattr(Narrator, "narrate", narrate)
    small = {**settings, "short": {**settings["short"], "width": 360, "height": 640, "think_seconds": 3}}
    db = Database(tmp_path / "s.sqlite3")
    result = pipeline.produce(small, db, "t1", "2027-01-05", tmp_path, log, "short", "numbers")
    assert result["checks"]["width"] == 360 and db.video("t1")["status"] == "rendered"
    assert len(db.seen()[0]) == 1
    with pytest.raises(VideoCheckError):
        verify(result["video"], 1080, 1920, 10, 180)
    broken = tmp_path / "broken.mp4"
    broken.write_bytes(b"x" * 100)
    with pytest.raises(VideoCheckError):
        verify(broken, 360, 640, 10, 180)
    db.close()
