"""Exact adjacent-gap opportunity under a full no-double histogram shuffle."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations_with_replacement, pairwise, product
from math import ceil, comb, factorial
from statistics import median

from opportunity import Opportunities
from study import BULK, LENGTHS, RESULTS, load, save, sha, total_cpu, utc


@lru_cache(maxsize=None)
def signed_choices(n, blocks):
    return (-1) ** (n - blocks) * comb(n - 1, blocks - 1)


@lru_cache(maxsize=None)
def multinomial_bank(counts):
    """Signed background block counts, weighting by all background orderings."""
    levels = {0: 1}
    singletons = counts.count(1)
    for copies in counts[singletons:]:
        expanded = defaultdict(int)
        for used, old in levels.items():
            for k in range(1, copies + 1):
                expanded[used + k] += old * signed_choices(copies, k) * comb(used + k, k)
        levels = expanded
    return tuple((used + singletons, terms * comb(used + singletons, used) * factorial(singletons))
                 for used, terms in sorted(levels.items()))


@lru_cache(maxsize=None)
def ordinary_polynomial(counts):
    """Independent coefficient construction with a fixed factorial denominator."""
    numerator = [1]
    denominator = 1
    first_degree = counts.count(1)
    for copies in reversed(counts[first_degree:]):
        factor = [0] + [(-1) ** (copies - k) * comb(copies - 1, k - 1) * (factorial(copies) // factorial(k))
                        for k in range(1, copies + 1)]
        out = [0] * (len(numerator) + copies)
        for k, term in enumerate(factor[1:], 1):
            for old, coefficient in enumerate(numerator):
                out[old + k] += coefficient * term
        numerator = out
        denominator *= factorial(copies)
    result = {}
    for k, coefficient in enumerate(numerator, first_degree):
        if coefficient:
            value, remainder = divmod(factorial(k) * coefficient, denominator)
            assert remainder == 0
            result[k] = value
    return result


@lru_cache(maxsize=None)
def marked_counts(a, b, others):
    background = multinomial_bank(others)
    check = ordinary_polynomial(others)
    assert {k: value for k, value in background if value} == check
    adjacent = opposite = 0
    independently_adjacent = independently_opposite = 0
    for x in range(1, a + 1):
        for y in range(1, b + 1):
            pair = signed_choices(a, x) * signed_choices(b, y) * 2 * (x + y - 1) * comb(x + y - 2, x - 1)
            for k, multiplicity in background:
                # The marked pair is adjacent in the projection. A full-tape
                # adjacency forbids background blocks in that specific slot.
                adjacent += pair * multiplicity * comb(x + y + k - 1, k)
                opposite += pair * multiplicity * comb(x + y + k, k)
    for k, orders in check.items():
        for x in range(a):
            for y in range(b):
                merged = x + y
                factor = ((-1) ** (a + b - merged - 2) * comb(a - 1, x) * comb(b - 1, y)
                          * 2 * (merged + 1) * comb(merged, x) * orders)
                # Distribute background slots before, between and after the
                # projected blocks. Gap count is one smaller for the adjacency.
                independently_adjacent += factor * comb(merged + k + 1, merged + 1)
                independently_opposite += factor * comb(merged + k + 2, merged + 2)
    assert (independently_adjacent, independently_opposite) == (adjacent, opposite)
    assert 0 <= adjacent <= opposite
    return adjacent, opposite


def exact_replay(opp):
    tapes = classes = marks = 0
    for size in (2, 3, 4):
        for length in range(2, 9):
            counts = defaultdict(lambda: [0, 0])
            for tape in product(range(size), repeat=length):
                if 0 not in tape or 1 not in tape or any(a == b for a, b in pairwise(tape)):
                    continue
                tapes += 1
                histogram = tuple(tape.count(i) for i in range(size))
                positions = [t for t, i in enumerate(tape) if i < 2]
                for p, q in pairwise(positions):
                    if tape[p] != tape[q]:
                        counts[histogram][0] += q == p + 1
                        counts[histogram][1] += 1
                        marks += 1
            for (a, b, *others), counts_for_hist in counts.items():
                assert tuple(counts_for_hist) == marked_counts(a, b, tuple(sorted(c for c in others if c)))
                classes += 1
    for length in LENGTHS:
        for a, b in ((1, 1), (1, 5), (2, 2), (3, 7), (15, 20)):
            only_pair_repeats = (1,) * (length - a - b)
            full = marked_counts(a, b, only_pair_repeats)
            hist = opp.bins(length, a, b)
            assert Fraction(*full) == Fraction(hist[0], sum(hist))
    return {"exhaustively_replayed_histograms": classes, "legal_tapes": tapes,
            "enumerated_opposite_events": marks, "full_size_singleton_background_checks": len(LENGTHS) * 5}


def natural_control(opp):
    committed = load(RESULTS / "draw.json")["commitments"]
    assert committed["held.json"] == sha(BULK / "held.json")
    result = {}
    for lang, packets in load(BULK / "held.json").items():
        rows = []
        exact_deltas = []
        for packet in packets:
            for i, body in enumerate(packet["bodies"]["slipped"]):
                values = sorted(Counter(body).values())
                sizes = Counter(values)
                for a, b in combinations_with_replacement(sorted(sizes), 2):
                    if a == b and sizes[a] < 2:
                        continue
                    background = values.copy()
                    background.remove(a)
                    background.remove(b)
                    direct = Fraction(*marked_counts(a, b, tuple(background)))
                    marks = opp.bins(len(body), a, b)
                    original = Fraction(marks[0], sum(marks))
                    delta = direct - original
                    exact_deltas.append(delta)
                    rows.append([packet["index"], i, a, b, float(original), float(direct)])
        magnitudes = sorted(abs(d) for d in exact_deltas)
        material = sum(d >= Fraction(1, 100) for d in magnitudes)
        result[lang] = {"summary": {"cells": len(rows), "median_absolute_shift": float(median(magnitudes)),
                                    "p90_absolute_shift": float(magnitudes[ceil(.90 * len(rows)) - 1]),
                                    "max_absolute_shift": float(magnitudes[-1]),
                                    "fraction_at_least_point01": material / len(rows),
                                    "material": 4 * material >= len(rows),
                                    "signed_shifts": {"positive": sum(d > 0 for d in exact_deltas),
                                                      "zero": sum(d == 0 for d in exact_deltas),
                                                      "negative": sum(d < 0 for d in exact_deltas)}},
                        "layout": ["packet", "held_panel", "smaller_count", "larger_count", "two_label", "all_labels"],
                        "rows": rows}
    return result


def main():
    started, cpu = utc(), total_cpu()
    opp = Opportunities(max(LENGTHS))
    basics = exact_replay(opp)
    controls = natural_control(opp)
    save(RESULTS / "full_histogram_adjacent.json", {"utc_started": started, "utc_finished": utc(),
                                                    "cpu_seconds": total_cpu() - cpu, "replay": basics,
                                                    "languages": controls})
    print({k: v["summary"] for k, v in controls.items()}, flush=True)


if __name__ == "__main__":
    main()
