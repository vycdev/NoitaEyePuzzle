"""Outer-fragment extension of the repeated-bag condition, without trimming."""
import itertools
import json
import time
from collections import Counter, defaultdict

from screen import RESULTS, load_eye, no_doubles, utc, write_json
from verify import annotated_eye_spans, read_physical_bodies


def phase_grid(n):
    for p in range(1, n // 2 + 1):
        for h in range(min(p - 1, n - 2 * p) + 1):
            k, t = divmod(n - h, p)
            yield p, h, k, t


def classify(word, p, h, k, t):
    parts = [word[lo:lo + p] for lo in range(h, h + k * p, p)]
    bag = Counter(parts[0])
    if not all(Counter(part) == bag for part in parts[1:]):
        return None
    if Counter(word[:h]) - bag or Counter(word[len(word) - t:]) - bag:
        return None
    return "literal" if all(part == parts[0] for part in parts) else "reordered"


def census(word):
    grid = list(phase_grid(len(word)))
    singletons = sorted(label for label, count in Counter(word).items() if count == 1)
    survivors = []
    if not singletons:
        for p, h, k, t in grid:
            state = classify(word, p, h, k, t)
            if state is not None:
                survivors.append([p, h, k, t, state])
    return {"phases": len(grid), "singleton_labels": singletons, "survivors": survivors}


def oracle(word):
    n = len(word)
    survivors = []
    trials = 0
    for p in range(1, n + 1):
        for first in range(p):
            starts = list(range(first, n - p + 1, p))
            if len(starts) < 2:
                continue
            trials += 1
            base = word[starts[0]:starts[0] + p]
            normalized = sorted(base)
            if any(sorted(word[i:i + p]) != normalized for i in starts[1:]):
                continue
            last = starts[-1] + p
            for fringe in (word[:first], word[last:]):
                available = iter(normalized)
                if not all(any(glyph == item for item in available) for glyph in sorted(fringe)):
                    break
            else:
                kind = "literal" if all(word[i:i + p] == base for i in starts) else "reordered"
                survivors.append([p, first, len(starts), n - last, kind])
    return trials, survivors


def tiny_controls():
    results = {}
    for q, high in ((2, 9), (3, 7)):
        counts = defaultdict(int)
        for n in range(high + 1):
            for word in itertools.product(range(q), repeat=n):
                got = census(word)
                tests, hits = oracle(word)
                assert (got["phases"], got["survivors"]) == (tests, hits)
                counts["words"] += 1
                counts["phases"] += tests
                counts["surviving_phases"] += len(hits)
        results[f"alphabet{q}"] = dict(counts)
    return results


def exchange(word, h, w):
    for i, j in itertools.product(range(h), range(h, h + w)):
        if word[i] != word[j]:
            swapped = word.copy()
            swapped[i], swapped[j] = swapped[j], swapped[i]
            if no_doubles(swapped):
                return swapped, [i, j]
    raise ValueError("no eligible first-block exchange")


def plant_controls():
    packets = json.loads((RESULTS / "plants.json").read_text())
    output = []
    for packet in packets:
        word, k, w = packet["positive"], packet["k"], packet["width"]
        h = 1 + (k + w) % (w - 1)
        t = 1 + (2 * k + w) % (w - 1)
        positive = word[-h:] + word + word[:t]
        fresh = min(set(range(83)) - set(positive))
        novel = [fresh, *positive[1:]]
        anagram, positions = exchange(positive, h, w)
        assert sorted(anagram) == sorted(positive) and Counter(novel)[fresh] == 1

        rows = {}
        for arm, corpus in (("positive", positive), ("new_glyph", novel), ("exchange", anagram)):
            assert no_doubles(corpus)
            row = census(corpus)
            assert oracle(corpus) == (row["phases"], row["survivors"])
            rows[arm] = row
        target = [w, h, k, t, "reordered"]
        assert target in rows["positive"]["survivors"]
        assert not rows["new_glyph"]["survivors"]
        assert all(hit[:4] != target[:4] for hit in rows["exchange"]["survivors"])
        output.append({"target": target, "inserted_glyph": fresh, "exchange_cells": positions, **rows})
    return output


def main():
    start = utc()
    t0 = time.perf_counter()
    tiny = tiny_controls()
    plants = plant_controls()
    t1 = time.perf_counter()
    bodies, spans = load_eye()
    physical, _ = read_physical_bodies()
    assert bodies == physical
    assert spans == annotated_eye_spans(physical)
    eye = {}
    for name, (panel, lo, hi) in spans.items():
        row = census(bodies[panel][lo:hi])
        assert oracle(physical[panel][lo:hi]) == (row["phases"], row["survivors"])
        eye[name] = row
    clock = time.perf_counter()
    write_json("clipped.json", {"utc_start": start, "utc_end": utc(), "control_seconds": t1 - t0,
                               "eye_seconds": clock - t1, "tiny": tiny, "plants": plants, "eye": eye})
    print("clipped phases", sum(row["phases"] for row in eye.values()),
          "survivors", sum(len(row["survivors"]) for row in eye.values()))


if __name__ == "__main__":
    main()
