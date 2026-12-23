"""Builds the five challenge types from the local bank and verifiable generators."""
import json
from pathlib import Path

ALPHABET = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
BANK_PATH = Path(__file__).resolve().parent.parent / "data" / "challenges.json"


class BankExhausted(Exception):
    """No unused question is left for this type."""


def load_bank(path=BANK_PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def shift(word, step):
    return "".join(ALPHABET[(ALPHABET.index(c) + step) % len(ALPHABET)] for c in word)


def _with_options(rng, answer, wrong):
    options = [answer, *wrong]
    rng.shuffle(options)
    return options


def _numbers(rng):
    rule = rng.choice(["arithmetic", "geometric", "squares", "fibonacci", "growing"])
    if rule == "arithmetic":
        start, step = rng.randint(2, 40), rng.randint(3, 17)
        seq = [start + step * i for i in range(6)]
        why = f"نضيف {step} في كل مرة"
    elif rule == "geometric":
        start, ratio = rng.randint(2, 7), rng.choice([2, 3])
        seq = [start * ratio ** i for i in range(6)]
        why = f"نضرب في {ratio} في كل مرة"
    elif rule == "squares":
        start, extra = rng.randint(1, 8), rng.randint(0, 6)
        seq = [(start + i) ** 2 + extra for i in range(6)]
        why = "مربعات أعداد متتالية" + (f" زائد {extra}" if extra else "")
    elif rule == "fibonacci":
        seq = [rng.randint(1, 9), rng.randint(10, 18)]
        while len(seq) < 6:
            seq.append(seq[-1] + seq[-2])
        why = "كل عدد هو مجموع العددين السابقين"
    else:
        seq, gap, grow = [rng.randint(1, 30)], rng.randint(2, 7), rng.randint(2, 5)
        for i in range(5):
            seq.append(seq[-1] + gap + grow * i)
        why = f"الفرق بين الأعداد يزيد بمقدار {grow} كل مرة"
    answer, shown = seq[-1], seq[:-1]
    offset = rng.randint(1, 4)
    wrong = [str(answer + offset), str(answer - offset - 1)]
    return {"question": "ما العدد التالي في المتتالية؟", "items": [str(n) for n in shown] + ["؟"],
            "answer": str(answer), "options": _with_options(rng, str(answer), wrong),
            "explanation": why, "data": {"sequence": shown}}


def _odd_one(rng, bank):
    cats = bank["categories"]
    main, other = rng.sample(sorted(cats), 2)
    odd = rng.choice(cats[other])
    options = _with_options(rng, odd, rng.sample(cats[main], 3))
    return {"question": "ثلاثة من عائلة واحدة، فمن المختلف؟", "items": [], "answer": odd,
            "options": options, "explanation": f"الباقي كلها {main}",
            "data": {"main": main}}


def _cipher(rng, bank):
    word = rng.choice(bank["cipher_words"])
    step = rng.choice([1, 2])
    coded = shift(word, step)
    wrong = rng.sample([w for w in bank["cipher_words"] if w != word and len(w) == len(word)] or
                       [w for w in bank["cipher_words"] if w != word], 2)
    back = "بالحرف الذي يليه" if step == 1 else "بالحرف الذي بعده بمرتبتين"
    return {"question": f"الآلة استبدلت كل حرف {back}. ما الكلمة؟", "items": list(coded),
            "answer": word, "options": _with_options(rng, word, wrong),
            "explanation": "نرجع كل حرف إلى الوراء في الترتيب الأبجدي",
            "data": {"coded": coded, "step": step}}


def _from_bank(rng, rows, used_ids):
    free = [r for r in rows if r["id"] not in used_ids]
    if not free:
        raise BankExhausted
    row = rng.choice(free)
    return {"question": row["question"], "items": [], "answer": row["answer"],
            "options": _with_options(rng, row["answer"], row["wrong"]),
            "explanation": "", "data": {"bank_id": row["id"]}}


def build(kind, rng, bank, used_ids=frozenset()):
    if kind == "numbers":
        challenge = _numbers(rng)
    elif kind == "odd_one":
        challenge = _odd_one(rng, bank)
    elif kind == "cipher":
        challenge = _cipher(rng, bank)
    elif kind in ("quiz", "riddle"):
        challenge = _from_bank(rng, bank[kind], used_ids)
    else:
        raise ValueError(f"unknown challenge type: {kind}")
    challenge["type"] = kind
    return challenge
