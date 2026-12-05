"""Repertoire certificates for relaxed variants of the W407 title clock."""

import itertools
import json
import math
import time
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import replace
from functools import lru_cache, reduce
from operator import and_

from trial import (
    ALPHABET, EXPANDED_PALETTE, LENGTHS, NOTE, RESULT, SAMPLES,
    STRICT_PALETTE, TITLES, eye_input, menu, replay, steps, trace,
)

SIZE = 83
PALETTES = tuple(frozenset(map(ALPHABET.index, palette))
                 for palette in (STRICT_PALETTE, EXPANDED_PALETTE))
SCHEDULE_CUTS = {
    "regular": (), "early-33": (34,), "one-shot": (35,),
    "late-35": (36,), "repeat-35": (35, 70, 105),
}


@lru_cache(maxsize=None)
def allowed_rotations(size, palette):
    return tuple(tuple((letter + phase) % size for letter in palette) for phase in range(size))


@lru_cache(maxsize=None)
def allowed_by_rank(size, palette):
    return tuple(tuple(phase for phase in range(size) if (rank - phase) % size in palette)
                 for rank in range(size))


@lru_cache(maxsize=None)
def allowed_masks(size, palette):
    return tuple(sum(1 << phase for phase in choices)
                 for choices in allowed_by_rank(size, palette))


@lru_cache(maxsize=None)
def packed_matrix(size, palette, width):
    return tuple(sum(1 << (phase * width) for phase in choices)
                 for choices in allowed_by_rank(size, palette))


@lru_cache(maxsize=None)
def group_cost(cells, palette, size=SIZE):
    """Return exclusions for a translated repertoire and for any subset of its size."""
    counts = Counter(cells)
    if not counts:
        return (0, 0)
    best_shifted = max(sum(counts[rank] for rank in rotation)
                       for rotation in allowed_rotations(size, palette))
    best_naming = sum(counts[rank] for rank, _ in counts.most_common(len(palette)))

    # Check feasibility by intersection. Check a positive cost by adding the
    # allowed-shift matrix's Boolean rows, packed with enough room per column.
    masks = allowed_masks(size, palette)
    common = reduce(and_, (masks[rank] for rank in counts), (1 << size) - 1)
    assert bool(common) == (best_shifted == len(cells))
    if not common:
        width = len(cells).bit_length()
        matrix = packed_matrix(size, palette, width)
        summed = sum(matrix[rank] for rank in cells)
        mask = (1 << width) - 1
        independently_best = max((summed >> (width * phase)) & mask for phase in range(size))
        assert independently_best == best_shifted

    # In each frequency layer at most |palette| ranks can contribute a cell.
    frequencies = list(counts.values())
    independent_naming = sum(min(len(palette), sum(freq >= layer for freq in frequencies))
                             for layer in range(1, max(frequencies) + 1))
    assert independent_naming == best_naming
    return len(cells) - best_shifted, len(cells) - best_naming


def derotate(rows, base):
    return tuple(tuple((rank - base[cell]) % SIZE for cell, rank in enumerate(row))
                 for row in rows)


def groups(rows, cuts, period):
    ends = (0, *cuts, max(map(len, rows)))
    output = [bytes(sorted(rank for row in rows for rank in row[first:last:period]))
              for start, last in zip(ends, ends[1:]) for first in range(start, start + period)]
    assert sum(map(len, output)) == sum(map(len, rows))
    packed = defaultdict(list)
    for row in rows:
        for cell, rank in enumerate(row):
            packed[bisect_right(cuts, cell), cell % period].append(rank)
    assert Counter(bucket for bucket in output if bucket) == Counter(
        bytes(sorted(bucket)) for bucket in packed.values()
    )
    return output


def profile(rows, cuts, period):
    buckets = groups(rows, cuts, period)
    return [[sum(group_cost(bucket, palette)[kind] for bucket in buckets) for kind in range(2)]
            for palette in PALETTES]


def sum_matrices(matrices):
    return [[sum(matrix[p][k] for matrix in matrices) for k in range(2)] for p in range(2)]


def minima(matrices):
    return [[min(matrix[p][k] for matrix in matrices) for k in range(2)] for p in range(2)]


def all_cuts(rows, period):
    maximum = max(map(len, rows))
    per_panel = [[profile((row,), (cut,), period) for cut in range(1, maximum)]
                 for row in rows]
    pooled = [profile(rows, (cut,), period) for cut in range(1, maximum)]
    regular_pooled = profile(rows, (), period)
    regular_panels = [profile((row,), (), period) for row in rows]
    pooled_min = minima([regular_pooled, *pooled])
    panel_min = [minima([regular, *values]) for regular, values in zip(regular_panels, per_panel)]
    return {
        "minimum_shared_cut_pooled_offsets": pooled_min,
        "minimum_shared_cut_panel_offsets": minima([
            sum_matrices(regular_panels),
            *(sum_matrices(matrices) for matrices in zip(*per_panel)),
        ]),
        "minimum_panel_cut_panel_offsets": sum_matrices(panel_min),
        "individual_minima": panel_min,
        "pooled_positive_cut_counts": [
            [sum(matrix[p][k] > 0 for matrix in pooled) for k in range(2)] for p in range(2)
        ],
    }


def scheduled_profiles(rows, period):
    output = {}
    for label, cuts in SCHEDULE_CUTS.items():
        panel = [profile((row,), cuts, period) for row in rows]
        output[label] = {"pooled": profile(rows, cuts, period),
                         "separate_sum": sum_matrices(panel), "panels": panel}
    return output


def plaintext_ranks(passage):
    return tuple(tuple(ALPHABET.index(letter) for letter in passage[37 * i:37 * i + length])
                 for i, length in enumerate(LENGTHS))


def fixed_costs(rows, offers):
    result = {}
    for offer in offers:
        phase = trace(offer, max(LENGTHS))
        assert phase == replay.phases(offer.order, offer.title, offer.count,
                                      offer.repeat, max(LENGTHS))
        texts = derotate(rows, phase)
        label_counts = Counter(itertools.chain.from_iterable(texts))
        chars = bytes(sorted(label_counts.elements()))
        outside = [sum(count for rank, count in label_counts.items() if rank not in palette)
                   for palette in PALETTES]
        assert all(count == sum(rank not in palette for row in texts for rank in row)
                   for palette, count in zip(PALETTES, outside))
        result[offer.name] = {
            "distinct_derotated_ranks": len(label_counts),
            "fixed_cost": outside,
            "any_static_naming": [group_cost(chars, palette)[1] for palette in PALETTES],
        }
    return result


def tiny_controls():
    cases = 0
    for size in (5, 7, 9):
        palette = frozenset((0, 2, size - 1))
        all_subsets = list(itertools.combinations(range(size), len(palette)))
        for sample in itertools.combinations_with_replacement(range(size), 4):
            costs = group_cost(bytes(sample), palette, size)
            known = min(sum((rank - phase) % size not in palette for rank in sample)
                        for phase in range(size))
            free = min(sum(rank not in subset for rank in sample) for subset in all_subsets)
            assert costs == (known, free)
            cases += 1
    return cases


def synthetic_controls(offers, printed, cycles_only):
    checks = Counter()
    for palette in PALETTES:
        assert group_cost(bytes(range(SIZE)), palette) == (SIZE - len(palette),) * 2
        checks["all_rank_negatives"] += 1

    for passage in SAMPLES.values():
        normal = plaintext_ranks(passage)
        for offer in offers:
            cuts = SCHEDULE_CUTS[offer.name]
            for order in (TITLES, TITLES[5:] + TITLES[:5]):
                instance = replace(offer, order=order)
                phases = replay.phases(order, offer.title, offer.count, offer.repeat, max(LENGTHS))
                assert phases == trace(instance, max(LENGTHS))
                for starts in ((0,) * 9, (17,) * 9, tuple(range(1, 10))):
                    shared = len(set(starts)) == 1
                    for renamed in (False, True):
                        source = [
                            tuple((((7 * rank + 19) if renamed else rank) + phases[t] + start) % SIZE
                                  for t, rank in enumerate(row))
                            for row, start in zip(normal, starts)
                        ]
                        printed_rows = derotate(source, printed)
                        residue_rows = derotate(source, cycles_only)
                        if order == TITLES:
                            groups_to_test = [(printed_rows, 1), (residue_rows, 14)]
                        else:
                            groups_to_test = [(residue_rows, 14)]
                        for rows, period in groups_to_test:
                            targets = [profile((row,), cuts, period) for row in rows]
                            if shared:
                                targets.append(profile(rows, cuts, period))
                            for target in targets:
                                if renamed:
                                    assert [cost[1] for cost in target] == [0, 0]
                                else:
                                    assert target == [[0, 0], [0, 0]]
                                checks["bilingual_group_profiles"] += 1
                        if not renamed and starts == (0,) * 9 and order == TITLES:
                            fixed = fixed_costs(source, [offer])[offer.name]
                            assert fixed["fixed_cost"] == fixed["any_static_naming"] == [0, 0]
                            checks["bilingual_fixed_profiles"] += 1
    return checks


def main():
    started = time.monotonic()
    assert "Follow-up 2 as fixed before running" in NOTE.read_text(encoding="utf-8")
    offers = menu()[:5]
    normal = next(offer for offer in offers if offer.name == "regular")
    printed = trace(normal, max(LENGTHS))
    total = sum(steps(TITLES))
    assert total == 223
    cycle_phase = tuple((total * (t // 14)) % SIZE for t in range(max(LENGTHS)))
    checks = synthetic_controls(offers, printed, cycle_phase)
    checks["tiny_rotation_and_naming"] = tiny_controls()
    pretarget = time.monotonic() - started

    wires, labels, _ = eye_input()
    ranks = {label: rank for rank, label in enumerate(labels)}
    rows = tuple(tuple(ranks[label] for label in wire[2:]) for wire in wires.values())
    variances = {
        mode: {
            "scheduled": scheduled_profiles(adjusted, period),
            "single_cut": all_cuts(adjusted, period),
        }
        for mode, adjusted, period in (
            ("printed", derotate(rows, printed), 1),
            ("any_title_order", derotate(rows, cycle_phase), 14),
        )
    }
    result = {
        "dimensions": "[strict, expanded][fixed naming, arbitrary naming per group]",
        "palette_sizes": [len(palette) for palette in PALETTES],
        "regular_cycle_sum": total,
        "title_id_orders": math.factorial(14),
        "distinct_title_step_orders": math.factorial(14) // math.prod(
            math.factorial(frequency) for frequency in Counter(steps(TITLES)).values()
        ),
        "checked_group_cache": group_cost.cache_info()._asdict(),
        "pretarget_seconds": pretarget,
        "positive_and_negative_controls": checks,
        "fixed_clocks": fixed_costs(rows, offers),
        "relaxed_clocks": variances,
        "seconds": time.monotonic() - started,
    }
    (RESULT / "bounds.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for key in ("palette_sizes", "distinct_title_step_orders", "checked_group_cache",
                "positive_and_negative_controls", "fixed_clocks", "seconds"):
        print(f"{key} {result[key]}")
    for mode, values in variances.items():
        print(mode, "scheduled", {
            label: (scores["pooled"], scores["separate_sum"])
            for label, scores in values["scheduled"].items()
        })
        print(mode, "single_cut", {key: value for key, value in values["single_cut"].items()
                                   if key != "individual_minima"})


if __name__ == "__main__":
    main()
