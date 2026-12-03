"""Check the registered Eye passage pairs under one fixed B3 convention."""

import csv
import hashlib
import io
import json
import random
import re
import sys
import time
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ATLAS = "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
TRIGRAMS = "data/derived/trigrams.csv"
MESSAGES = "data/derived/messages.json"
BODIES = {
    "east1": "E1", "west1": "W1", "east2": "E2", "west2": "W2", "east3": "E3",
    "west3": "W3", "east4": "E4", "west4": "W4", "east5": "E5",
}
BODY_LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
SEED = 5202142
NULLS = 199

# Each entry gives the crossing sign and its action on an endpoint position.
CROSSINGS = (
    (0, (0, 1, 2)),
    (1, (1, 0, 2)),
    (1, (0, 2, 1)),
    (-1, (1, 0, 2)),
    (-1, (0, 2, 1)),
)


@dataclass(frozen=True)
class Window:
    body: str
    start: int
    stop: int

    def digits(self, bodies, order):
        return tuple(
            bodies[self.body][i] for i in order[self.body]
            if 3 * self.start <= i < 3 * self.stop
        )


def load_pairs(atlas):
    pairs = {}
    for line in atlas.splitlines():
        if not re.match(r"^\| P\d\d \| [EW]\d \[", line):
            continue
        _, pair_id, intervals, offset, length, *_ = (cell.strip() for cell in line.split("|"))
        left_body, left_start, left_stop, right_body, right_start, right_stop = re.fullmatch(
            r"([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)", intervals
        ).groups()
        left = Window(left_body, int(left_start), int(left_stop))
        right = Window(right_body, int(right_start), int(right_stop))
        assert pair_id not in pairs
        assert left.stop - left.start == right.stop - right.start == int(length)
        assert right.start - left.start == int(offset)
        pairs[pair_id] = (left, right)
    assert list(pairs) == [f"P{i:02}" for i in range(1, 19)]
    return pairs


def load_bodies(csv_text, json_text):
    csv_glyphs = {name: [] for name in BODIES}
    for row in csv.DictReader(io.StringIO(csv_text)):
        glyphs = csv_glyphs[row["message"]]
        digits = row["digits_base5"]
        assert len(digits) == 3 and set(digits) <= set("01234")
        assert int(row["value"]) == int(digits, 5)
        assert int(row["index"]) == len(glyphs)
        glyphs.append(tuple(map(int, digits)))

    corpus = json.loads(json_text)
    assert corpus["orientation_labels"] == ["center", "up", "right", "down", "left"]
    assert set(corpus["messages"]) == set(BODIES)
    bodies = {}
    for (name, short), expected in zip(BODIES.items(), BODY_LENGTHS):
        message = corpus["messages"][name]
        glyphs = csv_glyphs[name]
        assert len(glyphs) == len(message["trigrams"]) == len(message["values"]) == expected + 1
        for i, (digits, glyph) in enumerate(zip(glyphs, message["trigrams"])):
            physical = tuple(message["rows"][r][c] for r, c in glyph["coordinates"])
            assert digits == tuple(glyph["digits"]) == physical
            assert i == glyph["index"]
            assert 25 * physical[0] + 5 * physical[1] + physical[2] == message["values"][i]
        assert message["values"][1] == 66
        bodies[short] = tuple(digit for glyph in glyphs[1:] for digit in glyph)
    return bodies


def cycle_type(endpoint):
    unvisited = set(range(3))
    lengths = []
    while unvisited:
        strand = min(unvisited)
        length = 0
        while strand in unvisited:
            unvisited.remove(strand)
            length += 1
            strand = endpoint[strand]
        lengths.append(length)
    return tuple(sorted(lengths))


def invariants(digits):
    endpoint = (0, 1, 2)
    exponent = 0
    for digit in digits:
        sign, crossing = CROSSINGS[digit]
        exponent += sign
        endpoint = tuple(crossing[slot] for slot in endpoint)
    return exponent, endpoint, cycle_type(endpoint)


def strand_replay(digits, directions):
    # Track the top label at each bottom slot, independently of CROSSINGS.
    at_slot = [0, 1, 2]
    for digit in digits:
        if digit in (1, 3):
            at_slot[0], at_slot[1] = at_slot[1], at_slot[0]
        elif digit in (2, 4):
            at_slot[1], at_slot[2] = at_slot[2], at_slot[1]
    exponent = directions[1] + directions[2] - directions[3] - directions[4]
    fixed = sum(i == label for i, label in enumerate(at_slot))
    cycles = {3: (1, 1, 1), 1: (1, 2), 0: (3,)}[fixed]
    return exponent, tuple(at_slot.index(i) for i in range(3)), cycles


def summarize(digits):
    counts = Counter(digits)
    directions = tuple(counts[i] for i in range(5))
    exponent, endpoint, cycles = invariants(digits)
    assert (exponent, endpoint, cycles) == strand_replay(digits, directions)
    assert (exponent % 2 == 1) == (cycles == (1, 2))
    return {"exponent": exponent, "endpoint": endpoint, "cycles": cycles, "counts": directions}


def agreements(left, right):
    return left["exponent"] == right["exponent"], left["cycles"] == right["cycles"]


def hand_controls():
    cancel = summarize((1, 3, 0, 2, 4))
    base = summarize((1,))
    conjugate = summarize((1, 2, 1, 4, 3))
    changed = summarize((1, 2, 1, 4, 3, 1, 1))
    straight = summarize((0, 0))
    mixed = summarize((1, 4))
    assert (cancel["exponent"], cancel["endpoint"]) == (0, (0, 1, 2))
    assert (base["exponent"], base["endpoint"]) == (1, (1, 0, 2))
    assert (conjugate["exponent"], conjugate["endpoint"]) == (1, (0, 2, 1))
    assert agreements(base, conjugate) == (True, True)
    assert changed["exponent"] == 3 and changed["endpoint"] == conjugate["endpoint"]
    assert agreements(conjugate, changed) == (False, True)
    assert mixed["endpoint"] == (2, 0, 1)
    assert agreements(straight, mixed) == (True, False)
    return {
        "cancellation": cancel,
        "conjugation": [base, conjugate],
        "changed_exponent": changed,
        "changed_cycle_type": [straight, mixed],
    }


def equality_pattern(digits):
    names = {}
    glyphs = zip(digits[::3], digits[1::3], digits[2::3])
    return tuple(names.setdefault(glyph, len(names)) for glyph in glyphs)


def collect(bodies, pairs):
    order = {body: list(range(len(digits))) for body, digits in bodies.items()}
    windows = list(dict.fromkeys(window for pair in pairs.values() for window in pair))
    real_digits = {window: window.digits(bodies, order) for window in windows}
    for window, digits in real_digits.items():
        assert 0 <= window.start < window.stop <= len(bodies[window.body]) // 3
        assert len(digits) == 3 * (window.stop - window.start)
    for left, right in pairs.values():
        assert equality_pattern(real_digits[left]) == equality_pattern(real_digits[right])

    observed = {window: summarize(digits) for window, digits in real_digits.items()}
    rows = {}
    for pair_id, (left, right) in pairs.items():
        exponent_equal, cycles_equal = agreements(observed[left], observed[right])
        rows[pair_id] = {
            "left": vars(left) | observed[left],
            "right": vars(right) | observed[right],
            "exponent_equal": exponent_equal,
            "cycles_equal": cycles_equal,
            "joint": exponent_equal and cycles_equal,
        }

    rng = random.Random(SEED)
    scores = []
    for _ in range(NULLS):
        order = {body: list(range(len(digits))) for body, digits in bodies.items()}
        for indices in order.values():
            rng.shuffle(indices)
        shuffled = {window: summarize(window.digits(bodies, order)) for window in windows}
        assert all(shuffled[w]["counts"] == observed[w]["counts"] for w in windows)
        scores.append(sum(all(agreements(shuffled[l], shuffled[r])) for l, r in pairs.values()))
    score = sum(row["joint"] for row in rows.values())
    exceedances = sum(null >= score for null in scores)
    return {
        "pairs": rows,
        "distinct_windows": len(windows),
        "observed_joint": score,
        "null_seed": SEED,
        "null_scores": scores,
        "null_histogram": dict(sorted(Counter(scores).items())),
        "null_at_least_observed": exceedances,
        "inclusive_upper_tail": (1 + exceedances) / (NULLS + 1),
    }


def main():
    start = time.monotonic()
    controls = hand_controls()
    inputs = {path: (ROOT / path).read_bytes() for path in (ATLAS, TRIGRAMS, MESSAGES)}
    pairs = load_pairs(inputs[ATLAS].decode())
    bodies = load_bodies(inputs[TRIGRAMS].decode(), inputs[MESSAGES].decode())
    result = collect(bodies, pairs)
    result.update(
        controls=controls,
        input_sha256={path: hashlib.sha256(data).hexdigest() for path, data in inputs.items()},
        body_lengths={name: len(digits) // 3 for name, digits in bodies.items()},
        python=sys.version.split()[0],
        elapsed_seconds=time.monotonic() - start,
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
