"""Logging with secret redaction."""
import logging
import os
import sys
from pathlib import Path

SECRET_NAMES = ("YOUTUBE_CLIENT_ID", "YOUTUBE_CLIENT_SECRET", "YOUTUBE_REFRESH_TOKEN", "GITHUB_TOKEN")


def redact(text):
    for name in SECRET_NAMES:
        value = os.environ.get(name)
        if value:
            text = text.replace(value, "***")
    return text


class RedactingFormatter(logging.Formatter):
    def format(self, record):
        return redact(super().format(record))


def get_logger(log_dir=None):
    logger = logging.getLogger("sham3a")
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        handlers = [logging.StreamHandler(sys.stdout)]
        if log_dir:
            Path(log_dir).mkdir(parents=True, exist_ok=True)
            handlers.append(logging.FileHandler(Path(log_dir) / "sham3a.log", encoding="utf-8"))
        for handler in handlers:
            handler.setFormatter(RedactingFormatter("%(asctime)s %(levelname)s %(message)s"))
            logger.addHandler(handler)
    return logger
