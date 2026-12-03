"""Choose which six references to acquire without looking at their glyphs."""

from collections import Counter
from functools import lru_cache, reduce
from itertools import combinations
from operator import or_
from time import perf_counter

import coverage
import screen


SEEDS = range(823001, 823129)
POLICIES = ("first_six", "frequency_greedy", "withheld_support_upper_bound")
ROW_COUNT = 2 * len(screen.LETTERS)


def as_mask(rows):
    return sum(1 << (screen.LETTERS.index(letter) + 26 * state) for state, letter in rows)


def read_design(source, recipes):
    reference_rows = []
    target_rows = []
    for recipe in recipes:
        start, boundary, interior = (recipe[k] for k in ("start", "boundary", "interior"))
        text = source[start:start + 40]
        switched = text[boundary:boundary + 4]
        base = text[:interior] + text[interior + 1:boundary] + text[boundary + 4:]
        reference_rows.append({(0, c) for c in base} | {(1, c) for c in switched})
        target_rows.append({(0, text[boundary + 4])} | {(1, c) for c in switched})
    return reference_rows[6:], target_rows[:6]


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def greedy(masks, weights, menus, source_frequency):
    chosen = []
    covered = 0
    alternative = set()
    for _ in range(6):
        available = [i for i in range(len(masks)) if i not in chosen]
        best = max(available, key=lambda x: sum(weights[i] for i in bits(masks[x] & ~covered)))
        reference = max(available, key=lambda x: sum(
            source_frequency[letter] * (4 if state else 1) for state, letter in menus[x] - alternative
        ))
        assert best == reference
        chosen.append(best)
        covered |= masks[best]
        alternative.update(menus[reference])
    return tuple(chosen)


def coverage_count(union, targets):
    return sum(target & union == target for target in targets)


def exhaustive(masks, targets):
    ceiling = coverage_count(reduce(or_, masks, 0), targets)
    best_choice = None
    best_hits = -1
    for passed, choice in enumerate(combinations(range(len(masks)), 6), 1):
        union = reduce(or_, (masks[index] for index in choice), 0)
        hits = coverage_count(union, targets)
        if hits == ceiling:
            return choice, hits, passed
        if hits > best_hits:
            best_choice = choice
            best_hits = hits
    return best_choice, best_hits, passed


def minimum_cover_optimum(menus, targets):
    incident = {row: [menu for menu in menus if row in menu] for row in set().union(*targets)}

    @lru_cache(maxsize=None)
    def necessary(remaining):
        if not remaining:
            return 0
        pivot = min(remaining, key=lambda row: (len(incident[row]), row))
        candidate = min((1 + necessary(remaining - choice) for choice in incident[pivot]), default=25)
        return min(candidate, 25)

    minimum_examples = [0]
    for windows in range(1, len(targets) + 1):
        minimum_examples.append(min(necessary(frozenset().union(*subset)) for subset in combinations(targets, windows)))
    return max(windows for windows, need in enumerate(minimum_examples) if need <= 6), minimum_examples


def guide(source, frequencies, weights, recipes, work):
    menus, targets = read_design(source, recipes)
    masks = [as_mask(rows) for rows in menus]
    demands = [as_mask(rows) for rows in targets]
    chosen, optimum, checked = exhaustive(masks, demands)
    confirmed, min_examples = minimum_cover_optimum(menus, targets)
    assert confirmed == optimum
    work["six_subsets_checked"] += checked
    work["independent_target_window_unions"] += 2 ** len(targets) - 1
    policies = {
        "first_six": tuple(range(6)),
        "frequency_greedy": greedy(masks, weights, menus, frequencies),
        "withheld_support_upper_bound": chosen,
    }
    hits = {
        name: sum(demand <= set().union(*(menus[index] for index in choice)) for demand in targets)
        for name, choice in policies.items()
    }
    assert hits["withheld_support_upper_bound"] == optimum
    assert all(0 <= count <= optimum for count in hits.values())
    return policies, hits, min_examples


def run():
    started = perf_counter()
    source = screen.verse()
    frequencies = Counter(source)
    weights = [frequencies[screen.LETTERS[index % 26]] * (1 if index < 26 else 4) for index in range(ROW_COUNT)]
    matrix = {
        policy: {planted: {name: Counter() for name in screen.LAWS} for planted in screen.LAWS}
        for policy in POLICIES
    }
    minimum_for_four = Counter()
    work = Counter()
    seeds = {}
    unused_offset_counts = Counter()
    for seed in SEEDS:
        charts, recipes = screen.draw(source, seed, 30)
        policies, hits, minima = guide(source, frequencies, weights, recipes, work)
        minimum_for_four[minima[4]] += 1
        seeds[seed] = {"chosen": policies, "row_support_hits": hits, "minimum_for_k_windows": minima}
        for planted, duration in screen.LAWS.items():
            train, withheld, answers = coverage.prepare(source, recipes, charts, duration)
            for policy, chosen in policies.items():
                subset = [train[index] for index in chosen]
                for name in screen.LAWS:
                    scored = coverage.compare(
                        name, planted, subset, withheld, answers, matrix[policy][planted][name], unused_offset_counts, work,
                    )
                    if planted == name == "four":
                        assert scored == hits[policy]
    four_fits = {p: {law: results["four"]["qualifying"] for law, results in arms.items()} for p, arms in matrix.items()}
    without_withheld = four_fits["frequency_greedy"]
    passes = without_withheld["four"] >= 96 and without_withheld["one"] <= 16 and without_withheld["persistent"] <= 16
    screen.write(screen.RESULTS / "acquisition.json", {
        "four_fit_qualifying_by_policy": four_fits, "greedy_qualified": passes, "matrix": matrix,
        "minimum_reference_count_for_four_windows": minimum_for_four, "seed_cases": seeds, "work_replayed": work,
        "seeds": [SEEDS.start, SEEDS.stop - 1], "runtime_seconds": round(perf_counter() - started, 6),
        "recipe": "python3 -B scripts/work/W082/acquisition.py",
    })
    print({"four_fit_qualifying": four_fits, "greedy_passes": passes, "work_replayed": dict(work)})


if __name__ == "__main__":
    run()
