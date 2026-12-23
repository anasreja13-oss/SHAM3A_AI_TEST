"""Independent answer verification and quality checks."""
from .challenge_manager import shift


def sequence_predictions(seq):
    """Every simple rule that fits the shown terms, with the next term each predicts."""
    preds = set()
    diffs = [b - a for a, b in zip(seq, seq[1:])]
    if len(set(diffs)) == 1:
        preds.add(seq[-1] + diffs[0])
    if all(seq) and all(b % a == 0 for a, b in zip(seq, seq[1:])):
        ratios = {b // a for a, b in zip(seq, seq[1:])}
        if len(ratios) == 1:
            preds.add(seq[-1] * ratios.pop())
    if all(seq[i] == seq[i - 1] + seq[i - 2] for i in range(2, len(seq))):
        preds.add(seq[-1] + seq[-2])
    second = [b - a for a, b in zip(diffs, diffs[1:])]
    if second and len(set(second)) == 1:
        preds.add(seq[-1] + diffs[-1] + second[0])
    return preds


def validate(challenge, bank):
    """Return a list of problems; an empty list means the challenge is accepted."""
    problems = []
    answer, options, kind = challenge["answer"], challenge["options"], challenge["type"]
    if len(set(options)) != len(options):
        problems.append("duplicate options")
    if options.count(answer) != 1:
        problems.append("answer must appear exactly once")
    if len(challenge["question"]) > 120 or any(len(o) > 45 for o in options):
        problems.append("text too long for the screen")
    data = challenge["data"]
    if kind == "numbers":
        if sequence_predictions(data["sequence"]) != {int(answer)}:
            problems.append("sequence answer is wrong or ambiguous")
    elif kind == "cipher":
        if shift(data["coded"], -data["step"]) != answer:
            problems.append("cipher does not decode to the answer")
    elif kind == "odd_one":
        cats = bank["categories"]
        if answer in cats[data["main"]] or any(o not in cats[data["main"]] for o in options if o != answer):
            problems.append("odd-one-out is ambiguous")
    else:
        row = next((r for r in bank[kind] if r["id"] == data["bank_id"]), None)
        if row is None or row["answer"] != answer:
            problems.append("answer differs from the reviewed bank")
    return problems
