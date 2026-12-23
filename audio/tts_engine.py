"""Arabic narration: Edge-TTS first, espeak-ng (offline) as the fallback."""
import asyncio
import shutil
import subprocess
import time
from pathlib import Path


class TTSError(RuntimeError):
    pass


def _edge(text, path, voice):
    import edge_tts

    async def run():
        await edge_tts.Communicate(text, voice["name"], rate=voice["rate"], pitch=voice["pitch"]).save(str(path))

    asyncio.run(asyncio.wait_for(run(), timeout=60))


def _offline(text, path, voice):
    exe = shutil.which("espeak-ng")
    if not exe:
        raise TTSError("espeak-ng غير مثبت")
    subprocess.run([exe, "-v", voice["offline_voice"], "-s", str(voice["offline_speed"]), "-w", str(path), text],
                   check=True, capture_output=True)


class Narrator:
    """Uses one engine for a whole video so the voice never changes mid-way."""

    def __init__(self, voice, log, sleep=time.sleep):
        self.voice, self.log, self.sleep = voice, log, sleep

    def narrate(self, texts, folder):
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        try:
            return self._all(texts, folder, "edge", self.voice.get("retries", 3)), "edge-tts"
        except TTSError as exc:
            self.log.warning("Edge-TTS غير متاح (%s)؛ الانتقال إلى الصوت البديل", exc)
            return self._all(texts, folder, "offline", 1), "espeak-ng"

    def _all(self, texts, folder, engine, retries):
        paths = []
        for i, text in enumerate(texts):
            if not text:
                paths.append(None)
                continue
            path = folder / f"{i:03}.{'mp3' if engine == 'edge' else 'wav'}"
            for attempt in range(1, retries + 1):
                try:
                    (_edge if engine == "edge" else _offline)(text, path, self.voice)
                    if not path.exists() or path.stat().st_size < 500:
                        raise TTSError("ملف صوتي فارغ")
                    break
                except Exception as exc:  # network and service errors vary widely
                    if attempt == retries:
                        raise TTSError(f"{type(exc).__name__}: {exc}"[:200]) from exc
                    self.sleep(2 ** attempt)
            paths.append(path)
        return paths
