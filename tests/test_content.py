import random

import pytest

from content import challenge_manager as cm
from content import content_validator, idea_generator, script_generator
from content.duplicate_detector import fingerprint, normalize
from core.settings import TYPES


@pytest.mark.parametrize("kind", TYPES)
def test_hundreds_of_challenges_validate(kind):
    bank, rng = cm.load_bank(), random.Random(5)
    for _ in range(400):
        challenge = cm.build(kind, rng, bank)
        assert content_validator.validate(challenge, bank) == [], challenge


@pytest.mark.parametrize("kind", ["numbers", "cipher", "quiz"])
def test_wrong_answer_is_rejected(kind):
    bank = cm.load_bank()
    challenge = cm.build(kind, random.Random(1), bank)
    challenge["answer"] = next(o for o in challenge["options"] if o != challenge["answer"])
    assert content_validator.validate(challenge, bank)


def test_bank_answers_are_unambiguous():
    bank = cm.load_bank()
    for kind in ("quiz", "riddle"):
        assert len({r["question"] for r in bank[kind]}) == len(bank[kind])
        assert len({r["id"] for r in bank[kind]}) == len(bank[kind])


def test_duplicates_are_never_reused(settings):
    seen, ids = set(), set()
    for day in range(1, 29):
        _, _, picked = idea_generator.generate(settings, f"2027-01-{day:02}", seen, ids, fmt="short")
        for ch in picked:
            assert ch["fingerprint"] not in seen
            seen.add(ch["fingerprint"])
            ids.add(ch["data"].get("bank_id"))
    assert normalize("أَهْلاً!") == normalize("اهلا")


def test_exhausted_bank_falls_back(settings):
    ids = {r["id"] for r in cm.load_bank()["riddle"]}
    _, kind, _ = idea_generator.generate({**settings, "challenge_types": ["riddle", "numbers"]},
                                         "2027-01-02", set(), ids, fmt="short")
    assert kind == "numbers"
    with pytest.raises(RuntimeError):
        idea_generator.generate(settings, "2027-01-02", set(), ids, fmt="short", kind="riddle")


@pytest.mark.parametrize("fmt", ["short", "long"])
def test_script_and_metadata(settings, fmt):
    _, kind, picked = idea_generator.generate(settings, "2027-03-05", set(), set(), fmt=fmt)
    scenes = script_generator.build_scenes(kind, picked, fmt, 6)
    assert len(scenes) == 2 + 3 * settings[fmt]["questions"]
    meta = script_generator.build_metadata(kind, picked, fmt, "2027-03-05")
    assert len(meta["title"]) <= 100 and "SH-20270305" in meta["description"]
    assert fingerprint(picked[0]) == picked[0]["fingerprint"]
