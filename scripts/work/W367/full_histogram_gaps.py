"""Exact all-bin gap counts for selected full no-double histogram controls."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import pairwise, product
from math import comb, factorial
from statistics import median
from time import process_time

from full_histogram import marked_counts, signed_choices
from opportunity import Opportunities
from study import BULK, LENGTHS, RESULTS, load, save, sha, total_cpu, utc


PASCAL = [tuple(comb(i, j) for j in range(i + 1)) for i in range(2 * max(LENGTHS) + 1)]
FACT = [factorial(i) for i in range(max(LENGTHS) + 1)]


def positive_parts(total, blocks):
    if blocks == 0:
        return int(total == 0)
    return PASCAL[total - 1][blocks - 1] if 1 <= blocks <= total else 0


@lru_cache(maxsize=None)
def block_splits(count):
    """One factor per background label, with slots in appearance order."""
    terms = []
    for inside in range(count + 1):
        outside = count - inside
        for j in range(inside + 1):
            for k in range(outside + 1):
                weight = positive_parts(inside, j) * positive_parts(outside, k) * (-1) ** (count - j - k)
                if weight:
                    terms.append((inside, j, k, weight))
    return terms


def polynomial(others, deadline, ordinary=False):
    coefficients = {(0, 0, 0): 1}
    scale = 1
    colors = reversed(others) if ordinary else others
    for count in colors:
        out = defaultdict(int)
        assert count >= 2
        if ordinary:
            terms = [(s, j, k, w * (FACT[count] // (FACT[j] * FACT[k]))) for s, j, k, w in block_splits(count)]
            scale *= FACT[count]
        else:
            terms = block_splits(count)
        for index, ((inside, j, k), term) in enumerate(coefficients.items()):
            if index % 256 == 0 and process_time() >= deadline:
                raise TimeoutError("full-histogram polynomial CPU cap")
            for s, more_j, more_k, w in terms:
                after_j, after_k = j + more_j, k + more_k
                mul = 1 if ordinary else PASCAL[after_j][more_j] * PASCAL[after_k][more_k]
                out[inside + s, after_j, after_k] += term * w * mul
        coefficients = {key: value for key, value in out.items() if value}
    if ordinary:
        for (s, j, k), value in coefficients.items():
            coefficient, remainder = divmod(value * FACT[j] * FACT[k], scale)
            assert remainder == 0
            coefficients[s, j, k] = coefficient
    return coefficients


def full_counts(a, b, others, deadline):
    singletons = others.count(1)
    repeated = others[singletons:]
    coefficients = polynomial(repeated, deadline)
    assert coefficients == polynomial(repeated, deadline, ordinary=True)
    # In a projected word with a marked A/B boundary, reserve one internal
    # slot. The remaining outside blocks can go in any of x+y outside slots.
    max_background = sum(others)
    outside = [0] * (max_background + 1)
    for x in range(1, a + 1):
        for y in range(1, b + 1):
            pair = signed_choices(a, x) * signed_choices(b, y) * 2 * (x + y - 1) * PASCAL[x + y - 2][x - 1]
            for k in range(max_background + 1):
                outside[k] += pair * PASCAL[x + y + k - 1][k]
    choose_singletons = PASCAL[singletons]
    hist = [0] * 32
    for index, ((inside, j, k), coefficient) in enumerate(coefficients.items()):
        if index % 256 == 0 and process_time() >= deadline:
            raise TimeoutError("full-histogram singleton CPU cap")
        for u, assignment in enumerate(choose_singletons):
            external_singletons = singletons - u
            permutations_inside = FACT[j + u] // FACT[j]
            permutations_outside = FACT[k + external_singletons] // FACT[k]
            hist[min(inside + u, 31)] += (coefficient * assignment * permutations_inside
                                           * permutations_outside * outside[k + external_singletons])
    assert all(v >= 0 for v in hist)
    adjacent, all_opposite = marked_counts(a, b, others)
    assert (hist[0], sum(hist)) == (adjacent, all_opposite)
    if process_time() >= deadline:
        raise TimeoutError("full-histogram cell CPU cap")
    return hist, len(coefficients)


def qualify():
    cells = tapes = marked = 0
    for size in (2, 3, 4):
        for length in range(2, 9):
            histograms = defaultdict(lambda: [0] * 32)
            for seq in product(range(size), repeat=length):
                if 0 not in seq or 1 not in seq or any(x == y for x, y in pairwise(seq)):
                    continue
                tapes += 1
                key = tuple(seq.count(i) for i in range(size))
                for i, j in pairwise(t for t, ch in enumerate(seq) if ch < 2):
                    if seq[i] != seq[j]:
                        histograms[key][j - i - 1] += 1
                        marked += 1
            for (a, b, *others), expected in histograms.items():
                actual, _ = full_counts(a, b, tuple(sorted(c for c in others if c)), process_time() + 20)
                assert actual == expected
                cells += 1
    return {"exhaustively_checked_histograms": cells, "legal_tapes": tapes, "marked_gaps": marked}


def compare(held, opp):
    out = {}
    for language, packets in held.items():
        rows = []
        distances = []
        for packet, panel in ((0, 0), (11, 2), (23, 3)):
            body = packets[packet]["bodies"]["slipped"][panel]
            sizes = sorted(Counter(body).values())
            for a, b in ((1, 1), (1, 3), (2, 2)):
                if a not in sizes or b not in sizes or (a == b and sizes.count(a) < 2):
                    continue
                background = sizes.copy()
                background.remove(a)
                background.remove(b)
                start = process_time()
                row = {"packet": packet, "held_panel": panel, "a": a, "b": b, "length": len(body)}
                try:
                    counts, terms = full_counts(a, b, tuple(background), start + 20)
                except TimeoutError:
                    row.update({"status": "UNKNOWN", "cpu_seconds": process_time() - start})
                else:
                    two_glyph = opp.bins(len(body), a, b)
                    full = [Fraction(h, sum(counts)) for h in counts]
                    original = [Fraction(h, sum(two_glyph)) for h in two_glyph]
                    distance = sum(abs(x - y) for x, y in zip(full, original, strict=True)) / 2
                    distances.append(distance)
                    row.update({"status": "complete", "tv": float(distance), "opposite_gaps": counts,
                                "non_singleton_terms": terms, "cpu_seconds": process_time() - start})
                rows.append(row)
        complete = len(distances) == len(rows)
        large = sum(x >= Fraction(2, 100) for x in distances)
        out[language] = {"supported": len(rows), "completed": len(distances),
                         "median_tv": float(median(distances)) if distances else None,
                         "maximum_tv": float(max(distances)) if distances else None,
                         "material": 4 * large >= len(rows) if complete and rows else "UNKNOWN", "rows": rows}
    return out


def main():
    started, cpu = utc(), total_cpu()
    check = qualify()
    path = BULK / "held.json"
    assert sha(path) == load(RESULTS / "draw.json")["commitments"][path.name]
    cases = compare(load(path), Opportunities(max(LENGTHS)))
    save(RESULTS / "full_histogram_gaps.json", {"utc_started": started, "utc_finished": utc(), "cpu_seconds": total_cpu() - cpu,
                                               "exhaustive_check": check, "languages": cases})
    print({k: {a: b for a, b in v.items() if a != "rows"} for k, v in cases.items()}, flush=True)


if __name__ == "__main__":
    main()
