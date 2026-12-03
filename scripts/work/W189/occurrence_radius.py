"""Translate support replacements to occurrence and individual pupil changes."""

import argparse
import json
from collections import Counter, defaultdict
from itertools import combinations, product

from chart_support import (DIGITS, IDENTITY, MENUS, NAMES, ROOT, TARGET, UNIVERSE, acceptance,
                           axis_slices, chart_catalogue, chart_id, forward_map, load_eyes,
                           menu_members, popcount, slice_acceptance, triangles)


OUTCOMES = ("at_least_tie", "strict_win")
PAIR_CAP = 10_000
ASSIGNMENT_CAP = 1_000_000
HAMMING = tuple(tuple(sum(a != b for a, b in zip(left, right)) for right in DIGITS) for left in DIGITS)


def count_prefix(values):
    prefix = [0]
    for value in sorted(values):
        prefix.append(prefix[-1] + value)
    return prefix


def profiles(counts, loss, chart_only, bad, neutral, fixed, strict):
    """Cost and edit-class sizes for each possible removal profile."""
    bad_cost = count_prefix(counts[x] for x in bad)
    neutral_cost = count_prefix(counts[x] for x in neutral)
    goal = loss + strict
    candidates = []
    for adverse, adverse_cost in enumerate(bad_cost):
        if fixed:
            for shared, shared_cost in enumerate(neutral_cost[:min(chart_only - adverse, len(neutral)) + 1]):
                k = adverse + shared
                if adverse + k >= goal:
                    candidates.append((adverse_cost + shared_cost, adverse, shared, k))
        else:
            added = max(0, goal - adverse)
            if added <= chart_only:
                candidates.append((max(adverse_cost, added), adverse, 0, added))
    return sorted(candidates)


def min_by_dp(counts, loss, available, bad, neutral, fixed, strict):
    """Independent 0/1 dynamic program over score gains, or removal counts."""
    goal = loss + strict
    impossible = 10**9
    if fixed:
        without_adverse = [0] + [impossible] * goal
        with_adverse = [impossible] * (goal + 1)
        for source in bad | neutral:
            cost = counts[source]
            for gain in range(goal - 1, -1, -1):
                if source in bad:
                    dest = min(goal, gain + 2)
                    with_adverse[dest] = min(with_adverse[dest], cost + min(without_adverse[gain], with_adverse[gain]))
                else:
                    dest = gain + 1
                    with_adverse[dest] = min(with_adverse[dest], cost + with_adverse[gain])
                    without_adverse[dest] = min(without_adverse[dest], cost + without_adverse[gain])
        if goal > available:
            return with_adverse[goal]
        return min(with_adverse[goal], without_adverse[goal])
    removed = [0] + [impossible] * len(bad)
    for source in bad:
        for size in range(len(bad), 0, -1):
            removed[size] = min(removed[size], removed[size - 1] + counts[source])
    return min(max(cost, max(0, goal - size)) for size, cost in enumerate(removed)
               if size + available >= goal)


def eligible_subsets(values, count, costs, max_cost):
    ordered = sorted(values, key=lambda x: (costs[x], x))

    def generate(start, remaining, total, selected):
        if not remaining:
            yield selected
            return
        for index in range(start, len(ordered) - remaining + 1):
            cheapest = ordered[index:index + remaining]
            if total + sum(costs[x] for x in cheapest) > max_cost:
                break
            x = ordered[index]
            yield from generate(index + 1, remaining - 1, total + costs[x], (*selected, x))

    yield from generate(0, count, 0, ())


def optimal_support_pairs(counts, accepted, canonical, fixed, strict, optimum):
    bad, neutral = canonical - accepted, accepted & canonical
    good, neither = accepted - canonical, UNIVERSE - (accepted | canonical)
    for cost, adverse, shared, added in profiles(counts, len(bad), len(good), bad, neutral, fixed, strict):
        if cost > optimum:
            break
        needed = max(0, len(bad) + strict - adverse)
        for bad_subset in eligible_subsets(bad, adverse, counts, optimum):
            residual = optimum - sum(counts[x] for x in bad_subset)
            for neutral_subset in eligible_subsets(neutral, shared, counts, residual):
                removed = tuple(sorted(bad_subset + neutral_subset))
                for good_count in range(min(added, len(good)), needed - 1, -1):
                    for good_subset in combinations(sorted(good), good_count):
                        for other in combinations(sorted(neither), added - good_count):
                            yield removed, tuple(sorted(good_subset + other))


def direct_assignment(counts, kept, removed, added):
    mandatory = [x for x in removed for _ in range(counts[x])]
    optional = [x for x in sorted(kept) for _ in range(counts[x] - 1)]
    sources = (mandatory + optional)[:len(added)]
    assignments = defaultdict(Counter)
    for source, target in zip(sources, added):
        assignments[source][target] += 1
    for source in mandatory[len(added):]:
        assignments[source][min(kept)] += 1
    return assignments


def physical_assignment(counts, kept, removed, added, budget, allowed_destinations=None):
    """Reserve one original of each required type; cover new types at minimum cost."""
    destinations = sorted(kept | set(added) if allowed_destinations is None else allowed_destinations)
    baseline = {x: min(destinations, key=lambda y: HAMMING[x][y]) for x in removed}
    cost = sum(counts[x] * HAMMING[x][target] for x, target in baseline.items())
    dp = {0: (0, ())}
    assigned_all = (1 << len(added)) - 1
    for source in sorted(counts):
        reserve = source in kept
        capacity = min(len(added), counts[source] - reserve)
        if capacity <= 0:
            continue
        baseline_cost = HAMMING[source][baseline[source]] if source in baseline else 0
        increments = tuple(HAMMING[source][target] - baseline_cost for target in added)
        next_dp = dp.copy()
        for covered, (extra_cost, assignment) in dp.items():
            open_slots = tuple(j for j in range(len(added)) if not covered & (1 << j))
            for size in range(1, min(len(open_slots), capacity) + 1):
                for indices in combinations(open_slots, size):
                    if budget[0] == 0:
                        return None
                    budget[0] -= 1
                    new_mask = covered | sum(1 << idx for idx in indices)
                    new = (extra_cost + sum(increments[idx] for idx in indices),
                           assignment + tuple((source, added[idx]) for idx in indices))
                    if new_mask not in next_dp or new < next_dp[new_mask]:
                        next_dp[new_mask] = new
        dp = next_dp

    surcharge, assigned = dp[assigned_all]
    moves = defaultdict(Counter)
    for source, target in assigned:
        moves[source][target] += 1
    for source, dest in baseline.items():
        remaining = counts[source] - sum(moves[source].values())
        if remaining:
            moves[source][dest] += remaining
    assert cost + surcharge == sum(HAMMING[source][target] * count for source, dest in moves.items()
                                  for target, count in dest.items())
    return moves


def verify_small_occurrence_controls():
    toy_universe = frozenset((0, 1, 5, 6, 25))
    canonical = frozenset((0, 1, 5))
    controls = 0
    pupils_checked = 0
    for rival in map(frozenset, combinations(sorted(toy_universe), 3)):
        if rival == canonical:
            continue
        bad, shared = canonical - rival, canonical & rival
        loss = len(bad)
        for multiplicities in ((1, 1, 1), (2, 1, 1), (1, 2, 2), (2, 2, 2)):
            counts = dict(zip(sorted(canonical), multiplicities))
            observed = tuple(x for x in sorted(canonical) for _ in range(counts[x]))
            brute = {}
            for changed in product(sorted(toy_universe), repeat=len(observed)):
                support = frozenset(changed)
                flips = sum(x != y for x, y in zip(observed, changed))
                pupils = sum(HAMMING[x][y] for x, y in zip(observed, changed))
                before = brute.get(support, (10**9, 10**9))
                brute[support] = (min(before[0], flips), min(before[1], pupils))
            for support, (min_triangles, min_pupils) in brute.items():
                if not support:
                    continue
                removed, added = canonical - support, support - canonical
                kept = canonical & support
                physical = physical_assignment(counts, kept, sorted(removed), sorted(added), [ASSIGNMENT_CAP])
                assert physical is not None
                score = sum(HAMMING[s][t] * n for s, moves in physical.items() for t, n in moves.items())
                bound = max(sum(counts[x] for x in removed), len(added))
                assert bound == min_triangles and score == min_pupils, (counts, support, score, min_pupils)
                pupils_checked += 1
            for fixed, strict in product((False, True), repeat=2):
                literal = min(cost for support, (cost, _) in brute.items()
                              if (not fixed or len(support) == 3)
                              and len(support & rival) - len(support & canonical) >= strict)
                formula = profiles(counts, loss, loss, bad, shared, fixed, strict)[0][0]
                assert literal == formula == min_by_dp(counts, loss, loss, bad, shared, fixed, strict)
                controls += 1
    return dict(radius_checks=controls, exact_physical_assignment_checks=pupils_checked)


def build_witness(moves_by_scope, indices_by_scope):
    changes = []
    for scope, moves in moves_by_scope.items():
        by_value = indices_by_scope[scope]
        for source, destinations in sorted(moves.items()):
            sequence = (target for target, number in sorted(destinations.items()) for _ in range(number))
            for event, target in zip(by_value[source], sequence):
                name, shape, item = event
                from_digits, to_digits = DIGITS[source], DIGITS[target]
                changes.append(dict(message=name, tip=shape, index=item["index"], source=source, target=target,
                                    pupils=[(row, col, a, b) for (row, col), a, b in
                                            zip(item["coordinates"], from_digits, to_digits) if a != b]))
    order = {name: index for index, name in enumerate(NAMES)}
    return sorted(changes, key=lambda change: (order[change["message"]], change["index"]))


def replay_witness(changes, chart, scope, physical_messages, original_events):
    rows = {name: [list(row) for row in physical_messages[name]["rows"]] for name in NAMES}
    edits = {(change["message"], change["index"]): change for change in changes}
    assert len(edits) == len(changes)
    touched = set()
    for change in changes:
        name = change["message"]
        for row, col, old, new in change["pupils"]:
            assert rows[name][row][col] == old != new and (name, row, col) not in touched
            rows[name][row][col] = new
            touched.add((name, row, col))
    original = {(name, item["index"]): (shape, item) for name, shape, item in original_events}
    supports = {shape: set() for shape in ("down-tip", "up-tip")}
    for name in NAMES:
        for item in triangles(rows[name]):
            key = name, item["index"]
            shape, old = original[key]
            assert item["type"] == old["type"] and item["coordinates"] == old["coordinates"]
            if key in edits:
                assert (old["value"], item["value"], shape) == (edits[key]["source"], edits[key]["target"], edits[key]["tip"])
            else:
                assert item == old
            supports[shape].add(item["value"])
    if scope == "both_same_83":
        assert supports["down-tip"] == supports["up-tip"] and len(supports["down-tip"]) == 83
    observed = supports[scope] if scope in supports else set.union(*supports.values())
    acceptance_bits = slice_acceptance(chart, axis_slices())
    mask = sum(1 << x for x in observed)
    scores = (len(observed & TARGET), popcount(mask & acceptance_bits))
    return dict(triangle_changes=len(changes), pupil_changes=len(touched), support_sizes={
        **{shape: len(support) for shape, support in supports.items()}, "pooled": len(set.union(*supports.values()))},
        scores_identity_rival=scores)


def try_physical_minimum(chart_choices, chart_counts, shapes, counts, scope, fixed, strict, optimum,
                         indices_by_scope, physical_messages, original_events):
    attempted = 0
    budget = [ASSIGNMENT_CAP]
    best = None
    direct_best = None
    for chart, accepted in chart_choices:
        for removed, added in optimal_support_pairs(chart_counts, accepted, TARGET, fixed, strict, optimum):
            if attempted == PAIR_CAP or budget[0] == 0:
                break
            attempted += 1
            kept = TARGET - set(removed)
            direct = {shape: direct_assignment(counts[shape], kept, removed, added) for shape in shapes}
            direct_changes = build_witness(direct, indices_by_scope)
            assert len(direct_changes) == optimum
            if direct_best is None:
                direct_best = (chart, removed, added, direct_changes)
            improved = {shape: physical_assignment(counts[shape], kept, removed, added, budget) for shape in shapes}
            changes = direct_changes if None in improved.values() else build_witness(improved, indices_by_scope)
            cost = sum(len(change["pupils"]) for change in changes)
            assert cost >= optimum
            if best is None or cost < best[0]:
                best = (cost, chart, removed, added, changes)
            if cost == optimum:
                break
        if best is not None and (best[0] == optimum or attempted == PAIR_CAP or budget[0] == 0):
            break
    assert best is not None and direct_best is not None
    upper, chart, removed, added, changes = best
    replay = replay_witness(changes, chart, scope, physical_messages, original_events)
    direct_chart, direct_removed, direct_added, direct_changes = direct_best
    direct_replay = replay_witness(direct_changes, direct_chart, scope, physical_messages, original_events)
    for check in (replay, direct_replay):
        identity, rival = check["scores_identity_rival"]
        assert rival - identity >= strict
        if fixed:
            assert check["support_sizes"][scope if scope != "both_same_83" else "pooled"] == 83
    assert direct_replay["triangle_changes"] == optimum and replay["pupil_changes"] == upper
    return dict(triangle_minimum=optimum, pupil_lower=optimum, pupil_upper=upper, tried_pairs=attempted,
                assignment_transitions=ASSIGNMENT_CAP - budget[0], capped=(attempted == PAIR_CAP or budget[0] == 0),
                chart=chart_id(chart), removed_types=removed, added_types=added, replay=replay, changes=changes,
                triangle_witness=dict(chart=chart_id(direct_chart), removed_types=direct_removed,
                                      added_types=direct_added, replay=direct_replay, changes=direct_changes))


def main(controls_only):
    controls = verify_small_occurrence_controls()
    print(json.dumps(controls), flush=True)
    if controls_only:
        return
    counts, events, hashes = load_eyes()
    assert all(frozenset(counter) == TARGET for counter in counts.values())
    messages = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    indices = {scope: defaultdict(list) for scope in counts}
    for event in events:
        _, shape, item = event
        indices[shape][item["value"]].append(event)
        indices["pooled"][item["value"]].append(event)
    catalogue = chart_catalogue()
    menus = menu_members(catalogue)
    accepted = {chart: acceptance(forward_map(chart)) for chart in catalogue if chart != IDENTITY}
    profile_data = {}
    scope_options = [(scope, fixed) for scope in counts for fixed in (False, True)]
    for scope, fixed in scope_options:
        local = counts[scope]
        goal = {}
        for chart, rival in accepted.items():
            bad, neutral = TARGET - rival, TARGET & rival
            loss = len(bad)
            assert loss > 0 and loss == len(rival - TARGET)
            minima = {}
            for outcome, strict in zip(OUTCOMES, (False, True)):
                formula = profiles(local, loss, loss, bad, neutral, fixed, strict)[0][0]
                assert formula == min_by_dp(local, loss, loss, bad, neutral, fixed, strict)
                minima[outcome] = formula
            goal[chart] = minima
        profile_data[scope, fixed] = goal
    profile_data["both_same_83", True] = profile_data["pooled", True]

    results = {}
    all_costs = {}
    for (scope, fixed), profiles_by_chart in profile_data.items():
        key = f"{scope}_{'fixed' if fixed else 'variable'}"
        results[key] = {}
        all_costs[key] = {chart_id(chart): profile for chart, profile in profiles_by_chart.items()}
        local = counts["pooled"] if scope == "both_same_83" else counts[scope]
        shapes = ("down-tip", "up-tip") if scope == "both_same_83" else (scope,)
        for menu in MENUS:
            members = [chart for chart in menus[menu] if chart in profiles_by_chart]
            results[key][menu] = {}
            for outcome, strict in zip(OUTCOMES, (False, True)):
                optimum = min(profiles_by_chart[chart][outcome] for chart in members)
                minimizers = [chart for chart in members if profiles_by_chart[chart][outcome] == optimum]
                choices = [(chart, accepted[chart]) for chart in minimizers]
                result = try_physical_minimum(choices, local, shapes, counts, scope, fixed, strict, optimum,
                                              indices, messages, events)
                result["triangle_minimizers"] = list(map(chart_id, minimizers))
                results[key][menu][outcome] = result
                print(key, menu, outcome, optimum, result["pupil_upper"], result["tried_pairs"], flush=True)
    payload = dict(inputs_sha256=hashes, controls=controls, counts={scope: dict(sorted(counter.items()))
                                                                 for scope, counter in counts.items()},
                   pair_cap=PAIR_CAP, assignment_cap=ASSIGNMENT_CAP, results=results, occurrence_minima=all_costs)
    path = ROOT / "results/work/W189/occurrence_radius.json"
    path.write_text(json.dumps(payload, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    main(parser.parse_args().controls_only)
