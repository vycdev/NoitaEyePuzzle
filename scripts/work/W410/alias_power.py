"""Exact conditional power for independently chosen homophones in W410."""

from collections import Counter
from fractions import Fraction
from itertools import permutations, product
import json
from math import sqrt
from random import Random
from time import perf_counter

from screen import REALITY, SPLASH, WIDTHS, pattern, write_json

LATENT = "JKQVXZ"
WIDE_POOLS = ("AHIRZ", "EOUJQ", "JKQVX")
DRAWS = 16_384
SEED = 20261203450


def positions(text, letter):
    return tuple(i for i, current in enumerate(text) if current == letter)


def legal_aliases(sites, size):
    for sequence in product(range(size), repeat=len(sites)):
        if all(y != x + 1 or a != b for x, y, a, b in zip(sites, sites[1:], sequence, sequence[1:])):
            yield sequence


def forecast_enumeration(left, right, size):
    left_sets = Counter(frozenset(seq) for seq in legal_aliases(left, size))
    right_sets = Counter(legal_aliases(right, size))
    distribution = Counter()
    for seen, occ in left_sets.items():
        for sequence, repeats in right_sets.items():
            distribution[sum(a in seen for a in sequence)] += occ * repeats
    return distribution


def occupancy_replay(left, right, size):
    head = Counter({(0, -1): 1})
    for i, position in enumerate(left):
        following = Counter()
        for (used, previous), multiplicity in head.items():
            for alias in range(size):
                if i == 0 or position != left[i - 1] + 1 or alias != previous:
                    following[used | (1 << alias), alias] += multiplicity
        head = following
    memberships = Counter()
    for (used, _), n in head.items():
        memberships[used] += n
    result = Counter()
    for known, n in memberships.items():
        tail = Counter({(0, -1): 1})
        for i, position in enumerate(right):
            following = Counter()
            for (successes, previous), multiplicity in tail.items():
                for alias in range(size):
                    if i == 0 or position != right[i - 1] + 1 or alias != previous:
                        following[successes + ((known >> alias) & 1), alias] += multiplicity
            tail = following
        for (successes, _), multiplicity in tail.items():
            result[successes] += n * multiplicity
    return result


def forecast_law(wide):
    law = Counter({0: 1})
    per_letter = {}
    for letter in sorted(set(SPLASH) & set(REALITY)):
        left, right = positions(SPLASH, letter), positions(REALITY, letter)
        size = 3 + int(letter in wide)
        after = forecast_enumeration(left, right, size)
        assert after == occupancy_replay(left, right, size)
        combined = Counter()
        for before, bcount in law.items():
            for gain, gcount in after.items():
                combined[before + gain] += bcount * gcount
        law = combined
        per_letter[letter] = after
    success = Fraction(sum(n for k, n in law.items() if k >= 8), sum(law.values()))
    return law, success, per_letter


def partitions(size):
    for code in product(range(size), repeat=size):
        if code == pattern(code):
            yield code


def gap_wires(shape, sizes):
    for sequence in product(*(range(sizes[item]) for item in shape)):
        wire = tuple(zip(shape, sequence))
        if all(a != b for a, b in zip(wire, wire[1:])):
            yield wire


def falling_factorial(n, k):
    result = 1
    for i in range(k):
        result *= n - i
    return result


def refinement_counts(shape, sizes):
    result = Counter()
    for candidate in partitions(len(shape)):
        if any(a == b for a, b in zip(candidate, candidate[1:])):
            continue
        category = {}
        for label, alias_class in zip(shape, candidate):
            if category.setdefault(alias_class, label) != label:
                break
        else:
            count = 1
            by_letter = Counter(category.values())
            for letter, color_count in by_letter.items():
                count *= falling_factorial(sizes[letter], color_count)
            if count:
                result[candidate] = count
    return result


def slot_law(shape, sizes):
    wires = Counter(pattern(tape) for tape in gap_wires(shape, sizes))
    assert wires == refinement_counts(shape, sizes)
    repeated = {row: count for row, count in wires.items() if len(set(row)) < len(row)}
    n = sum(wires.values())
    literal = Fraction(1, n)
    repeated_match = Fraction(sum(count ** 2 for count in repeated.values()), n ** 2)
    both = Fraction(sum(repeated.values()), n ** 2)
    return n, literal, repeated_match, both


def possible_pools(wide, classes):
    patterns = set()
    for names in permutations(LATENT, classes):
        sizes = tuple(3 + int(c in wide) for c in names)
        renamed = any(
            sizes == tuple(3 + int(c in wide) for c in other)
            for other in permutations("".join(c for c in LATENT if c not in names), classes)
        )
        patterns.add((sizes, renamed))
    assert len(patterns) == len({sizes for sizes, _ in patterns})
    return sorted(patterns)


def random_wire(labels, sizes, rng):
    wire = []
    for label in labels:
        size = sizes[label]
        if wire and wire[-1][0] == label:
            last = wire[-1][1]
            alias = rng.randrange(size - 1)
            alias += alias >= last
        else:
            alias = rng.randrange(size)
        wire.append((label, alias))
    return tuple(wire)


def audit_frequency(count, expected):
    probability = float(expected)
    tolerance = 6 * sqrt(probability * (1 - probability) / DRAWS) + 1 / DRAWS
    observed = count / DRAWS
    assert abs(observed - probability) <= tolerance
    return {"draws": DRAWS, "count": count, "expected": probability, "tolerance": tolerance}


def audit_samples(wide, p_forecast, rng):
    sizes = {letter: 3 + int(letter in wide) for letter in set(SPLASH + REALITY)}
    visible_count = 0
    for _ in range(DRAWS):
        head_wires = set(random_wire(SPLASH, sizes, rng))
        tail_wires = random_wire(REALITY, sizes, rng)
        visible_count += sum(wire in head_wires for wire in tail_wires) >= 8
    results = {"visible": audit_frequency(visible_count, p_forecast)}
    for shape in ((0, 1), (0, 1, 0), (0, 1, 0, 1)):
        assignment, _ = possible_pools(wide, max(shape) + 1)[0]
        _, literal, repeated, both = slot_law(shape, assignment)
        counts = [0, 0, 0]
        for _ in range(DRAWS):
            left, right = (random_wire(shape, assignment, rng) for _ in range(2))
            exact = left == right
            repeat = len(set(left)) < len(left) and pattern(left) == pattern(right)
            for i, event in enumerate((exact, repeat, exact and repeat)):
                counts[i] += event
        results["".join(map(str, shape))] = {
            label: audit_frequency(count, probability)
            for label, count, probability in zip(("literal", "repeat", "both"), counts,
                                                  (literal, repeated, both))
        }
    return results


def main():
    start = perf_counter()
    rng = Random(SEED)
    charts, ranges = {}, {}
    for wide in WIDE_POOLS:
        hist, coverage, letters = forecast_law(wide)
        chart = {"forecast_probability": str(coverage), "forecast_counts": dict(sorted(hist.items())),
                 "per_letter_counts": letters, "slots": {},
                 "sample_checks": audit_samples(wide, coverage, rng)}
        for width in WIDTHS:
            rows = []
            for shape in partitions(width):
                for assignment, renamed in possible_pools(wide, max(shape) + 1):
                    n, p_literal, p_repeat, p_both = slot_law(shape, assignment)
                    one = coverage * (p_literal + p_repeat - p_both)
                    two = coverage ** 2 * (p_literal ** 2 + p_repeat ** 2 - p_both ** 2)
                    rows.append({"slot_shape": shape, "pool_sizes": assignment, "legal_wires": n,
                                 "literal": str(p_literal), "pattern": str(p_repeat), "both": str(p_both),
                                 "matched_disjoint_names_exist": renamed,
                                 "matched_names_literal": "0" if renamed else None,
                                 "matched_names_pattern": str(p_repeat) if renamed else None,
                                 "one_pair": str(one), "two_pairs": str(two)})
            chart["slots"][width] = rows
            for key in ("one_pair", "two_pairs"):
                values = [Fraction(row[key]) for row in rows]
                ranges.setdefault(width, {}).setdefault(key, []).extend(values)
        charts[wide] = chart
    envelope = {w: {key: [float(min(data)), float(max(data))] for key, data in values.items()}
                for w, values in ranges.items()}
    write_json("alias_power.json", {"charts": charts, "probability_ranges": envelope,
                                  "draws_per_sample_check": DRAWS, "seed": SEED,
                                  "seconds": perf_counter() - start})
    print(json.dumps({"forecast": {w: float(Fraction(c["forecast_probability"])) for w, c in charts.items()},
                      "probability_ranges": envelope}, indent=2))


if __name__ == "__main__":
    main()
