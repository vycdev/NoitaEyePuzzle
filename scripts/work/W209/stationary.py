"""Couple a stationary hidden-role merger to an unmerged second-order chain."""

import bisect
import itertools
import time
from collections import Counter
from fractions import Fraction

import screen


HIDDEN = (83, 84)


def equilibrium(ordinary, arms, banks):
    """Solve the two hidden-role masses and then each ordinary mass."""
    weights = [{x: Fraction(1, len(bank)) for x in bank} for bank in banks]
    arm_sizes = Counter(arms.values())
    transition_sums = [
        [sum(weight.get(x, 0) for x in ordinary if arms[x] == arm) for weight in weights]
        for arm in range(2)
    ]
    n = len(ordinary)
    ordinary_mass = Fraction(n, n + 1)
    rhs0, rhs1 = (ordinary_mass * arm_sizes[arm] / n for arm in range(2))
    a = n + 1 - transition_sums[0][0]
    b = -transition_sums[0][1]
    c = -transition_sums[1][0]
    d = n + 1 - transition_sums[1][1]
    det = a * d - b * c
    z0 = (d * rhs0 - b * rhs1) / det
    z1 = (a * rhs1 - c * rhs0) / det
    masses = {x: (ordinary_mass + n * (z0 * weights[0].get(x, 0) + z1 * weights[1].get(x, 0))) / (n + 1)
              for x in ordinary}
    masses.update(zip(HIDDEN, (z0, z1)))
    assert sum(masses.values()) == 1
    assert z0 + z1 == Fraction(1, n + 1)
    return masses, weights


def hidden_law(glyph, arms, banks):
    ordinary = [x for x in screen.LABELS if x != glyph]
    transitions = {
        x: tuple(HIDDEN[arms[x]] if other == glyph else other
                 for other in screen.LABELS if other != x)
        for x in ordinary
    }
    transitions.update(zip(HIDDEN, banks))
    mass, bank_weights = equilibrium(ordinary, arms, banks)
    hidden_pairs = {}
    incoming = Counter()
    for first, choices in transitions.items():
        weight = mass[first] / len(choices)
        for second in choices:
            hidden_pairs[first, second] = weight
            incoming[second] += weight
    assert dict(incoming) == mass
    return transitions, hidden_pairs, mass, bank_weights


def observable_label(hidden, glyph):
    return glyph if hidden in HIDDEN else hidden


def observed_law(glyph, coordinate, digits, hidden_steps, hidden_pairs, mass, bank_weights):
    # Construct the unmerged law directly from the two observed symbols.
    bank_sets = tuple(tuple(x for x in screen.LABELS if x != glyph and x // 25 == d) for d in digits)
    ordinary_steps = {b: tuple(x for x in screen.LABELS if x != b) for b in screen.LABELS if b != glyph}
    steps = {}
    for a, b in itertools.permutations(screen.LABELS, 2):
        steps[a, b] = bank_sets[screen.ARMS[a][coordinate]] if b == glyph else ordinary_steps[b]
    pairs = Counter()
    preimages = {}
    for (a, b), weight in hidden_pairs.items():
        key = (observable_label(a, glyph), observable_label(b, glyph))
        pairs[key] += weight
        # A first-position hidden role is identified by its disjoint output
        # bank, and a second-position role by the entering predecessor.
        assert key not in preimages
        preimages[key] = (a, b)

    projected_steps = {h: tuple(observable_label(x, glyph) for x in step)
                       for h, step in hidden_steps.items()}
    for (a, b), step in steps.items():
        latent = HIDDEN[screen.ARMS[a][coordinate]] if b == glyph else b
        assert projected_steps[latent] == step

    # Exact stationarity check on the observed pair chain, grouping predecessor
    # weights when its current glyph is ordinary and by arm when it is special.
    center_incoming = [sum(weight for (a, b), weight in pairs.items()
                           if b == glyph and screen.ARMS[a][coordinate] == arm)
                       for arm in range(2)]
    for a, b in steps:
        if a == glyph:
            predicted = sum(value * bank.get(b, 0) for value, bank in zip(center_incoming, bank_weights))
        else:
            predicted = mass[a] / len(ordinary_steps[a])
        assert pairs[a, b] == predicted
    return steps, pairs, preimages


def sample_index(options, uniform):
    return options[int(uniform * len(options))]


def build_packet(case):
    source = screen.rng(31, case)
    glyph = source.choice(screen.LABELS)
    coordinate = source.randrange(3)
    digits = source.sample(range(4), 2)
    arms = {x: int((x // screen.COORDINATES[coordinate]) % 5 > 1)
            for x in screen.LABELS if x != glyph}
    banks = tuple(tuple(x for x in screen.LABELS if x != glyph and digit * 25 <= x < (digit + 1) * 25)
                  for digit in digits)
    hidden_steps, hidden_pairs, mass, weights = hidden_law(glyph, arms, banks)
    observed_steps, pairs, preimages = observed_law(
        glyph, coordinate, digits, hidden_steps, hidden_pairs, mass, weights
    )
    initial_pairs = sorted(pairs)
    edges = list(itertools.accumulate(pairs[pair] for pair in initial_pairs))
    cutoffs = [float(edge) for edge in edges]
    assert cutoffs[-1] == 1
    hidden_words = []
    observed_words = []
    for length in screen.LENGTHS:
        head = initial_pairs[bisect.bisect_right(cutoffs, source.random())]
        hidden_word = list(preimages[head])
        observed_word = list(head)
        for _ in range(2, length):
            uniform = source.random()
            hidden_word.append(sample_index(hidden_steps[hidden_word[-1]], uniform))
            observed_word.append(sample_index(observed_steps[tuple(observed_word[-2:])], uniform))
        assert [observable_label(x, glyph) for x in hidden_word] == observed_word
        hidden_words.append(hidden_word)
        observed_words.append(observed_word)
    return hidden_words, observed_words, {
        "target": [glyph, coordinate], "digits": digits,
        "initial_support": len(initial_pairs), "kernel_pairs_verified": len(observed_steps),
    }


def main():
    started = time.monotonic()
    records = []
    for case in range(24):
        hidden, observed, truth = build_packet(case)
        glyph, _ = truth["target"]
        replay = [[observable_label(x, glyph) for x in word] for word in hidden]
        assert screen.build_plan(replay) == screen.build_plan(observed)
        result = screen.score(observed, 30, case)
        screen.save_compact(screen.BULK / f"stationary_hidden{case:02d}.json", hidden)
        records.append({"case": case, "truth": truth, "score": result})
    screen.write_json(screen.RESULTS / "stationary.json", {
        "cases": records, "seconds": time.monotonic() - started,
        "qualified": sum(row["score"]["qualified"] for row in records),
        "kernel_pairs_verified": sum(row["truth"]["kernel_pairs_verified"] for row in records),
        "coupled_cells": 24 * sum(screen.LENGTHS),
    })


if __name__ == "__main__":
    main()
