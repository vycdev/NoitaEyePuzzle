"""Fit dispersed escapes without training or withheld physical copy intervals."""

from collections import defaultdict
from functools import lru_cache
from itertools import combinations
import sys
import time

from carrier import ARMS, REFERENCE, generate, test
from common import CASES, GENERATED, LABELS, case_directory, dump, load, sha
from offset import signature


EXPERIMENT = "unregistered"
BASE = GENERATED / EXPERIMENT
TRAINING = BASE / "unregistered_learned.json"
PREDICTIONS = BASE / "unregistered_predicted.json"
RADIX = 257
MASK = (1 << 64) - 1


@lru_cache(maxsize=None)
def hash_powers(width):
    return [pow(RADIX, j, MASK + 1) for j in range(width)]


def rolling(values, width):
    """Fixed-width polynomial hashes of the within-window predecessor distances."""
    if len(values) < width:
        return []
    previous = [-1] * len(values)
    following = [-1] * len(values)
    last = [-1] * len(LABELS)
    for i, glyph in enumerate(values):
        p = last[glyph]
        previous[i] = p
        if p >= 0:
            following[p] = i
        last[glyph] = i
    powers = hash_powers(width)
    h = 0
    for i in range(width):
        digit = i - previous[i] if previous[i] >= 0 else 0
        h = (h * RADIX + digit) & MASK
    result = [h]
    for entered in range(width, len(values)):
        left = entered - width
        later = following[left]
        # The dropped position had distance zero. Its next occurrence loses its
        # predecessor if that occurrence stays in the window.
        if left < later < entered:
            h -= (later - left) * powers[entered - 1 - later]
        digit = entered - previous[entered] if previous[entered] > left else 0
        h = (h * RADIX + digit) & MASK
        result.append(h)
    return result


def indexed(glyphs):
    result = [[] for _ in LABELS]
    for i, glyph in enumerate(glyphs):
        result[glyph].append(i)
    return result


def deleted_blocks(index, pool, size):
    positions = sorted(index[pool[0]] + index[pool[1]] + index[pool[2]])
    removed = []
    i = 0
    while i < len(positions):
        start = positions[i]
        j = i + 1
        while j < len(positions) and positions[j] == positions[j - 1] + 1:
            j += 1
        run = j - i
        finish = start + 2 * run
        next_marker = positions[j] if j < len(positions) else size
        if run > 4 or finish > next_marker:
            return None
        removed.append((start, finish))
        i = j
    return tuple(removed)


def window_starts(gaps, length, width):
    for i in range(len(gaps) - 1):
        previous = gaps[i - 1] if i else 0
        following = gaps[i + 2] if i + 2 < len(gaps) else length
        lowest = max(0, previous, gaps[i + 1] - width + 1)
        highest = min(length - width, following - width, gaps[i] - 1)
        yield from range(lowest, highest + 1)


def make_banker(body):
    glyphs = bytes(body["glyphs"])
    width = body["width"]

    @lru_cache(maxsize=1024)
    def bank(blocks):
        if blocks is None or len(blocks) < 2:
            return b"", {}
        pieces, gaps = [], []
        previous, removed = 0, 0
        for start, end in blocks:
            pieces.append(glyphs[previous:start])
            gaps.append(start - removed)
            removed += end - start
            previous = end
        pieces.append(glyphs[previous:])
        clean = b"".join(pieces)
        starts = list(window_starts(gaps, len(clean), width))
        if not starts:
            return b"", {}
        windows = defaultdict(list)
        hashes = rolling(clean, width)
        for start in starts:
            windows[hashes[start]].append(start)
        return clean, windows

    return bank


def match_score(bank_a, bank_b, width):
    a, left = bank_a
    b, right = bank_b
    best = 0
    for key in left.keys() & right.keys():
        for i in left[key]:
            v = a[i:i + width]
            s = signature(v)
            if any(signature(b[j:j + width]) == s for j in right[key]):
                best = max(best, len(set(v)))
    return best


def learn_panel(panel):
    indexes = [indexed(body["glyphs"]) for body in panel]
    banks = [make_banker(body) for body in panel[:6]]
    rows = []
    attempts = [0, 0, 0]
    for pool in combinations(LABELS, 3):
        points = 0
        for check, i in enumerate((4, 2, 0)):
            aa = deleted_blocks(indexes[i], pool, len(panel[i]["glyphs"]))
            bb = deleted_blocks(indexes[i + 1], pool, len(panel[i + 1]["glyphs"]))
            if aa is None or bb is None or len(aa) < 2 or len(bb) < 2:
                break
            score = match_score(banks[i](aa), banks[i + 1](bb), panel[i]["width"])
            if not score:
                break
            attempts[check] += 1
            points += score
        else:
            if deleted_blocks(indexes[6], pool, len(panel[6]["glyphs"])) is not None:
                rows.append([pool, points])
    best = max((points for _, points in rows), default=0)
    tops = [pool for pool, points in rows if points == best]
    return {"rows": rows, "winner": tops[0] if len(tops) == 1 else None,
            "ties": len(tops), "best": best, "pair_matches": attempts}


def learn():
    out = []
    start = time.monotonic()
    for case in range(CASES):
        path = case_directory(EXPERIMENT, "training", case)
        out.append({arm: learn_panel(load(path / f"{arm}.json")) for arm in ARMS})
        if (case + 1) % 4 == 0:
            print(f"unregistered learn: {case + 1}/{CASES} pairs in {time.monotonic() - start:.1f}s", flush=True)
    return out


def predict():
    chosen, reference = load(TRAINING), load(REFERENCE)
    rows = []
    for case in range(CASES):
        path = case_directory(EXPERIMENT, "withheld", case)
        arm_results = {}
        for arm in ARMS:
            bodies = load(path / f"{arm}.json")
            pool = chosen[case][arm]["winner"]
            width = bodies[0]["width"]
            membership = reference[str(width)]["patterns"]
            arm_results[arm] = {mode: test(bodies, pool, mode, membership, 27 + case)
                                for mode in ("linked", "constant")}
        rows.append(arm_results)
    return {"training_sha256": sha(TRAINING), "reference_sha256": sha(REFERENCE), "cases": rows}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ("generate", "learn", "predict"):
        raise SystemExit("usage: unregistered.py generate|learn|predict")
    action = sys.argv[1]
    t0 = time.monotonic()
    if action == "generate":
        generate(EXPERIMENT, CASES, (2, 12, 22), 27, expose_training_spans=False)
        path = BASE / "manifest.json"
    elif action == "learn":
        dump(TRAINING, learn())
        path = TRAINING
    else:
        dump(PREDICTIONS, predict())
        path = PREDICTIONS
    print(f"unregistered {action}: {time.monotonic() - t0:.3f}s, SHA-256 {sha(path)}")


if __name__ == "__main__":
    main()
