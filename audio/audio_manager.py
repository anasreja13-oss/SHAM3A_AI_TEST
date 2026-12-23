"""Sample-accurate mix of narration, music (with ducking) and effects."""
import subprocess
import wave
from pathlib import Path

import numpy as np

RATE = 44100


def decode(path):
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(path), "-f", "f32le", "-ac", "1",
                          "-ar", str(RATE), "-"], check=True, capture_output=True).stdout
    samples = np.frombuffer(out, np.float32)
    if not len(samples):
        raise ValueError(f"empty audio: {path}")
    return samples


def add(track, clip, at, gain):
    start = int(at * RATE)
    end = min(len(track), start + len(clip))
    if end > start:
        track[start:end] += clip[:end - start] * gain


def looped(clip, length):
    return np.tile(clip, length // len(clip) + 1)[:length]


def mix(timeline, kind, assets, settings, out_path):
    """timeline: list of dicts with start, duration, kind, voice (path or None)."""
    assets = Path(assets)
    levels = settings["audio"]
    total = timeline[-1]["start"] + timeline[-1]["duration"]
    length = int(total * RATE)
    voice, effects = np.zeros(length, np.float32), np.zeros(length, np.float32)
    music = looped(decode(assets / "music" / f"{kind}.ogg"), length).copy()
    thinking = looped(decode(assets / "music" / "thinking.ogg"), length)
    gain = np.full(length, levels["music_volume"], np.float32)
    cache = {}

    def sfx(name, at, scale=1.0):
        if name not in cache:
            cache[name] = decode(assets / "sound_effects" / f"{name}.ogg")
        add(effects, cache[name], at, levels["sfx_volume"] * scale)

    for scene in timeline:
        start, dur = scene["start"], scene["duration"]
        a, b = int(start * RATE), min(length, int((start + dur) * RATE))
        if scene["voice"]:
            clip = decode(scene["voice"])
            add(voice, clip, start + 0.3, levels["voice_volume"])
            gain[a + int(0.2 * RATE):min(b, a + int(0.4 * RATE) + len(clip))] = levels["music_ducked_volume"]
        if scene["kind"] == "intro":
            sfx("intro", start)
        elif scene["kind"] == "question":
            sfx("transition", start, 0.7)
            sfx(f"alert_{kind}", start + 0.1, 0.6)
        elif scene["kind"] == "countdown":
            music[a:b] = thinking[:b - a]
            seconds = int(round(dur))
            for i in range(seconds):
                sfx("final_tick" if i >= seconds - 3 else "tick", start + i)
        elif scene["kind"] == "reveal":
            if kind == "odd_one":
                sfx("wrong", start, 0.5)
                sfx("correct", start + 0.55)
            else:
                sfx("correct", start)
        elif scene["kind"] == "outro":
            sfx("outro", start)
    ramp = int(0.15 * RATE)
    csum = np.cumsum(np.concatenate([np.full(ramp, gain[0]), gain]), dtype=np.float64)
    gain = ((csum[ramp:] - csum[:-ramp]) / ramp).astype(np.float32)
    fade = min(RATE, length)
    gain[-fade:] *= np.linspace(1, 0, fade, dtype=np.float32)
    total_mix = np.clip(voice + effects + music * gain, -1, 1)
    with wave.open(str(out_path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(RATE)
        handle.writeframes((total_mix * 32767).astype(np.int16).tobytes())
    return total
