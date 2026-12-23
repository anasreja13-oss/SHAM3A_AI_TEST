"""Chooses the format and type of the day and collects unused, verified challenges."""
import random
from datetime import date

from . import challenge_manager, content_validator
from .duplicate_detector import fingerprint


def choose_format(settings, day):
    if settings["video_type"] != "auto":
        return settings["video_type"]
    n = settings.get("long_every_n_days", 0)
    return "long" if n and date.fromisoformat(day).toordinal() % n == 0 else "short"


def type_order(settings, day):
    types = settings["challenge_types"]
    start = date.fromisoformat(day).toordinal() % len(types)
    return types[start:] + types[:start]


def generate(settings, day, seen, used_ids, fmt=None, kind=None, seed=None):
    """Return (format, type, challenges). Falls back to another type when a bank runs out."""
    fmt = fmt or choose_format(settings, day)
    count = settings[fmt]["questions"]
    bank = challenge_manager.load_bank()
    rng = random.Random(seed if seed is not None else f"{day}:{len(seen)}")
    for candidate in ([kind] if kind else type_order(settings, day)):
        picked, prints, ids = [], set(seen), set(used_ids)
        for _ in range(count * 60):
            try:
                challenge = challenge_manager.build(candidate, rng, bank, ids)
            except challenge_manager.BankExhausted:
                break
            mark = fingerprint(challenge)
            if mark in prints or content_validator.validate(challenge, bank):
                if "bank_id" in challenge["data"]:
                    ids.add(challenge["data"]["bank_id"])
                continue
            challenge["fingerprint"] = mark
            prints.add(mark)
            ids.add(challenge["data"].get("bank_id"))
            picked.append(challenge)
            if len(picked) == count:
                return fmt, candidate, picked
    raise RuntimeError("لا توجد أسئلة جديدة كافية: أضف أسئلة إلى data/challenges.json")
