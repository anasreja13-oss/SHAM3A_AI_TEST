import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest  # noqa: E402

from core.settings import load_settings  # noqa: E402


@pytest.fixture
def settings():
    return load_settings()


@pytest.fixture
def log():
    return logging.getLogger("test")
