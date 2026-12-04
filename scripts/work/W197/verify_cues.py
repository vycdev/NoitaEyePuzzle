"""Replay all W197 cue-table decisions and integrate exact annotation-error laws."""

import random
from collections import Counter, defaultdict
from itertools import product
from time import perf_counter

import cue_tables as grid
import endpoint_screen as model
from audit import independent_index, literal_source, mask_contains, mismatch_counts
from precision import replay_options
from scripts.work.W103.replay import wire_by_source_slot
from scripts.work.W154.replay import graph_summary
from verify_screen import graph_edges, graph_frontier, verify_population

w177 = model.w177
ERROR_PAIRS = tuple(product(range(-2, 3), repeat=2))
P_GRID = tuple(range(10, 21))


def union_bits(wiring, windows):
    bits = 0
    for p, maps in enumerate(wiring):
        edges = [graph_edges(maps, receiver, span) for receiver, span in enumerate(windows, 1)
                 if span is not None]
        if not graph_summary(edges)["rejected"]:
            bits |= 1 << p
    return bits


def replay_predictions(packet, old, predictions, index):
    rows = packet["rows"]
    menus = [[list(w) for w in w177.GEOMETRIES
              if w[1] == start and w[2] <= 18 and mask_contains(w, "hinted")]
             for start in packet["starts"]]
    assert menus == old["menus"]
    table, checks = graph_frontier(rows, menus)
    assert table == old["table"] and checks == old["union_checks"]
    options = [[(menu.index(hit[2]), hit) for hit in leg if hit[2] in menu]
               for menu, leg in zip(menus, replay_options(rows, index))]
    map_options = [[wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
                   for periods in w177.PERIODS]

    def narrow(mode, leg, cue):
        radius = {"narrow0": 0, "narrow1": 1, "narrow2": 2, "nearest2": 2, "start": 26}[mode]
        available = options[leg]
        if mode == "nearest2":
            available = sorted(available, key=lambda item: abs(item[1][2][-1] - cue))
        return next((i for i, hit in available if abs(hit[2][-1] - cue) <= radius), -1)

    joint_widths = defaultdict(list)
    for p, pairs in enumerate(table):
        for i, j in pairs:
            widths = menus[0][i][2], menus[1][j][2]
            joint_widths[widths].append([i, j, 1 << p])

    def joint(mode, cue_left, cue_right):
        if mode == "joint0":
            at_width = joint_widths[cue_left, cue_right]
            return at_width[0] if len(at_width) == 1 else [-1, -1, 0]
        categories = ([], [], [])
        for left, right in product(range(cue_left - 2, cue_left + 3),
                                   range(cue_right - 2, cue_right + 3)):
            agreement = (left == cue_left) + (right == cue_right)
            categories[agreement].extend(joint_widths[left, right])
        highest = next((items for items in reversed(categories) if items), [])
        return highest[0] if len(highest) == 1 else [-1, -1, 0]

    closed = {}

    def bits(i, j):
        if (i, j) not in closed:
            spans = [menu[n] if n >= 0 else None for menu, n in zip(menus, (i, j))]
            closed[i, j] = union_bits(map_options, spans)
        return closed[i, j]

    for mode in grid.MODES[:4]:
        left = [narrow(mode, 0, cue) for cue in grid.CUES]
        right = [narrow(mode, 1, cue) for cue in grid.CUES]
        repeated = [[i, j, bits(i, j)] for i, j in product(left, right)]
        assert repeated == predictions["predictions"][mode]
    for mode in grid.MODES[4:]:
        assert [joint(mode, a, b) for a, b in grid.PAIR_CUES] == predictions["predictions"][mode]
    assert len(closed) == predictions["narrow_closure_pairs"]
    a, b = packet["lengths"]
    baseline = [narrow("start", 0, a), narrow("start", 1, b)]
    baseline.append(bits(*baseline))
    for mode, old_name in (("narrow1", "tolerance1"), ("narrow2", "tolerance2"), (None, "start")):
        actual = baseline if mode is None else predictions["predictions"][mode][grid.cue_index((a, b))]
        recorded = old["modes"][old_name]
        windows = [menu[i] if i >= 0 else None for menu, i in zip(menus, actual[:2])]
        assert windows == [choice[2] if choice else None for choice in recorded["choices"]]
        assert actual[2] == sum(1 << p for p in recorded["periods"][2])
    return baseline


def load_and_replay(stem, index, seeds=None, verify=verify_population):
    files = model.paths(stem)
    raw, truth, sealed = (w177.read(files[k]) for k in ("public", "truth", "seal"))
    cue_path = grid.table_path(stem)
    cue_table = w177.read(cue_path)
    assert truth["protocol"] == sealed["protocol"] == model.protocol_pin()
    assert cue_table["protocol"] == grid.section_pin(1)
    assert cue_table["cues"] == list(map(list, grid.PAIR_CUES))
    assert cue_table["modes"] == list(grid.MODES)
    assert cue_table["public"] == sealed["public"] == w177.digest(files["public"])
    assert cue_table["base_seal"] == w177.digest(files["seal"])
    assert verify(raw, truth, *(seeds or grid.COHORTS[stem])) == [8] * 6
    assert len(raw) == len(truth["packets"]) == len(sealed["packets"]) == len(cue_table["packets"]) == 144
    groups = {}
    closure_pairs = 0
    for packet, expected, old, cue in zip(raw, truth["packets"], sealed["packets"], cue_table["packets"]):
        assert packet["id"] == old["id"] == cue["id"] == expected["id"]
        baseline = replay_predictions(packet, old, cue, index)
        chart, bank = expected["chart"], expected["bank"]
        tracts = expected["tracts"]
        source = literal_source(packet["rows"], w177.PERIODS[expected["tuple_index"]],
                                chart, tuple(map(tuple, bank)))
        assert source == [list(map(tuple, row)) for row in expected["source"]]
        assert [leg for leg, n in enumerate(mismatch_counts(source, tracts), 1) if n] == (
            [] if expected["absent"] is None else [expected["absent"]])
        truth_ids = [menu.index(tract) for menu, tract in zip(old["menus"], tracts)]
        true_decision = [*truth_ids, 1 << expected["tuple_index"]]
        group = groups.setdefault(expected["seed"], {})
        group[expected["arm"]] = {"packet": packet, "cue": cue["predictions"], "truth": true_decision,
                                  "baseline": baseline, "tracts": tracts}
        closure_pairs += cue["narrow_closure_pairs"]
    assert all(set(group) == set(w177.ARMS) for group in groups.values())
    pins = {k: w177.digest(path) for k, path in {**files, "cue_table": cue_path}.items()}
    report = {"draws": truth["counts"], "pins": pins, "narrow_graph_pairs": closure_pairs,
              "predictions": len(raw) * len(grid.PAIR_CUES) * len(grid.MODES),
              "chart_cells": len(raw) * 78}
    return groups, report


def outcome(group, mode, cues):
    ix = grid.cue_index(cues)
    plant = group["two"]
    exact = int(plant["cue"][mode][ix] == plant["truth"])
    false_duals = [int(all(i >= 0 for i in group[arm]["cue"][mode][ix][:2]))
                   for arm in ("one", "renamed")]
    return (exact, *false_duals)


def quality_cases(groups, mode):
    result = []
    observed = [0, 0, 0]
    for seed, group in sorted(groups.items()):
        plant = group["two"]
        widths = [item[2] for item in plant["tracts"]]
        actual_cue = plant["packet"]["lengths"]
        actual = outcome(group, mode, actual_cue)
        observed = [a + b for a, b in zip(observed, actual)]
        errors = [outcome(group, mode, (widths[0] + a, widths[1] + b)) for a, b in ERROR_PAIRS]
        result.append({"seed": seed, "observed": actual, "outcomes": errors})
    return result, observed


def qualification_dp(distributions, needed, false_limit):
    # All weights are integers. States that overrun a false-call limit cannot recover.
    states = {(0, 0, 0): 1}
    denominator = 1
    for distribution in distributions:
        next_states = defaultdict(int)
        for (exact, one, renamed), accumulated in states.items():
            for (hit, false_one, false_renamed), weight in distribution.items():
                if one + false_one <= false_limit and renamed + false_renamed <= false_limit:
                    state = min(needed, exact + hit), one + false_one, renamed + false_renamed
                    next_states[state] += accumulated * weight
        states = next_states
        denominator *= sum(distribution.values())
    numerator = sum(weight for (exact, _, _), weight in states.items() if exact == needed)
    return numerator, denominator


def independent_tail(distributions, needed):
    """Polynomial coefficients when a cohort cannot make any false calls."""
    coefficients = [1]
    for d in distributions:
        assert set(d) <= {(0, 0, 0), (1, 0, 0)}
        misses, hits = d.get((0, 0, 0), 0), d.get((1, 0, 0), 0)
        zero_times = [value * misses for value in coefficients] + [0]
        one_times = [0] + [value * hits for value in coefficients]
        coefficients = [a + b for a, b in zip(zero_times, one_times)]
    return sum(coefficients[needed:]), sum(coefficients)


def validate_dp():
    rng = random.Random(202612032219876)
    checks = 0
    for n, needed, limit in product(range(1, 6), range(1, 5), (0, 1, 2)):
        distributions = []
        for _ in range(n):
            dist = Counter()
            for vector in product(range(2), repeat=3):
                drawn = rng.randrange(3)
                if drawn:
                    dist[vector] = drawn
            distributions.append(dist)
        lists = [list(dist.elements()) for dist in distributions]
        # Iterate over distinct outcomes and their multiplicities.
        count = 0
        for combination in product(*(dist.items() for dist in distributions)):
            totals = tuple(map(sum, zip(*(vector for vector, _ in combination))))
            weight = 1
            for _, value in combination:
                weight *= value
            if totals[0] >= needed and totals[1] <= limit and totals[2] <= limit:
                count += weight
        denom = 1
        for options in lists:
            denom *= len(options)
        assert qualification_dp(distributions, needed, limit) == (count, denom)
        checks += 1
    return checks


def review_curve(cases, needed):
    curves = {}
    polynomial_checks = 0
    for radius in (1, 2):
        band = []
        for k in P_GRID:
            weights = {0: 2 * radius * k}
            weights.update({d: 20 - k for d in range(-radius, radius + 1) if d})
            denominator = sum(weights.values()) ** 2
            distributions = []
            for case in cases:
                dist = Counter()
                for (a, b), vector in zip(ERROR_PAIRS, case["outcomes"]):
                    mass = weights.get(a, 0) * weights.get(b, 0)
                    if mass:
                        dist[tuple(vector)] += mass
                assert sum(dist.values()) == denominator
                distributions.append(dist)
            numerator, total = qualification_dp(distributions, needed, 4)
            assert total == denominator ** len(cases)
            if all(set(d) <= {(0, 0, 0), (1, 0, 0)} for d in distributions):
                assert independent_tail(distributions, needed) == (numerator, total)
                polynomial_checks += 1
            expectations = [sum(vector[i] * w for d in distributions for vector, w in d.items()) / denominator
                            for i in range(3)]
            band.append({"p": k / 20, "expected": expectations, "probability": numerator / total,
                         "above_90": numerator * 10 >= total * 9})
        curves[radius] = band
    return curves, polynomial_checks


def permutation_audit(groups):
    seeds = sorted(groups)
    partitions = [defaultdict(list), defaultdict(list)]
    for seed in seeds:
        for leg, start in enumerate(groups[seed]["two"]["packet"]["starts"]):
            partitions[leg][start].append(seed)

    def evaluated(cues):
        exact, one, renamed, eligible = 0, 0, 0, 0
        for seed in seeds:
            pair = cues[seed]
            result = outcome(groups[seed], "narrow2", pair)
            exact += result[0]
            one += result[1]
            renamed += result[2]
            eligible += all(abs(tract[2] - cue) <= 2
                            for tract, cue in zip(groups[seed]["two"]["tracts"], pair))
        return [exact, one, renamed, eligible]

    actual = {seed: groups[seed]["two"]["packet"]["lengths"] for seed in seeds}
    observed = evaluated(actual)
    controls = []
    for trial in range(399):
        rng = random.Random(202612032209000 + trial)
        substitute = {seed: [None, None] for seed in seeds}
        for leg, bins in enumerate(partitions):
            for _, members in sorted(bins.items()):
                pool = [actual[seed][leg] for seed in members]
                rng.shuffle(pool)
                assert sorted(pool) == sorted(actual[seed][leg] for seed in members)
                for seed, cue in zip(members, pool):
                    substitute[seed][leg] = cue
        controls.append(evaluated(substitute))
    return {"observed": observed, "controls": controls,
            "inclusive_tail_numerator": 1 + sum(n[0] >= observed[0] for n in controls), "denominator": 400,
            "columns": ["exact_dual", "false_one", "false_renamed", "dual_true_width_included"],
            "permuted_legs_by_start": [{start: len(ids) for start, ids in sorted(bins.items())}
                                      for bins in partitions]}


def main():
    start = perf_counter()
    reports, joined = {}, {}
    polynomial_checks = 0
    index = independent_index()
    for cohort in grid.COHORTS:
        groups, report = load_and_replay(cohort, index)
        baseline = sum(g["two"]["baseline"] == g["two"]["truth"] for g in groups.values())
        baseline_false = [sum(all(i >= 0 for i in g[arm]["baseline"][:2]) for g in groups.values())
                          for arm in ("one", "renamed")]
        needed = max(36, baseline + 12)
        joined.update(groups)
        assays = {}
        for mode in grid.MODES:
            cases, observed = quality_cases(groups, mode)
            curves, n = review_curve(cases, needed)
            polynomial_checks += n
            assays[mode] = {"observed": observed, "observed_pass": observed[0] >= needed and max(observed[1:]) <= 4,
                            "curves": curves, "cases": cases}
        reports[cohort] = {**report, "baseline_exact": baseline, "baseline_false": baseline_false,
                           "needed": needed, "modes": assays}
    assert len(joined) == 96
    qualifying = {}
    for mode in grid.MODES:
        qualifying[mode] = {
            radius: [k / 20 for i, k in enumerate(P_GRID) if all(
                cohort["modes"][mode]["curves"][radius][i]["above_90"] for cohort in reports.values())]
            for radius in (1, 2)
        }
    shuffles = permutation_audit(joined)
    checks = validate_dp()
    receipt = {"cohorts": reports, "both_cohorts_above_90": qualifying, "permutations": shuffles,
               "tiny_probability_checks": checks, "polynomial_probability_checks": polynomial_checks}
    w177.write(model.RESULTS / "cue_quality.json", receipt)
    print(w177.json.dumps({"observed": {name: {mode: r["observed"] for mode, r in r["modes"].items()}
                                       for name, r in reports.items()},
                           "baseline": {name: r["baseline_exact"] for name, r in reports.items()},
                           "both_cohorts_above_90": qualifying, "tiny_probability_checks": checks,
                           "polynomial_probability_checks": polynomial_checks,
                           "permutation_observed": shuffles["observed"],
                           "permutation_tail": [shuffles["inclusive_tail_numerator"], shuffles["denominator"]],
                           "wall_seconds": perf_counter() - start}, indent=2))


if __name__ == "__main__":
    main()
