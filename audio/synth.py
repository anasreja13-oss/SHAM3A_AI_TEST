"""Original music and sound effects synthesised from scratch (no samples, CC0)."""
import subprocess
from pathlib import Path

import numpy as np

RATE = 44100


def note(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def tone(freq, seconds, harmonics=(1.0, 0.3, 0.1), attack=0.01, decay=3.0):
    t = np.arange(int(RATE * seconds)) / RATE
    wave = sum(a * np.sin(2 * np.pi * freq * (i + 1) * t) for i, a in enumerate(harmonics))
    env = np.minimum(1, t / attack) * np.exp(-decay * t)
    env *= np.minimum(1, (seconds - t) / 0.02)
    return wave * env


def noise_sweep(seconds, rising=True, seed=1):
    n = int(RATE * seconds)
    noise = np.random.default_rng(seed).uniform(-1, 1, n)
    window = np.linspace(60, 4, n) if rising else np.linspace(4, 60, n)
    csum = np.concatenate([[0], np.cumsum(noise)])
    idx = np.arange(n)
    low = np.maximum(0, idx - window.astype(int))
    smooth = (csum[idx + 1] - csum[low]) / (idx - low + 1)
    return smooth * np.sin(np.linspace(0, np.pi, n)) * 3


def place(target, clip, at):
    start = int(at * RATE) % len(target)
    idx = (start + np.arange(len(clip))) % len(target)  # wraps, so loops are seamless
    np.add.at(target, idx, clip)


# name: (bpm, chords, arpeggio pattern, percussion level, pad level)
TRACKS = {
    "numbers": (112, [(57, 60, 64), (53, 57, 60), (55, 59, 62), (52, 55, 59)], (0, 1, 2, 1), 0.5, 0.10),
    "riddle": (78, [(50, 53, 57), (46, 50, 53), (48, 52, 55), (45, 49, 52)], (0, 2, 1, 2), 0.0, 0.18),
    "quiz": (100, [(60, 64, 67), (57, 60, 64), (53, 57, 60), (55, 59, 62)], (0, 1, 2, 1), 0.35, 0.12),
    "odd_one": (120, [(62, 65, 69), (60, 64, 67), (58, 62, 65), (57, 61, 64)], (2, 0, 1, 0), 0.45, 0.08),
    "cipher": (92, [(52, 55, 59), (48, 52, 55), (50, 54, 57), (47, 50, 54)], (0, 0, 2, 1), 0.3, 0.16),
    "thinking": (60, [(45, 52, 57), (44, 51, 56)], (0, 2), 0.25, 0.22),
}


def music(name):
    bpm, chords, pattern, perc, pad = TRACKS[name]
    beat = 60 / bpm
    out = np.zeros(int(RATE * beat * 4 * len(chords)))
    for bar, chord in enumerate(chords):
        base = bar * 4 * beat
        for m in chord:
            t = np.arange(int(RATE * 4 * beat)) / RATE
            swell = np.sin(np.pi * t / (4 * beat)) ** 0.6
            place(out, pad * swell * np.sin(2 * np.pi * note(m) * t), base)
        place(out, 0.25 * tone(note(chord[0] - 12), beat * 2, decay=2.0), base)
        place(out, 0.2 * tone(note(chord[0] - 12), beat * 2, decay=2.0), base + 2 * beat)
        for step in range(8):
            m = chord[pattern[step % len(pattern)]] + 12
            place(out, 0.14 * tone(note(m), beat / 2, decay=7.0), base + step * beat / 2)
        for b in range(4):
            if perc:
                place(out, perc * 0.35 * tone(70, 0.18, (1.0,), 0.002, 22), base + b * beat)
                place(out, perc * 0.05 * noise_sweep(0.05, seed=b), base + (b + 0.5) * beat)
    return out


def effect(name):
    if name == "correct":
        clip = np.zeros(int(RATE * 1.1))
        for i, m in enumerate((72, 76, 79, 84)):
            place(clip, tone(note(m), 0.6, decay=5) * 0.5, i * 0.09)
    elif name == "wrong":
        clip = np.concatenate([tone(note(50), 0.18, (1, .6, .4, .3), decay=4),
                               tone(note(45), 0.35, (1, .6, .4, .3), decay=4)])
    elif name == "tick":
        clip = tone(1500, 0.07, (1.0, 0.2), 0.001, 60)
    elif name == "final_tick":
        clip = tone(2000, 0.12, (1.0, 0.3), 0.001, 30)
    elif name == "transition":
        clip = noise_sweep(0.45, True, 7)
    elif name == "intro":
        clip = np.zeros(int(RATE * 1.3))
        for i, m in enumerate((60, 67, 72, 76)):
            place(clip, tone(note(m), 0.8, decay=3) * 0.4, i * 0.12)
    elif name == "outro":
        clip = np.zeros(int(RATE * 1.8))
        for i, m in enumerate((79, 76, 72, 67, 72)):
            place(clip, tone(note(m), 0.9, decay=3) * 0.35, i * 0.15)
    elif name.startswith("alert_"):
        base = {"numbers": 81, "riddle": 69, "quiz": 76, "odd_one": 84, "cipher": 64}[name[6:]]
        clip = np.concatenate([tone(note(base), 0.14, decay=8), tone(note(base + 7), 0.3, decay=8)])
    else:
        raise ValueError(name)
    return clip


EFFECTS = ["correct", "wrong", "tick", "final_tick", "transition", "intro", "outro",
           "alert_numbers", "alert_riddle", "alert_quiz", "alert_odd_one", "alert_cipher"]


def write(path, samples):
    peak = np.max(np.abs(samples))
    data = (samples / peak * 0.85 * 32767).astype(np.int16).tobytes()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1",
                    "-i", "-", "-c:a", "libvorbis", "-q:a", "4", str(path)], input=data, check=True)


def ensure_all(assets):
    made = 0
    jobs = [(Path(assets) / "music" / f"{n}.ogg", music, n) for n in TRACKS]
    jobs += [(Path(assets) / "sound_effects" / f"{n}.ogg", effect, n) for n in EFFECTS]
    for path, maker, name in jobs:
        if not path.exists() or path.stat().st_size < 500:
            write(path, maker(name))
            made += 1
    return made
