"""Balanced block families with an arbitrary strict minority of outliers."""
import itertools
import json
import time
from collections import Counter, defaultdict
from fractions import Fraction

from clipped import phase_grid
from screen import RESULTS, load_eye, no_doubles, utc, write_json
from verify import annotated_eye_spans, read_physical_bodies


def contained(edge, bag):
    available = iter(bag)
    return all(any(item == glyph for item in available) for glyph in sorted(edge))


def compute(word):
    phases = list(phase_grid(len(word)))
    singletons = {i for i, glyph in enumerate(word) if word.count(glyph) == 1}
    matches = []
    best = None
    blocked_by_singletons = 0
    for p, h, k, t in phases:
        endpoint = h + k * p
        failed = (any(not h <= i < endpoint for i in singletons)
                  or 2 * len({(i - h) // p for i in singletons}) >= k)
        blocked_by_singletons += failed
        blocks = [word[lo:lo + p] for lo in range(h, endpoint, p)]
        grouped = defaultdict(list)
        for i, piece in enumerate(blocks):
            grouped[tuple(sorted(piece))].append(i)
        for bag, ids in grouped.items():
            if len(ids) < 2:
                continue
            if not contained(word[:h], bag) or not contained(word[endpoint:], bag):
                continue
            fraction = Fraction(len(ids), k)
            best = max(fraction, best) if best is not None else fraction
            if fraction > Fraction(1, 2):
                assert not failed
                literal = all(blocks[i] == blocks[ids[0]] for i in ids[1:])
                matches.append([p, h, k, t, ids, "literal" if literal else "reordered"])
    return {"phases": len(phases), "singleton_blocked": blocked_by_singletons,
            "best": [best.numerator, best.denominator] if best is not None else None, "matches": matches}


def oracle(word, response):
    n = len(word)
    powers = {glyph: (n + 1) ** i for i, glyph in enumerate(sorted(set(word)))}
    trials, maximum = 0, None
    witnesses = []
    for p in range(1, n // 2 + 1):
        for h in range(p):
            ranges = list(range(h, n - p + 1, p))
            k = len(ranges)
            if k < 2:
                continue
            trials += 1
            right = ranges[-1] + p
            left_edge, right_edge = Counter(word[:h]), Counter(word[right:])
            words = [tuple(word[start:start + p]) for start in ranges]
            tags = [sum(powers[glyph] for glyph in block) for block in words]
            for i, tag in enumerate(tags):
                if tag in tags[:i]:
                    continue
                ids = [j for j in range(i, k) if tags[j] == tag]
                if len(ids) < 2:
                    continue
                bag = Counter(words[i])
                if left_edge - bag or right_edge - bag:
                    continue
                score = Fraction(len(ids), k)
                maximum = score if maximum is None or score > maximum else maximum
                if 2 * len(ids) > k:
                    kind = "literal" if len({words[j] for j in ids}) == 1 else "reordered"
                    witnesses.append([p, h, k, n - right, ids, kind])
    observed_maximum = None if response["best"] is None else Fraction(*response["best"])
    assert (trials, maximum, witnesses) == (response["phases"], observed_maximum, response["matches"])


def tiny():
    counts = Counter()
    for alphabet, limit in ((2, 9), (3, 7)):
        for length in range(limit + 1):
            for word in itertools.product(range(alphabet), repeat=length):
                result = compute(word)
                oracle(word, result)
                counts["words"] += 1
                counts["phases"] += result["phases"]
                counts["positive_phases"] += len(result["matches"])
    return dict(counts)


def plants():
    base = json.loads((RESULTS / "plants.json").read_text())
    clipped = json.loads((RESULTS / "clipped.json").read_text())["plants"]
    output = []
    for original, row in zip(base, clipped):
        p, h, k, t, _ = row["target"]
        word = original["positive"]
        fresh = sorted(set(range(83)) - set(word))
        assert len(fresh) >= p + k - 2
        outer = sum([fresh[:p - 1] + [fresh[p - 1 + i]] for i in range(k - 1)], [])
        positive = word[-h:] + word + outer + word[:t]
        negative = positive.copy()
        i, j = h + 1, h + (k + 1) * p - 1
        negative[i], negative[j] = negative[j], negative[i]
        assert no_doubles(positive) and no_doubles(negative) and sorted(positive) == sorted(negative)
        p_row, n_row = compute(positive), compute(negative)
        oracle(positive, p_row)
        oracle(negative, n_row)
        target = [p, h, 2 * k - 1, t]
        assert [*target, list(range(k)), "reordered"] in p_row["matches"]
        assert not any(hit[:4] == target for hit in n_row["matches"])
        output.append({"target": target, "exchange": [i, j], "positive": p_row, "negative": n_row})
    return output


def main():
    start = utc()
    t0 = time.perf_counter()
    small = tiny()
    planted = plants()
    t1 = time.perf_counter()
    csv, spans = load_eye()
    physical, _ = read_physical_bodies()
    assert csv == physical and spans == annotated_eye_spans(physical)
    eyes = {}
    for name, (panel, lo, hi) in spans.items():
        result = compute(csv[panel][lo:hi])
        oracle(physical[panel][lo:hi], result)
        eyes[name] = result
    t2 = time.perf_counter()
    write_json("majority.json", {"utc_start": start, "utc_end": utc(), "eye": eyes,
                                "tiny": small, "plants": planted, "control_seconds": t1 - t0,
                                "eye_seconds": t2 - t1})
    print("majority", sum(row["phases"] for row in eyes.values()), "phases",
          sum(len(row["matches"]) for row in eyes.values()), "survivors")
    print("greatest nontrivial support", max((Fraction(*row["best"]), name)
                                             for name, row in eyes.items() if row["best"]))


if __name__ == "__main__":
    main()
