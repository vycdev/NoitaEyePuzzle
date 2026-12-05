"""Exhaustive rotation resilience of the matching first/last-block exchange."""
import itertools
import json
import time
from collections import Counter

from screen import RESULTS, circular_no_doubles, no_doubles, utc, write_json


def cut(word, width, offset):
    n = len(word)
    rotated = word[offset:] + word[:offset]
    return [rotated[i:i + width] for i in range(0, n, width)]


def phase_table(word, widths):
    total = Counter(word)
    n = len(word)
    model = {}
    for w in widths:
        k = n // w
        target = {glyph: count // k for glyph, count in total.items()}
        for s in range(w):
            differences = {}
            for block, piece in enumerate(cut(word, w, s)):
                current = Counter(piece)
                delta = {glyph: current[glyph] - count for glyph, count in target.items()
                         if current[glyph] != count}
                if delta:
                    differences[block] = delta
            model[w, s] = differences
    return model


def classify(differences, first, last, a, b):
    if first == last:
        return "preserved" if not differences else None
    if differences.get(first) == {a: 1, b: -1} and differences.get(last) == {a: -1, b: 1}:
        if len(differences) == 2:
            return "created"
    return None


def exhaustive(row):
    n = len(row["positive"])
    word = row["positive"]
    w = row["width"]
    widths = sorted(r["width"] for r in row["positive_menu"] if r["status"] != "gcd")
    phase_rows = phase_table(word, widths)
    counts = Counter()
    witnesses = []
    for first, last in itertools.product(range(1, w), range(n - w + 1, n)):
        a, b = word[first], word[last]
        if a == b:
            continue
        swapped = word.copy()
        swapped[first], swapped[last] = b, a
        if not circular_no_doubles(swapped):
            continue
        assert no_doubles(swapped) and sorted(word) == sorted(swapped)
        counts["exchanges"] += 1
        modes = set()
        offsets = set()
        for (width, phase), differences in phase_rows.items():
            first_block = ((first - phase) % n) // width
            last_block = ((last - phase) % n) // width
            outcome = classify(differences, first_block, last_block, a, b)
            parts = cut(swapped, width, phase)
            target = sorted(parts[0])
            actual = all(sorted(p) == target for p in parts)
            assert bool(outcome) == actual
            counts["phase_tests"] += 1
            if phase == 0:
                assert not actual
            if outcome:
                counts[outcome + "_phase"] += 1
                modes.add(outcome)
                offsets.update(range(phase, n, width))
        if offsets:
            counts["rescued_exchange"] += 1
            counts["rescued_offsets"] += len(offsets)
            counts["mode_" + "_".join(sorted(modes))] += 1
        else:
            counts["never_balanced"] += 1
        if [first, last] == row["exchange"]:
            expected = {i for i, hits in enumerate(row["near_offsets"]) if hits}
            assert offsets == expected
            witnesses.append({"positions": [first, last], "offsets": sorted(offsets)})
    assert len(witnesses) == 1
    return {"k": row["k"], "width": w, "counts": dict(counts), "matched": witnesses[0]}


def main():
    start = utc()
    t0 = time.perf_counter()
    plants = json.loads((RESULTS / "plants.json").read_text())
    output = [exhaustive(row) for row in plants]
    totals = Counter()
    for row in output:
        totals.update(row["counts"])
    write_json("rotations.json", {"utc_start": start, "utc_end": utc(), "rows": output,
                                  "totals": dict(totals), "seconds": time.perf_counter() - t0})
    print(dict(totals))


if __name__ == "__main__":
    main()
