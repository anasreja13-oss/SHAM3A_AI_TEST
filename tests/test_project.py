import importlib
import py_compile
from datetime import datetime, timezone

import pytest
import yaml

import config
from core import timeutil
from core.settings import SettingsError, validate

ROOT = config.ROOT


def test_structure_and_assets():
    for folder in ("core", "content", "audio", "visual", "video", "database", "config", "assets/fonts"):
        assert (ROOT / folder).is_dir(), folder
    assert len(list((ROOT / "assets/music").glob("*.ogg"))) == 6
    assert len(list((ROOT / "assets/sound_effects").glob("*.ogg"))) == 12


def test_all_python_compiles_and_imports():
    for path in ROOT.rglob("*.py"):
        py_compile.compile(str(path), doraise=True)
    for name in ("core.pipeline", "audio.synth", "video.renderer", "edge_tts", "PIL", "numpy"):
        importlib.import_module(name)


def test_settings_validation(settings):
    bad = {**settings, "video_type": "medium"}
    with pytest.raises(SettingsError):
        validate(bad)


def test_workflows_are_valid_yaml():
    files = list((ROOT / ".github/workflows").glob("*.yml"))
    assert len(files) == 1
    data = yaml.safe_load(files[0].read_text(encoding="utf-8"))
    assert data["jobs"] and data["permissions"] and data[True]["schedule"]  # YAML reads `on` as True


def test_morocco_time(settings):
    at = datetime(2026, 12, 23, 17, 7, tzinfo=timezone.utc)
    assert timeutil.publish_moment(settings, at).utcoffset().total_seconds() == 0
    assert timeutil.seconds_to_wait(settings, at) == 53 * 60
    ramadan = datetime(2027, 2, 20, 18, 0, tzinfo=timezone.utc)
    assert timeutil.publish_moment(settings, ramadan).astimezone(timezone.utc).hour == 18
    assert timeutil.seconds_to_wait(settings, ramadan) == 0
    assert timeutil.seconds_to_wait(settings, datetime(2027, 1, 1, 3, 0, tzinfo=timezone.utc)) == 0
