"""Score only anonymous token streams and cuts. No corpus or answer imports."""

from collections import Counter
from fractions import Fraction
import hashlib
from itertools import chain
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[3]
BULK = ROOT / "generated/work_W409"


def unpack(bodies, no_cut=False):
    out = []
    for tape, ends in bodies:
        if no_cut:
            ends = [*range(5, len(tape), 5), len(tape)]
        start = 0
        for end in ends:
            assert start < end <= len(tape)
            out.append(tape[start:end])
            start = end
        assert start == len(tape)
    return out


def train_rank(words, side):
    position = (0, -1)[side]
    weights = {}
    disqualified = set()
    for word in words:
        if len(word) >= 3:
            edge = word[position]
            weights[edge] = weights.get(edge, 1) * len(word)
            disqualified.update(word[1:] if side == 0 else word[:-1])
    # Iteration is first edge occurrence. For a qualified label this is also
    # its first occurrence anywhere in the training words being analyzed.
    candidates = [label for label in weights if label not in disqualified]
    return sorted(candidates, key=weights.__getitem__, reverse=True)[:8]


def upper_tail(observed, fractions):
    coefficients = [1]
    denominator = 1
    for favorable, slots in fractions:
        if favorable == 0:
            continue
        unfavorable = slots - favorable
        next_coefficients = [0] * (len(coefficients) + 1)
        for hits, weight in enumerate(coefficients):
            next_coefficients[hits] += weight * unfavorable
            next_coefficients[hits + 1] += weight * favorable
        coefficients = next_coefficients
        denominator *= slots
    return Fraction(sum(coefficients[observed:]), denominator)


def holdout(words, side, ranking):
    selected = set(ranking)
    position = (0, -1)[side]
    tested = [word for word in words if len(word) >= 3]
    tally = [(sum(label in selected for label in word), len(word)) for word in tested]
    total = sum(favorable for favorable, _ in tally)
    hits = Counter(word[position] for word in tested if word[position] in selected)
    observed = sum(hits.values())
    tail = upper_tail(observed, tally)
    return {"rank": ranking, "hits": dict(hits), "total": total,
            "tail": [tail.numerator, tail.denominator],
            "call": observed >= 2 and 5 * observed >= 4 * total and tail <= Fraction(1, 40)}


def evaluate(bodies):
    assert len(bodies) == 9
    train = unpack(bodies[:6])
    training_freq = Counter(chain.from_iterable(train))
    frequency_rank = sorted(training_freq, key=training_freq.__getitem__)
    cuts_rank = [train_rank(train, side) for side in range(2)]
    no_cut_train = unpack(bodies[:6], no_cut=True)
    no_cut_rank = [train_rank(no_cut_train, side) for side in range(2)]
    test = unpack(bodies[6:])
    no_cut_test = unpack(bodies[6:], no_cut=True)
    return {
        "edges": [holdout(test, side, ranking) for side, ranking in enumerate(cuts_rank)],
        "no_cut": [holdout(no_cut_test, side, ranking) for side, ranking in enumerate(no_cut_rank)],
        "frequency": [holdout(test, side, frequency_rank[:8]) for side in range(2)],
        "frequency_counts": dict(training_freq),
    }


def seal(bulk, name):
    inputs = bulk / f"{name}_views.json"
    output = bulk / f"{name}_scores.json"
    receipt = bulk / f"{name}_seal.json"
    assert not output.exists() and not receipt.exists()
    blob = inputs.read_bytes()
    scores = {ticket: evaluate(bodies) for ticket, bodies in json.loads(blob).items()}
    payload = (json.dumps(scores, separators=(",", ":")) + "\n").encode()
    output.write_bytes(payload)
    pins = {"views_sha256": hashlib.sha256(blob).hexdigest(), "scores_sha256": hashlib.sha256(payload).hexdigest(),
            "scorer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "tickets": len(scores)}
    receipt.write_text(json.dumps(pins, indent=2) + "\n", encoding="utf-8")
    print(f"sealed {len(scores)} predictions: {pins['scores_sha256']}")


if __name__ == "__main__":
    seal(BULK, sys.argv[1] if len(sys.argv) > 1 else "primary")
