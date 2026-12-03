"""W189 robustness when transcription edits preserve visible centers."""

import json
from collections import Counter, defaultdict
from itertools import product

from chart_support import (DIGITS, IDENTITY, ROOT, TARGET, UNIVERSE, acceptance, as_mask, axis_slices,
                           chart_catalogue, chart_id, forward_map, load_eyes, popcount, slice_acceptance)
from occurrence_radius import OUTCOMES, build_witness, replay_witness
from pupil_exact import (CAPPED, ELIMINATED, PAIR_CAP, TRANSITION_CAP, feasible_profiles, score_profile)


PUPIL_CAP = 24
TYPE_CRITERIA = ("at_least_tie", "exact_tie", "strict_win")


def zero_mask(digits):
    return sum(1 << i for i, digit in enumerate(digits) if digit == 0)


def partition(key):
    strata = defaultdict(set)
    for value, digits in enumerate(DIGITS):
        strata[key(digits)].add(value)
    return dict(sorted(strata.items()))


def type_profiles(bands, rival):
    return [(sorted(values & TARGET - rival), sorted(values & TARGET & rival),
             sorted((values - TARGET) & rival), sorted(values - (TARGET | rival))) for values in bands.values()]


def bounded_type_options(profile):
    bad, retained_shared, good, neither = map(len, profile)
    limit = min(bad + retained_shared, good + neither)
    return [(max(0, k - retained_shared) + max(0, k - neither), min(k, bad) + min(k, good))
            for k in range(limit + 1)]


def greedy_type_minima(options, loss):
    increments = []
    for band in options:
        gains = [maximum for _, maximum in band]
        increments.extend(gains[k] - gains[k - 1] for k in range(1, len(gains)))
    gain = 0
    radii = {}
    for k, increment in enumerate(sorted(increments, reverse=True), start=1):
        gain += increment
        if gain >= loss:
            radii.setdefault("at_least_tie", k)
        if gain > loss:
            radii.setdefault("strict_win", k)
    return {criterion: radii.get(criterion) for criterion in ("at_least_tie", "strict_win")}


def reachability(options):
    future = [1]
    layers = [future]
    for band in options:
        next_layer = [0] * (len(future) + len(band) - 1)
        for already, gains in enumerate(future):
            for extra, (low, high) in enumerate(band):
                for gain in range(low, high + 1):
                    next_layer[already + extra] |= gains << gain
        future = next_layer
        layers.append(future)
    return layers


def type_witness(profiles, options, layers, size, gain):
    removed, added = [], []
    for profile, band, previous in reversed(list(zip(profiles, options, layers[:-1]))):
        bad, shared, good, neither = profile
        found = False
        for k, (low, high) in enumerate(band):
            if not 0 <= size - k < len(previous):
                continue
            for contribution in range(low, min(high, gain) + 1):
                if previous[size - k] & (1 << (gain - contribution)):
                    r = max(0, k - len(shared), contribution - min(k, len(good)))
                    n = contribution - r
                    assert max(0, k - len(neither)) <= n <= min(len(good), k)
                    assert r <= min(len(bad), k)
                    removed.extend(bad[:r] + shared[:k - r])
                    added.extend(good[:n] + neither[:k - n])
                    size -= k
                    gain -= contribution
                    found = True
                    break
            if found:
                break
        assert found
    assert size == gain == 0
    return tuple(sorted(removed)), tuple(sorted(added))


def type_radii(bands, accepted):
    rows = {}
    for chart, rival in accepted.items():
        loss = len(TARGET - rival)
        if not loss:
            continue
        profiles = type_profiles(bands, rival)
        options = [bounded_type_options(profile) for profile in profiles]
        greedy = greedy_type_minima(options, loss)
        layers = reachability(options)
        minima = {}
        for name in TYPE_CRITERIA:
            for k, bits in enumerate(layers[-1]):
                starts = loss + (name == "strict_win")
                possible = bits & (1 << loss) if name == "exact_tie" else (bits >> starts) << starts
                if not possible:
                    continue
                gain = (possible & -possible).bit_length() - 1
                removed, added = type_witness(profiles, options, layers, k, gain)
                changed = (TARGET - set(removed)) | set(added)
                scores = (len(TARGET & changed), popcount(as_mask(changed) & slice_acceptance(chart, axis_slices())))
                assert scores[1] - scores[0] == gain - loss
                assert len(TARGET - changed) == len(changed - TARGET) == k
                assert all(len((TARGET - changed) & band) == len((changed - TARGET) & band) for band in bands.values())
                minima[name] = dict(size=k, removed=removed, added=added, scores_identity_rival=scores)
                break
            else:
                minima[name] = None
            if name in greedy:
                assert greedy[name] == (minima[name] and minima[name]["size"])
        rows[chart_id(chart)] = minima

    candidates = [(chart, support) for chart, support in accepted.items() if 0 < len(TARGET - support) <= 2]
    one_replays = []
    attempted = 0
    for band in bands.values():
        for removed, added in product(sorted(band & TARGET), sorted(band - TARGET)):
            changed = TARGET - {removed} | {added}
            attempted += 1
            for chart, rival in candidates:
                score = len(changed & rival)
                if score >= 82:
                    assert rows[chart_id(chart)]["at_least_tie"]["size"] == 1
                    one_replays.append((chart_id(chart), removed, added, 82, score))
    summaries = {}
    for menu in ("all", "center_anchored"):
        available = {chart: row for chart, row in rows.items() if menu == "all" or chart.startswith("0")}
        local = {}
        for criterion in TYPE_CRITERIA:
            distribution = Counter(row[criterion]["size"] if row[criterion] else "unreachable"
                                   for row in available.values())
            smallest = min(size for size in distribution if isinstance(size, int))
            local[criterion] = dict(minimum=smallest, distribution=distribution,
                                    witnesses={chart: row[criterion] for chart, row in available.items()
                                               if row[criterion] and row[criterion]["size"] == smallest})
        summaries[menu] = local
    return dict(menus=summaries, eligible_one_change=attempted, one_ties_or_wins=one_replays, full=rows)


def score_by_center_partition(counts, shapes, profile, bands, budget, remaining):
    removed, added, reserved, allowed = profile
    forbidden = set(removed)
    moves = {shape: {} for shape in shapes}
    for band in bands.values():
        gone, new = tuple(sorted(forbidden & band)), tuple(sorted(set(added) & band))
        if not (gone or new):
            continue
        local_required, local_allowed = reserved & band, allowed & band
        if not local_allowed:
            return ELIMINATED
        for shape in shapes:
            if sum(counts[shape][x] - (x in local_required) for x in band & TARGET) < len(new):
                return ELIMINATED
        band_profile = (gone, new, local_required, local_allowed)
        local_counts = {shape: {x: counts[shape][x] for x in band & TARGET} for shape in shapes}
        local_moves = score_profile(local_counts, shapes, band_profile, budget, remaining)
        if local_moves is ELIMINATED or local_moves is CAPPED:
            return local_moves
        for shape, assignments in local_moves.items():
            budget -= sum(sum((a != b) for a, b in zip(DIGITS[x], DIGITS[y])) * n
                          for x, destinations in assignments.items() for y, n in destinations.items())
            moves[shape].update(assignments)
        if budget < 0:
            return ELIMINATED
    return moves


def physical_arm(bands, accepted, counts, scope, menus, outcome, low, occurrence_minima, events, by_scope, messages):
    fixed = scope.endswith("_fixed")
    strict = outcome == "strict_win"
    joint = scope == "both_same_83_fixed"
    physical_scope = "both_same_83" if joint else "pooled"
    shapes = ("down-tip", "up-tip") if joint else ("pooled",)
    charts = [(chart, support) for chart, support in accepted.items()
              if chart != IDENTITY and (menus == "all" or chart[0][0] == 0)]
    charts.sort(key=lambda entry: (occurrence_minima[chart_id(entry[0])][outcome], entry[0]))
    remaining = [TRANSITION_CAP]
    pairs = 0
    for budget in range(low, PUPIL_CAP + 1):
        for chart, support in charts:
            if occurrence_minima[chart_id(chart)][outcome] > budget:
                break
            for profile in feasible_profiles(counts["pooled"], support, budget, fixed, strict):
                if pairs == PAIR_CAP or remaining[0] == 0:
                    return dict(lower=budget, upper=None, capped=True, pairs=pairs)
                pairs += 1
                moves = score_by_center_partition(counts, shapes, profile, bands, budget, remaining)
                if moves is CAPPED:
                    return dict(lower=budget, upper=None, capped=True, pairs=pairs)
                if moves is ELIMINATED:
                    continue
                changes = build_witness(moves, by_scope)
                assert all(old and new for change in changes for _, _, old, new in change["pupils"])
                replay = replay_witness(changes, chart, physical_scope, messages, events)
                identity, rival = replay["scores_identity_rival"]
                assert rival - identity >= strict and replay["pupil_changes"] == budget
                assert not fixed or replay["support_sizes"]["pooled"] == 83
                return dict(lower=budget, upper=budget, chart=chart_id(chart), replay=replay,
                            changes=changes, pairs=pairs, transitions=TRANSITION_CAP - remaining[0])
    return dict(lower=PUPIL_CAP + 1, upper=None, capped=True, pairs=pairs)


def main():
    accepted = {chart: acceptance(forward_map(chart)) for chart in chart_catalogue()}
    counts, events, hashes = load_eyes()
    assert all(frozenset(counter) == TARGET for counter in counts.values())
    output = ROOT / "results/work/W189"
    prior = json.loads((output / "occurrence_radius.json").read_bytes())
    exact = json.loads((output / "pupil_exact.json").read_bytes())
    assert prior["inputs_sha256"] == exact["inputs_sha256"] == hashes
    by_scope = {scope: defaultdict(list) for scope in counts}
    for event in events:
        _, shape, item = event
        by_scope[shape][item["value"]].append(event)
        by_scope["pooled"][item["value"]].append(event)
    messages = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    positions = partition(zero_mask)
    type_result = {}
    for rule, bands in (("count", partition(lambda digits: digits.count(0))), ("positions", positions)):
        type_result[rule] = type_radii(bands, accepted)
        print(rule, {menu: {name: data["minimum"] for name, data in values.items()}
                     for menu, values in type_result[rule]["menus"].items()}, flush=True)
    pupils = {}
    for scope in ("pooled_variable", "pooled_fixed", "both_same_83_fixed"):
        pupils[scope] = {}
        for menu in ("all", "center_anchored"):
            pupils[scope][menu] = {}
            for outcome in OUTCOMES:
                low = exact["results"][scope][menu][outcome]["lower"]
                result = physical_arm(positions, accepted, counts, scope, menu, outcome, low,
                                      prior["occurrence_minima"][scope], events, by_scope, messages)
                pupils[scope][menu][outcome] = result
                print(scope, menu, outcome, result["lower"], result["upper"], result["pairs"], flush=True)
    report = dict(inputs_sha256=hashes, type_census=type_result, physical=pupils, pupil_cap=PUPIL_CAP,
                  pair_cap=PAIR_CAP, assignment_transition_cap=TRANSITION_CAP)
    (output / "center_visible.json").write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    assert __debug__
    main()
