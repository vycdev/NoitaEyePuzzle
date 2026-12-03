"""Check core-fixed nulls, wrapping clocks and one optional reset omission."""

import json
import random
from collections import Counter, defaultdict
from functools import reduce
from itertools import permutations, product
from math import gcd
from time import perf_counter

from reset_clocks import (
    PACKETS, RESULTS, ROTATION_SEED, START, brute_cuts, control_fixture, distinct_comparisons,
    dump, legal_cuts, marker_stats, no_doubles, packet_max, read_inputs, readout, replay,
    rotate, tail,
)

GAP_SEED = 800802
GAP_CAP = 1000
PERIODS = range(2, 84)
ZERO = (0, 0, 0)


def open_gaps(bodies, rows):
    frozen_by_body = {name: set(range(START)) for name in bodies}
    for row in rows:
        for (name, start), stop in zip((row.left, row.right), row.ends):
            frozen_by_body[name].update(range(start, stop))
    gaps = {}
    for name, sequence in bodies.items():
        anchors = sorted(frozen_by_body[name]) + [len(sequence)]
        gaps[name] = [(first + 1, second) for first, second in zip(anchors, anchors[1:])
                      if first + 1 < second]
    return gaps


def admissible_gap(values, left, right):
    return values[0] != left and values[-1] != right and no_doubles(values)


def gap_packet(bodies, gaps, rng):
    tested, packet = 0, {}
    for name, sequence in bodies.items():
        sample = list(sequence)
        for start, stop in gaps[name]:
            values = list(sequence[start:stop])
            left = sequence[start - 1]
            right = sequence[stop] if stop < len(sequence) else None
            for _ in range(GAP_CAP):
                tested += 1
                rng.shuffle(values)
                if admissible_gap(values, left, right):
                    sample[start:stop] = values
                    break
            else:
                raise RuntimeError(f"gap acceptance cap at {name}[{start},{stop})")
        packet[name] = tuple(sample)
    return packet, tested


def checked_gap_packet(original, shuffled, rows, gaps):
    for name, sequence in shuffled.items():
        assert len(sequence) == len(original[name])
        assert no_doubles(sequence)
        cursor = 0
        for start, stop in gaps[name]:
            assert sequence[cursor:start] == original[name][cursor:start]
            assert Counter(sequence[start:stop]) == Counter(original[name][start:stop])
            cursor = stop
        assert sequence[cursor:] == original[name][cursor:]
    for row in rows:
        for (name, start), stop in zip((row.left, row.right), row.ends):
            assert shuffled[name][start:stop] == original[name][start:stop]


def distinct_counts(edges):
    groups = {(left[0], right[0], right[1] - left[1]) for left, right in edges}
    return len({pair[:2] for pair in groups}), len(groups)


def wrapping(totals):
    settings = {}
    for label, stats in totals.items():
        if not stats["conflicts"]:
            continue
        eligible = stats["hits"] + stats["conflicts"]
        pairs, groups = distinct_counts((left, right) for left, right, _, _ in eligible)
        if pairs < 4:
            continue
        divisor = reduce(gcd, (abs(a - b) for _, _, a, b in stats["conflicts"]))
        for period in PERIODS:
            if divisor % period == 0:
                settings[label, period] = pairs, groups, period
    return settings


def latest_two(bodies, rows, labels):
    endpoints = {(name, start) for row in rows for name, start in (row.left, row.right)}
    label_set = set(labels)
    result = {}
    for name, start in endpoints:
        found = defaultdict(list)
        for cell in range(start - 1, START - 1, -1):
            glyph = bodies[name][cell]
            if glyph in label_set and len(found[glyph]) < 2:
                found[glyph].append(cell)
        result[name, start] = found
    return result


def direct_observations(latest, rows, label):
    observations = {}
    for row in rows:
        left, right = row.left, row.right
        a, b = latest[left][label], latest[right][label]
        if a and b:
            observations[left, right] = a, b
    return observations


def replay_wrapping(latest, rows, labels):
    result = {}
    for label in labels:
        observations = direct_observations(latest, rows, label)
        distinct_pairs = len({frozenset((left[0], right[0])) for left, right in observations})
        if distinct_pairs < 4:
            continue
        differences = [
            (right[1] - b[0]) - (left[1] - a[0])
            for (left, right), (a, b) in observations.items()
        ]
        if not any(differences):
            continue
        groups = len({(left[0], right[0], right[1] - left[1]) for left, right in observations})
        for period in PERIODS:
            if all(difference % period == 0 for difference in differences):
                result[label, period] = distinct_pairs, groups, period
    return result


def skip_domains(bodies, label, edges):
    endpoints = defaultdict(set)
    for left, right in edges:
        endpoints[left[0]].add(left[1])
        endpoints[right[0]].add(right[1])
    options = {}
    for name, starts in endpoints.items():
        positions = [cell for cell in range(START, max(starts)) if bodies[name][cell] == label]
        previous = {}
        for start in sorted(starts):
            before = [cell for cell in positions if cell < start]
            previous[start] = before[::-1][:2]
        relevant_cells = sorted({cells[0] for cells in previous.values()})
        options[name] = {}
        for skip in [None] + relevant_cells:
            if any(cells == [skip] for cells in previous.values()):
                continue
            options[name][skip] = {
                start: start - (cells[1] if cells[0] == skip else cells[0])
                for start, cells in previous.items()
            }
    return options


def best_skip_plan(options, edges, body_order):
    names = [name for name in body_order if name in options]
    checks = defaultdict(list)
    for left, right in edges:
        other = left if names.index(left[0]) < names.index(right[0]) else right
        newly_placed = right if other == left else left
        checks[newly_placed[0]].append((other, newly_placed[1]))
    selected = {}
    chosen_ages = {}
    best = None

    def choose(i, skips):
        nonlocal best
        if best is not None and skips >= len(best):
            return
        if i == len(names):
            best = {name: value for name, value in selected.items() if value is not None}
            return
        name = names[i]
        for skip, ages in options[name].items():
            if all(chosen_ages[other][start] == ages[own_start]
                   for (other, start), own_start in checks[name]):
                selected[name] = skip
                chosen_ages[name] = ages
                choose(i + 1, skips + (skip is not None))

    choose(0, 0)
    return best


def omission(bodies, totals):
    qualifying, candidates = {}, {}
    for label, d in totals.items():
        if not d["conflicts"]:
            continue
        edges = [(left, right) for left, right, _, _ in d["hits"] + d["conflicts"]]
        pairs, groups = distinct_counts(edges)
        if pairs < 4:
            continue
        options = skip_domains(bodies, label, edges)
        possible = [
            (left, right) for left, right in edges
            if {ages[left[1]] for ages in options[left[0]].values()}
            & {ages[right[1]] for ages in options[right[0]].values()}
        ]
        candidates[label] = {
            "eligible_rows": len(edges),
            "eligible_pairs": pairs,
            "eligible_groups": groups,
            "pairs_with_an_individually_possible_row": distinct_counts(possible)[0],
            "impossible_rows": [edge for edge in edges if edge not in possible],
            "option_counts": {name: len(domain) for name, domain in options.items()},
        }
        if len(possible) < len(edges):
            continue
        chosen = best_skip_plan(options, edges, bodies)
        if chosen is not None:
            assert chosen
            qualifying[label] = ((pairs, groups, -len(chosen)), chosen)
    return qualifying, candidates


def replay_omission(bodies, latest, rows, labels):
    result, enumerated = {}, 0
    for label in labels:
        observations = direct_observations(latest, rows, label)
        pairs = {frozenset((left[0], right[0])) for left, right in observations}
        if len(pairs) < 4:
            continue
        if all(right[1] - left[1] == b[0] - a[0]
               for (left, right), (a, b) in observations.items()):
            continue
        candidate_cells, forbidden = defaultdict(set), defaultdict(set)
        for (left, right), (a, b) in observations.items():
            for (name, _), cells in ((left, a), (right, b)):
                candidate_cells[name].add(cells[0])
                if len(cells) == 1:
                    forbidden[name].add(cells[0])
        names = [name for name in bodies if name in candidate_cells]
        choices = [[None] + sorted(candidate_cells[name] - forbidden[name]) for name in names]
        best = None
        for values in product(*choices):
            enumerated += 1
            plan = dict(zip(names, values))
            count = sum(value is not None for value in values)
            if best is not None and count >= len(best):
                continue
            if all(
                (b[1] if b[0] == plan[right[0]] else b[0])
                - (a[1] if a[0] == plan[left[0]] else a[0])
                == right[1] - left[1]
                for (left, right), (a, b) in observations.items()
            ):
                best = {name: value for name, value in plan.items() if value is not None}
        if best is None:
            continue
        groups = {(left[0], right[0], right[1] - left[1]) for left, right in observations}
        for (left, right) in observations:
            ages = []
            for name, endpoint in (left, right):
                position = max(cell for cell in range(START, endpoint)
                               if cell != best.get(name) and bodies[name][cell] == label)
                ages.append(endpoint - position)
            assert ages[0] == ages[1] > 0
        result[label] = (len(pairs), len(groups), -len(best)), best
    return result, enumerated


def replace(bodies, name, cell, value):
    series = bodies[name]
    bodies[name] = series[:cell] + (value,) + series[cell + 1:]


def variant_scores(bodies, rows, comparisons, labels, totals=None):
    if totals is None:
        totals = marker_stats(bodies, comparisons, labels)
    positions = latest_two(bodies, rows, labels)
    wrapped = wrapping(totals)
    skipped, candidates = omission(bodies, totals)
    assert wrapped == replay_wrapping(positions, rows, labels)
    replayed, enumerated = replay_omission(bodies, positions, rows, labels)
    assert skipped == replayed
    return wrapped, skipped, candidates, enumerated


def wrap_and_omission_controls():
    bodies, rows, marker = control_fixture()
    comparisons = distinct_comparisons(rows)
    assert {values for values in permutations((0, 0, 1, 2)) if admissible_gap(values, 0, 1)} == {
        (1, 0, 2, 0), (2, 0, 1, 0)
    }

    five = dict(bodies)
    replace(five, "A", 32, 32)
    replace(five, "A", 27, marker)
    wrapped, _, _, _ = variant_scores(five, rows, comparisons, [marker])
    assert wrapped == {(marker, 5): (4, 4, 5)}
    six = dict(five)
    replace(six, "A", 27, 27)
    replace(six, "A", 26, marker)
    six_wrapped, _, _, _ = variant_scores(six, rows, comparisons, [marker])
    assert set(six_wrapped) == {(marker, period) for period in (2, 3, 6)}
    incompatible = dict(five)
    replace(incompatible, "E", 45, 49)
    replace(incompatible, "E", 44, marker)
    broken_wrap, _, _, _ = variant_scores(incompatible, rows, comparisons, [marker])
    assert not broken_wrap

    distractor = dict(bodies)
    replace(distractor, "E", 47, marker)
    _, skipped, _, _ = variant_scores(distractor, rows, comparisons, [marker])
    assert skipped == {marker: ((4, 4, -1), {"E": 47})}
    broken = dict(distractor)
    replace(broken, "E", 45, 49)
    replace(broken, "E", 44, marker)
    _, impossible, _, _ = variant_scores(broken, rows, comparisons, [marker])
    assert not impossible
    assert all(no_doubles(sequence) for packet in (five, six, incompatible, distractor, broken)
               for sequence in packet.values())
    return {
        "legal_tiny_gap_permutations": 2,
        "wrap_periods_at_delta_five": [period for _, period in wrapped],
        "wrap_periods_at_delta_six": sorted(period for _, period in six_wrapped),
        "wrap_periods_at_mixed_deltas_five_one": [],
        "omission_witness": skipped[marker],
        "bad_omission_witnesses": 0,
    }


def main():
    clock = perf_counter()
    controls = wrap_and_omission_controls()
    rows, bodies, companion, labels = read_inputs()
    comparisons = distinct_comparisons(rows)
    totals = marker_stats(bodies, comparisons, labels)
    assert readout(totals) == replay(companion, rows, labels)
    wrapped, skipped, candidates, observed_enumerated = variant_scores(bodies, rows, comparisons, labels, totals)
    gaps = open_gaps(bodies, rows)
    cuts = {name: legal_cuts(body) for name, body in bodies.items()}
    for name, sequence in companion.items():
        assert cuts[name] == brute_cuts(sequence)

    rotation_rng = random.Random(ROTATION_SEED)
    gap_rng = random.Random(GAP_SEED)
    resamples = {"rotation": [], "core_fixed": []}
    compared = Counter()
    prior = json.loads((RESULTS / "primary.json").read_text())
    for i in range(PACKETS):
        chosen = {name: rotation_rng.choice(cuts[name]) for name in bodies}
        assert list(chosen.values()) == prior["null_packets"][i]["cuts"]
        rotation = {name: rotate(body, chosen[name]) for name, body in bodies.items()}
        shuffled, attempts = gap_packet(bodies, gaps, gap_rng)
        checked_gap_packet(bodies, shuffled, rows, gaps)
        for kind, packet in (("rotation", rotation), ("core_fixed", shuffled)):
            counts = marker_stats(packet, comparisons, labels)
            assert readout(counts) == replay(packet, rows, labels)
            period_menu, skip_menu, _, enumerated = variant_scores(packet, rows, comparisons, labels, counts)
            compared[kind] += enumerated
            maxima = {
                "primary": packet_max(counts),
                "wrap": max(period_menu.values(), default=ZERO),
                "skip": max((score for score, _ in skip_menu.values()), default=ZERO),
                "max_equal_hit_pairs_without_veto": max(
                    (d["hit_pairs"] for d in counts.values() if not d["conflicts"]), default=0
                ),
            }
            if kind == "rotation":
                assert maxima["primary"] == prior["null_packets"][i]["max"]
            else:
                maxima["gap_attempts"] = attempts
            resamples[kind].append(maxima)

    observed = {
        "primary": packet_max(totals),
        "wrap": max(wrapped.values(), default=ZERO),
        "skip": max((score for score, _ in skipped.values()), default=ZERO),
    }
    tails = {kind: {test: tail(score, [packet[test] for packet in packets])
                    for test, score in observed.items()}
             for kind, packets in resamples.items()}
    result = {
        "controls": controls,
        "gaps": gaps,
        "gap_seed": GAP_SEED,
        "gap_draw_cap": GAP_CAP,
        "observed_scores": observed,
        "observed_wrapping_settings": [(label, period, score) for (label, period), score in wrapped.items()],
        "observed_omission_markers": skipped,
        "observed_skip_prefilter_candidates": candidates,
        "independent_product_plans_enumerated": {"eye": observed_enumerated, **compared},
        "null_packets": resamples,
        "null_family_inclusive_tails": tails,
        "conservative_variant_tails": {test: max(family[test] for family in tails.values())
                                       for test in ("wrap", "skip")},
        "elapsed_seconds": perf_counter() - clock,
    }
    dump("followups_abc.json", result)
    print(json.dumps({key: result[key] for key in
                      ("controls", "observed_scores", "observed_wrapping_settings", "observed_omission_markers",
                       "independent_product_plans_enumerated", "null_family_inclusive_tails",
                       "elapsed_seconds")}, indent=2))


if __name__ == "__main__":
    main()
