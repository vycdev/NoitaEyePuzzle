"""Tiny complete-deck and bank-draw oracles for the follow-up methods."""

import argparse
import itertools
from collections import Counter

from census import labeled_signature, separate_signature
from common import RESULTS, oracle, rng, save
from menu_size import sole_probability


def check_signatures():
    n, size, width = 3, 5, 4
    menu = oracle.menu(size, n)
    decks = list(itertools.permutations(range(size)))
    cribs = list(itertools.product(range(n), repeat=width))
    counts = Counter()
    for i, seed in enumerate(range(163260, 163296)):
        draw = rng(seed, "tiny")
        schedule, plant = draw.choice(menu), draw.choice(decks)
        named = draw.sample(range(size), (0, 1, 3, 4)[i % 4])
        completions = [deck for deck in decks if all(deck[p] == plant[p] for p in named)]
        fixed_slots, fixed_glyphs = [-1] * size, [-1] * size
        for p in named:
            fixed_slots[p] = fixed_glyphs[plant[p]] = plant[p]
        planted, _ = oracle.trace(draw.choice(cribs), plant, schedule)
        arbitrary = [draw.randrange(size)]
        for _ in range(width - 1):
            arbitrary.append(draw.choice([g for g in range(size) if g != arbitrary[-1]]))
        for candidate in cribs:
            identities, _ = oracle.trace(candidate, range(size), schedule)
            possible = {tuple(oracle.trace(candidate, deck, schedule)[0]) for deck in completions}
            counts["evaluated_complete_decks"] += len(completions)
            for wire in (planted, arbitrary):
                fit = tuple(wire) in possible
                first = labeled_signature(identities, fixed_slots) == labeled_signature(wire, fixed_glyphs)
                second = separate_signature(identities, fixed_slots) == separate_signature(wire, fixed_glyphs)
                assert first == second == fit
                counts["source_wire_cases"] += 1
                counts["fits"] += fit
    return dict(counts)


def check_menus():
    counts = Counter()
    for population in range(2, 10):
        for size in range(1, population + 1):
            pos = list(itertools.combinations(range(population), size - 1))
            null = list(itertools.combinations(range(population), size))
            for marked in range(population + 1):
                observed = (
                    sum(all(x >= marked for x in group) for group in pos) / len(pos),
                    sum(any(x < marked for x in group) for group in null) / len(null),
                    sum(sum(x < marked for x in group) == 1 for group in null) / len(null),
                )
                expected = sole_probability(population, marked, size)
                assert max(abs(a - b) for a, b in zip(observed, expected)) < 1e-13
                counts["parameter_cells"] += 1
                counts["explicit_subsets"] += len(pos) + len(null)
    return dict(counts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    args = parser.parse_args()
    out = {"utc": args.utc, "signatures": check_signatures(), "bank_draws": check_menus()}
    save(RESULTS / "method_audit.json", out)
    print(out)
