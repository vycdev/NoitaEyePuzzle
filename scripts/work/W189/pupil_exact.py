"""Exhaustive bounded closure for W189's remaining Hamming edit intervals."""

import argparse
import json
from collections import defaultdict
from itertools import combinations, product

from chart_support import ROOT, TARGET, UNIVERSE, acceptance, chart_catalogue, chart_id, forward_map, load_eyes
from occurrence_radius import (HAMMING, OUTCOMES, build_witness, eligible_subsets, physical_assignment,
                               replay_witness)


PAIR_CAP = 200_000
TRANSITION_CAP = 5_000_000
ELIMINATED = object()
CAPPED = object()


def rectangular_assignment(matrix):
    """Minimum cost of assigning each row to a distinct column."""
    if not matrix:
        return 0
    rows, cols = len(matrix), len(matrix[0])
    assert rows <= cols
    row_potential = [0] * (rows + 1)
    column_potential = [0] * (cols + 1)
    assigned_row = [0] * (cols + 1)
    predecessor = [0] * (cols + 1)
    for row in range(1, rows + 1):
        assigned_row[0] = row
        column = 0
        visited = [False] * (cols + 1)
        distances = [float("inf")] * (cols + 1)
        while True:
            visited[column] = True
            active_row = assigned_row[column]
            distance, successor = float("inf"), 0
            for dest in range(1, cols + 1):
                if visited[dest]:
                    continue
                reduced = matrix[active_row - 1][dest - 1] - row_potential[active_row] - column_potential[dest]
                if reduced < distances[dest]:
                    distances[dest] = reduced
                    predecessor[dest] = column
                if distances[dest] < distance:
                    distance, successor = distances[dest], dest
            for dest in range(cols + 1):
                if visited[dest]:
                    row_potential[assigned_row[dest]] += distance
                    column_potential[dest] -= distance
                else:
                    distances[dest] -= distance
            column = successor
            if assigned_row[column] == 0:
                break
        while column:
            prev = predecessor[column]
            assigned_row[column] = assigned_row[prev]
            column = prev
    optimum = sum(matrix[row - 1][col - 1] for col, row in enumerate(assigned_row) if col and row)
    assert optimum == -column_potential[0]
    return optimum


def placement_matrix(counts, reserved, removed, added, allowed):
    baseline = {x: min(HAMMING[x][y] for y in allowed) for x in removed}
    cost = sum(counts[x] * value for x, value in baseline.items())
    slots = [x for x in sorted(counts) for _ in range(min(len(added), counts[x] - (x in reserved)))]
    matrix = [[HAMMING[x][target] - baseline.get(x, 0) for x in slots] for target in added]
    return cost, matrix


def count_physical_moves(moves):
    return sum(HAMMING[x][y] * n for x, dest in moves.items() for y, n in dest.items())


def verify_small_assignment_controls():
    universe = frozenset((0, 1, 5, 6, 25))
    original = frozenset((0, 1, 5))
    checks = 0
    for frequencies in ((1, 1, 1), (2, 1, 1), (1, 2, 2)):
        counts = dict(zip(sorted(original), frequencies))
        observations = [x for x in sorted(original) for _ in range(counts[x])]
        variants = {}
        for destinations in product(sorted(universe), repeat=len(observations)):
            support = frozenset(destinations)
            cost = sum(HAMMING[x][y] for x, y in zip(observations, destinations))
            variants[support] = min(variants.get(support, cost), cost)
        # Shared-target plan allowing any neutral type to vanish or reappear.
        for omitted in (frozenset(), frozenset({1}), frozenset({1, 5})):
            for reserved in (frozenset(), (original - omitted) - {0}):
                for required in ((), (6,), (6, 25)):
                    allowed = universe - omitted
                    if len(reserved | set(required)) > len(observations):
                        continue
                    literal = min(cost for support, cost in variants.items()
                                  if reserved | set(required) <= support <= allowed)
                    base, matrix = placement_matrix(counts, reserved, omitted, required, allowed)
                    exact = base + rectangular_assignment(matrix)
                    reconstructed = physical_assignment(counts, reserved, sorted(omitted), required,
                                                         [TRANSITION_CAP], allowed)
                    assert exact == literal == count_physical_moves(reconstructed)
                    checks += 1
        for support, literal in variants.items():
            removed = original - support
            added = tuple(sorted(support - original))
            reserved = original & support
            base, matrix = placement_matrix(counts, reserved, removed, added, support)
            assert base + rectangular_assignment(matrix) == literal
            checks += 1
    return checks


def feasible_profiles(frequencies, accepted, budget, fixed, strict):
    adverse = TARGET - accepted
    favorable = accepted - TARGET
    neutral = TARGET & accepted
    rejected = UNIVERSE - (TARGET | accepted)
    goal = len(adverse) + strict
    max_adverse = min(len(adverse), budget // min(frequencies[x] for x in adverse))
    for r in range(max_adverse + 1):
        needed = max(0, goal - r)
        if needed > min(len(favorable), budget):
            continue
        for gone in eligible_subsets(adverse, r, frequencies, budget):
            if not fixed:
                for new in combinations(sorted(favorable), needed):
                    yield gone, new, adverse - set(gone), UNIVERSE - set(gone)
                continue
            residual = budget - sum(frequencies[x] for x in gone)
            max_shared = min(residual // min(frequencies[x] for x in neutral), len(neutral), len(UNIVERSE - TARGET) - r)
            for q in range(max(0, needed - r), max_shared + 1):
                k = r + q
                if k > budget:
                    continue
                for also_gone in eligible_subsets(neutral, q, frequencies, residual):
                    removed = tuple(sorted(gone + also_gone))
                    reserved = TARGET - set(removed)
                    for positive in range(min(k, len(favorable)), max(needed, k - len(rejected)) - 1, -1):
                        for helpful in combinations(sorted(favorable), positive):
                            for other in combinations(sorted(rejected), k - positive):
                                added = tuple(sorted(helpful + other))
                                yield removed, added, reserved, reserved | set(added)


def score_profile(counts, shapes, profile, budget, remaining):
    removed, added, reserved, allowed = profile
    matrices = {}
    lower = 0
    for shape in shapes:
        baseline, matrix = placement_matrix(counts[shape], reserved, removed, added, allowed)
        lower += baseline + sum(min(row) for row in matrix)
        matrices[shape] = baseline, matrix
    if lower > budget:
        return ELIMINATED
    optimum = {shape: baseline + rectangular_assignment(matrix) for shape, (baseline, matrix) in matrices.items()}
    chosen = {}
    for shape in shapes:
        moves = physical_assignment(counts[shape], reserved, removed, added, remaining, allowed)
        if moves is None:
            return CAPPED
        assert optimum[shape] == count_physical_moves(moves)
        chosen[shape] = moves
    return chosen if sum(optimum.values()) <= budget else ELIMINATED


def search_interval(witness, scope, fixed, outcome, charts, costs, counts, raw_messages, events, by_scope):
    start_lower, start_upper = witness["pupil_lower"], witness["pupil_upper"]
    lower, upper = start_lower, start_upper
    if lower == upper:
        return dict(lower=lower, upper=upper, prior_witness=True)
    strict = outcome == "strict_win"
    frequencies = counts["pooled" if scope == "both_same_83" else scope]
    shapes = ("down-tip", "up-tip") if scope == "both_same_83" else (scope,)
    remaining = [TRANSITION_CAP]
    pairs = 0
    tested = {}
    capped = False
    for budget in range(lower, upper):
        tested[budget] = 0
        for chart, accepted in charts:
            if costs[chart_id(chart)][outcome] > budget:
                continue
            for profile in feasible_profiles(frequencies, accepted, budget, fixed, strict):
                if pairs == PAIR_CAP or remaining[0] == 0:
                    capped = True
                    break
                pairs += 1
                tested[budget] += 1
                moves = score_profile(counts, shapes, profile, budget, remaining)
                if moves is CAPPED:
                    capped = True
                    break
                if moves is ELIMINATED:
                    continue
                changes = build_witness(moves, by_scope)
                replay = replay_witness(changes, chart, scope, raw_messages, events)
                identity, rival = replay["scores_identity_rival"]
                assert rival - identity >= strict and replay["pupil_changes"] == budget
                support_key = scope if scope in ("down-tip", "up-tip") else "pooled"
                assert not fixed or replay["support_sizes"][support_key] == 83
                return dict(lower=budget, upper=budget, prior_witness=False, chart=chart_id(chart),
                            new_required=profile[1], removed_required=profile[0], replay=replay,
                            changes=changes, tried_pairs=pairs, tested=tested,
                            transitions=TRANSITION_CAP - remaining[0])
            if capped:
                break
        if capped:
            break
        lower = budget + 1
    return dict(lower=lower, upper=upper, prior_witness=True, capped=capped, tried_pairs=pairs,
                tested=tested, transitions=TRANSITION_CAP - remaining[0])


def main(controls_only):
    checks = verify_small_assignment_controls()
    print(f"{checks} exhaustive assignment controls passed", flush=True)
    if controls_only:
        return
    counts, events, hashes = load_eyes()
    raw_messages = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    assert all(frozenset(counter) == TARGET for counter in counts.values())
    by_scope = {scope: defaultdict(list) for scope in counts}
    for event in events:
        _, shape, item = event
        by_scope[shape][item["value"]].append(event)
        by_scope["pooled"][item["value"]].append(event)
    output = ROOT / "results/work/W189"
    prior = json.loads((output / "occurrence_radius.json").read_bytes())
    assert hashes == prior["inputs_sha256"]
    accepted = {chart: acceptance(forward_map(chart)) for chart in chart_catalogue()}
    results = {}
    for scope_key, menus in prior["results"].items():
        scope, framing = scope_key.rsplit("_", 1)
        fixed = framing == "fixed"
        results[scope_key] = {}
        costs = prior["occurrence_minima"][scope_key]
        for menu, arms in menus.items():
            results[scope_key][menu] = {}
            for outcome in OUTCOMES:
                charts = [(chart, support) for chart, support in accepted.items()
                          if chart_id(chart) in costs and (menu == "all" or chart[0][0] == 0)]
                charts.sort(key=lambda entry: (costs[chart_id(entry[0])][outcome], entry[0]))
                result = search_interval(arms[outcome], scope, fixed, outcome, charts, costs,
                                         counts, raw_messages, events, by_scope)
                results[scope_key][menu][outcome] = result
                print(scope_key, menu, outcome, result["lower"], result["upper"],
                      result.get("tried_pairs", 0), result.get("capped", False), flush=True)
    report = dict(inputs_sha256=hashes, small_assignment_checks=checks, pair_cap=PAIR_CAP,
                  assignment_transition_cap=TRANSITION_CAP, results=results)
    (output / "pupil_exact.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    main(parser.parse_args().controls_only)
