"""Fingerprints that ignore Arabic diacritics, letter variants and punctuation."""
import hashlib
import re


def normalize(text):
    text = re.sub(r"[\u064B-\u0652\u0640]", "", text)
    text = text.translate(str.maketrans("أإآةى", "اااهي"))
    return " ".join(re.sub(r"[^\w]+", " ", text).split()).lower()


def fingerprint(challenge):
    data = challenge["data"]
    if challenge["type"] == "numbers":
        key = f"{data['sequence']}"
    elif challenge["type"] == "cipher":
        key = challenge["answer"]
    elif challenge["type"] == "odd_one":
        key = " ".join(sorted(challenge["options"]))
    else:
        key = challenge["question"]
    return hashlib.sha256(f"{challenge['type']}:{normalize(key)}".encode()).hexdigest()


def is_duplicate(challenge, seen):
    return fingerprint(challenge) in seen
