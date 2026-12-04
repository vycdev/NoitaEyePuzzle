"""Phase-only null with exact marginal checks for the W259 held-out increments."""

import itertools
import json
import random
import time
from collections import Counter, defaultdict
from fractions import Fraction

from replay import (OUTPUT, SIZES, charts, edge_data, independent_panel, leg_pairs,
                    phase_step, physical_labels)


COEFFICIENTS = (1, -1, -1, 1)


def null_chance(glyphs, pool_for_glyph, pools, positions, period):
    """Sum signed phase contributions over injective assignments in each pool."""
    coefficients = Counter()
    for glyph, coefficient in zip(glyphs, COEFFICIENTS):
        coefficients[glyph] += coefficient
    by_pool = defaultdict(list)
    for glyph, coefficient in coefficients.items():
        if coefficient:
            by_pool[pool_for_glyph[glyph]].append(coefficient)
    distribution = {0: 1}
    for group, weights in by_pool.items():
        available_phases = [positions[glyph] for glyph in pools[group]]
        partial = Counter(sum(w * phase for w, phase in zip(weights, assigned)) % period
                          for assigned in itertools.permutations(available_phases, len(weights)))
        combined = Counter()
        for a, first_count in distribution.items():
            for b, second_count in partial.items():
                combined[(a + b) % period] += first_count * second_count
        distribution = combined
    return Fraction(sum(distribution.get(step, 0) for step in {0, 1, period - 1}), sum(distribution.values()))


def qualify_marginal():
    # The oracle performs independent full renamings, retaining coordinates even
    # when several of the labels cancel in the marginal coefficient formula.
    positions = dict(enumerate(range(4)))
    for pools in ({0: [0, 1, 2, 3]}, {0: [0, 2], 1: [1, 3]}):
        membership = {glyph: group for group, members in pools.items() for glyph in members}
        assignments = [dict(zip(itertools.chain.from_iterable(pools.values()), itertools.chain.from_iterable(rows)))
                       for rows in itertools.product(*(itertools.permutations(p) for p in pools.values()))]
        for a, b, c, d in itertools.product(range(4), repeat=4):
            hits = 0
            for renamed in assignments:
                before = renamed[b] - renamed[a]
                after = renamed[d] - renamed[c]
                hits += (after - before) % 4 != 2
            exact = null_chance((a, b, c, d), membership, pools, positions, 4)
            assert exact == Fraction(hits, len(assignments))


def gather_steps(held, cells, position_tables):
    result = []
    for positions in position_tables:
        data = edge_data(held[0], cells, positions)
        qualified = []
        for first, second in sorted(held[1]):
            track, _ = data[first][2]
            distance = phase_step(data[first][2], data[second][2])
            if distance is not None:
                glyphs = tuple(cells[cell] for cell in first + second)
                qualified.append((glyphs, track, distance))
        result.append(qualified)
    return result


def phase_count(steps, ranks, renaming):
    phases = [ranks[glyph] // 2 for glyph in renaming]
    count = 0
    for (a, b, c, d), rail, _ in steps:
        delta = (phases[d] - phases[c]) - (phases[b] - phases[a])
        count += delta % SIZES[rail] in (0, 1, SIZES[rail] - 1)
    return count


def main():
    started = time.perf_counter()
    qualify_marginal()
    cells = physical_labels()
    legs = leg_pairs()
    training_cells = {cell for i in range(1, 10) for pair in legs[i] for cell in pair}
    held = independent_panel(legs, range(10, 19), training_cells)
    ranks = [{glyph: rank for rank, glyph in enumerate(chart)} for chart in charts()]
    steps = gather_steps(held, cells, ranks)
    membership = {glyph: tuple(rank[glyph] % 2 for rank in ranks) for glyph in range(83)}
    pools = {group: [glyph for glyph in range(83) if membership[glyph] == group]
             for group in sorted(set(membership.values()))}
    observed = [phase_count(chart_steps, positions, range(83)) for chart_steps, positions in zip(steps, ranks)]
    assert observed == [sum(distance <= 1 for _, _, distance in chart_steps) for chart_steps in steps]
    # The independent exact expectation uses a signed convolution. The shuffle
    # uses literal phase differences computed separately for each draw.
    marginal = []
    for positions, chart_steps in zip(ranks, steps):
        phases = {glyph: rank // 2 for glyph, rank in positions.items()}
        marginal.append([null_chance(glyphs, membership, pools, phases, SIZES[track])
                         for glyphs, track, _ in chart_steps])
    exact_means = [sum(row, Fraction(0, 1)) for row in marginal]
    rng = random.Random(25903)
    histogram = Counter()
    for _ in range(9999):
        renaming = list(range(83))
        for members in pools.values():
            shuffled = members[:]
            rng.shuffle(shuffled)
            for source, target in zip(members, shuffled):
                renaming[source] = target
        assert all(membership[glyph] == membership[rename] for glyph, rename in enumerate(renaming))
        histogram[tuple(phase_count(s, chart, renaming) for s, chart in zip(steps, ranks))] += 1
    at_least = sum(count for key, count in histogram.items() if sum(key) >= sum(observed))
    result = {
        "joint_membership_pool_sizes": [[group, len(labels)] for group, labels in pools.items()],
        "phase_transitions": [len(chart_steps) for chart_steps in steps],
        "observed_unit_or_zero_steps": observed,
        "observed_circular_distances": [[distance for _, _, distance in chart_steps] for chart_steps in steps],
        "exact_marginals": [[str(probability) for probability in row] for row in marginal],
        "exact_expected_legal_counts": [str(mean) for mean in exact_means],
        "exact_expected_legal_counts_decimal": [float(mean) for mean in exact_means],
        "shuffle_expected_legal_counts": [sum(key[i] * count for key, count in histogram.items()) / 9999
                                           for i in range(2)],
        "shuffle_histogram": [[list(key), count] for key, count in sorted(histogram.items())],
        "inclusive_upper_tail_pooled": (at_least + 1) / 10000,
        "inclusive_probability_of_zero_pooled": (histogram[0, 0] + (sum(observed) == 0)) / 10000,
        "marginal_oracle_cases": 512,
    }
    (OUTPUT / "phase.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({**result, "elapsed_seconds": time.perf_counter() - started}))


if __name__ == "__main__":
    main()
