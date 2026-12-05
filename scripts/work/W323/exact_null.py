"""Exact linear and circular no-double null counts for balanced block menus."""
import itertools
import json
import math
import time
from collections import Counter, defaultdict
from functools import lru_cache

from screen import RESULTS, utc, write_json
from verify import direct


def convolve(first, second):
    product = [0] * (len(first) + len(second) - 1)
    for i, x in enumerate(first):
        for j, y in enumerate(second):
            product[i + j] += x * y
    return product


@lru_cache(maxsize=16384)
def bond_count(profile):
    """Count distinct valid orders with zero or two prescribed ends.

    profile is a tuple of (glyph multiplicity, endpoint uses) per label.
    Endpoint demand 2 on one glyph prescribes both ends equal.
    """
    if not profile:
        return 1
    n = sum(c for c, _ in profile)
    ends = sum(e for _, e in profile)
    if n == 1:
        return 1
    if len(profile) == 1:
        return 0
    values = [1]
    normalizer = 1
    for count, endpoint_uses in profile:
        factorial = math.factorial(count)
        normalizer *= factorial
        term = [
            ((-1) ** bonds * math.comb(count - 1, bonds) * factorial
             // math.factorial(count - bonds - endpoint_uses))
            if count - bonds >= endpoint_uses else 0
            for bonds in range(count)
        ]
        values = convolve(values, term)
    total = sum(multiplier * math.factorial(n - bonds - ends)
                for bonds, multiplier in enumerate(values) if multiplier)
    count, remainder = divmod(total, normalizer)
    assert count >= 0 and remainder == 0
    return count


def count_orders(hist, start=None, end=None):
    if any(hist[a] == 0 for a in (start, end) if a is not None):
        return 0
    profile = tuple(sorted((count, int(label == start) + int(label == end))
                           for label, count in enumerate(hist) if count))
    return bond_count(profile)


@lru_cache(maxsize=512)
def matrix(hist):
    return tuple(tuple(count_orders(hist, a, b) for b in range(len(hist))) for a in range(len(hist)))


def combine(hists):
    """Join prescribed bags while excluding equal glyphs across the joins."""
    first, *rest = hists
    size = len(first)
    linear, circular = 0, 0
    matrices = [matrix(hist) for hist in rest]
    for head, vector in enumerate(matrix(first)):
        for part in matrices:
            available = sum(vector)
            previous = [available - v for v in vector]
            vector = [sum(v * count for v, count in zip(previous, column))
                      for column in zip(*part)]
        linear += sum(vector)
        circular += sum(vector) - vector[head]
    return linear, circular


def denominators(hist):
    linear = count_orders(hist)
    if sum(hist) == 1:
        return linear, 0
    circle = linear - sum(count_orders(hist, i, i) for i in range(len(hist)))
    return linear, circle


def divisors(hist):
    n = sum(hist)
    return [w for w in range(1, n // 2 + 1)
            if n % w == 0 and all(count % (n // w) == 0 for count in hist)]


def width_counts(hist, width):
    k = sum(hist) // width
    bag = tuple(c // k for c in hist)
    linear, circular = combine([bag] * k)
    same = sum(value for i, row in enumerate(matrix(bag))
               for j, value in enumerate(row) if i != j)
    assert same <= circular <= linear
    return [linear, circular, same]


def intersection(hist, widths):
    n = sum(hist)
    cuts = sorted({point for width in widths for point in range(width, n, width)})
    boundaries = [0, *cuts, n]
    hists = []
    for lo, hi in zip(boundaries, boundaries[1:]):
        assert all((hi - lo) * c % n == 0 for c in hist)
        hists.append(tuple((hi - lo) * c // n for c in hist))
    return combine(hists)


def union(hist, widths):
    maxima = sorted(w for w in widths if not any(other != w and other % w == 0 for other in widths))
    result = [0, 0]
    for size in range(1, len(maxima) + 1):
        for subset in itertools.combinations(maxima, size):
            sign = 1 if size % 2 else -1
            pair = intersection(hist, subset)
            for i, count in enumerate(pair):
                result[i] += sign * count
    return result, maxima


def exact_counts(hist):
    widths = divisors(hist)
    linear, circular = denominators(hist)
    found = {str(width): width_counts(hist, width) for width in widths}
    total, maxima = union(hist, widths)
    assert 0 <= total[0] <= linear and 0 <= total[1] <= circular
    return {"linear": linear, "circular": circular, "by_width": found,
            "any_balanced": total, "maximal_menu": maxima}


def tiny_controls():
    # Use one labelled alphabet so zero-count labels are represented explicitly.
    alphabet = (0, 1, 2)
    groups = {}
    tested_words = 0
    for n in range(1, 9):
        for word in itertools.product(alphabet, repeat=n):
            h = tuple(word.count(a) for a in alphabet)
            group = groups.setdefault(h, [0, 0, Counter(), defaultdict(Counter), [0, 0]])
            tested_words += 1
            if any(a == b for a, b in zip(word, word[1:])):
                continue
            circle = word[0] != word[-1]
            group[0] += 1
            group[1] += circle
            group[2][word[0], word[-1]] += 1
            balanced = False
            for width, status in direct(word):
                if status != "unequal":
                    group[3][width]["linear"] += 1
                    group[3][width]["circular"] += circle
                    group[3][width]["literal"] += status == "literal"
                    balanced = True
            group[4][0] += balanced
            group[4][1] += balanced and circle
    for hist, (linear, circle, endpoints, widths, total) in groups.items():
        treatment = exact_counts(hist)
        assert treatment["linear"] == linear and treatment["circular"] == circle
        assert treatment["any_balanced"] == total
        mat = matrix(hist)
        for a, b in itertools.product(alphabet, repeat=2):
            assert mat[a][b] == endpoints[a, b], (hist, a, b, mat[a][b], endpoints[a, b])
        for width, counts in treatment["by_width"].items():
            data = widths[int(width)]
            assert counts == [data["linear"], data["circular"], data["literal"]]
        assert all(str(width) in treatment["by_width"] for width in widths)
    return {"words": tested_words, "histograms": len(groups)}


def main():
    start = utc()
    t0 = time.perf_counter()
    tiny = tiny_controls()
    plants = json.loads((RESULTS / "plants.json").read_text())
    output = {"tiny": tiny, "plants": {}, "eye": {}}
    for control in plants:
        k, width = control["k"], control["width"]
        h = tuple(Counter(control["positive"]).values())
        result = exact_counts(h)
        expected_widths = [row["width"] for row in control["positive_menu"] if row["status"] != "gcd"]
        assert set(map(int, result["by_width"])) == set(expected_widths)
        result["sampled_widths"] = control["null"]["width_frequencies"]
        output["plants"][f"{k}|{width}"] = result
    eyes = json.loads((RESULTS / "eye.json").read_text())["spans"]
    for name, row in eyes.items():
        candidates = [r["width"] for r in row["menu"] if r["status"] != "gcd"]
        if candidates:
            h = tuple(count for _, count in row["histogram"])
            output["eye"][name] = exact_counts(h)
            assert set(map(int, output["eye"][name]["by_width"])) == set(candidates)
    output.update(utc_start=start, utc_end=utc(), seconds=time.perf_counter() - t0)
    write_json("exact_null.json", output)
    print("exact-reference histograms", len(output["plants"]), len(output["eye"]), "tiny", tiny)


if __name__ == "__main__":
    main()
