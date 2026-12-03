"""Compare distinct-type chart margins to occurrence-weighted margins."""

import json
from collections import Counter, defaultdict
from itertools import product

from center_visible import zero_mask
from chart_support import (DIGITS, IDENTITY, MENUS, NAMES, ROOT, TARGET, UNIVERSE, acceptance,
                           axis_slices, chart_catalogue, chart_id, forward_map, load_eyes, menu_members,
                           slice_acceptance, triangles)
from occurrence_radius import HAMMING, OUTCOMES, build_witness


CAP = 120


def choices_for(sources, allowed, reference, rival, mode):
    details = {}
    for source in sources:
        initial = int(source in rival) - int(source in reference)
        best = {}
        for dest in allowed:
            if mode == "preserve_center" and zero_mask(DIGITS[source]) != zero_mask(DIGITS[dest]):
                continue
            gain = int(dest in rival) - int(dest in reference) - initial
            if gain > 0:
                cost = 1 if mode == "triangle" else HAMMING[source][dest]
                best[gain] = min((cost, dest), best.get(gain, (cost, dest)))
        details[source] = [(cost, gain, dest) for gain, (cost, dest) in sorted(best.items())]
    return details


def minimum_by_gain(sources, choices, threshold, upper):
    impossible = upper + 1
    best = [0] + [impossible] * threshold
    history = []
    for source in sources:
        updated = best.copy()
        selected = [None] * (threshold + 1)
        for before, current in enumerate(best[:-1]):
            if current >= upper:
                continue
            for cost, gain, dest in choices[source]:
                after = min(threshold, before + gain)
                candidate = current + cost
                if candidate < updated[after] and candidate <= upper:
                    updated[after] = candidate
                    selected[after] = before, dest
        best = updated
        history.append(selected)
    if best[threshold] > upper:
        return None, None
    moves = defaultdict(Counter)
    state = threshold
    for source, selected in zip(reversed(sources), reversed(history)):
        if selected[state] is None:
            continue
        state, dest = selected[state]
        moves[source][dest] += 1
    assert state == 0
    return best[threshold], moves


def maximum_by_budget(sources, choices, threshold, upper):
    best = [0] * (upper + 1)
    for source in sources:
        for available in range(upper, 0, -1):
            increased = max((best[available - cost] + gain for cost, gain, _ in choices[source]
                             if cost <= available), default=0)
            if increased > best[available]:
                best[available] = increased
    return next((budget for budget, gain in enumerate(best) if gain >= threshold), None)


def tiny_controls():
    universe = frozenset((0, 1, 5, 6, 25))
    reference = frozenset((0, 1, 5))
    count = 0
    for original in ((0, 1, 5), (0, 0, 1, 5), (1, 1, 1, 5, 5)):
        for rival in (frozenset((0, 6, 25)), frozenset((1, 6, 25)), frozenset((0, 5, 25))):
            original_diff = sum((x in rival) - (x in reference) for x in original)
            for mode in ("triangle", "pupil", "preserve_center"):
                choices = choices_for(set(original), universe, reference, rival, mode)
                for strict in (False, True):
                    if original_diff == 0 and not strict:
                        continue
                    threshold = strict - original_diff
                    options = [tuple(x for x in universe if mode != "preserve_center"
                                     or zero_mask(DIGITS[x]) == zero_mask(DIGITS[source])) for source in original]
                    brute = min((sum((source != x) if mode == "triangle" else HAMMING[source][x]
                                     for source, x in zip(original, outputs)) for outputs in product(*options)
                                 if sum((x in rival) - (x in reference) for x in outputs) >= strict), default=None)
                    fast = minimum_by_gain(original, choices, threshold, 15)[0]
                    assert brute == fast == maximum_by_budget(original, choices, threshold, 15)
                    count += 1
    return count


def replay_weighted(changes, chart, scope, messages, events, mode, cost, strict):
    rows = {name: [list(row) for row in messages[name]["rows"]] for name in NAMES}
    for change in changes:
        assert scope == "pooled" or change["tip"] == scope
        for row, col, old, new in change["pupils"]:
            assert rows[change["message"]][row][col] == old
            rows[change["message"]][row][col] = new
            if mode == "preserve_center":
                assert old != 0 and new != 0
    touched = {(change["message"], change["index"]): change for change in changes}
    original = {(name, item["index"]): (shape, item) for name, shape, item in events}
    f = forward_map(chart)
    mask = slice_acceptance(chart, axis_slices())
    identity = rival = 0
    for name in NAMES:
        for item in triangles(rows[name]):
            key = name, item["index"]
            shape, old = original[key]
            assert item["type"] == old["type"] and item["coordinates"] == old["coordinates"]
            value = item["value"]
            if key in touched:
                assert (old["value"], value) == (touched[key]["source"], touched[key]["target"])
            else:
                assert item == old
            if scope == "pooled" or scope == shape:
                identity += value in TARGET
                rival += f[value] in TARGET
                assert (f[value] in TARGET) == bool(mask & (1 << value))
    actual = len(changes) if mode == "triangle" else sum(len(change["pupils"]) for change in changes)
    assert rival - identity >= strict and actual == cost
    return identity, rival


def main():
    controls = tiny_controls()
    print(f"{controls} tiny weighted controls passed", flush=True)
    counts, events, hashes = load_eyes()
    assert all(frozenset(counter) == TARGET for counter in counts.values())
    charts = chart_catalogue()
    accepted = {chart: acceptance(forward_map(chart)) for chart in charts}
    menus = menu_members(charts)
    by_scope = {scope: defaultdict(list) for scope in counts}
    for event in events:
        _, shape, item = event
        by_scope[shape][item["value"]].append(event)
        by_scope["pooled"][item["value"]].append(event)
    messages = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    results = {}
    for scope, counter in counts.items():
        originals = tuple(x for x in sorted(counter) for _ in range(counter[x]))
        loss = {chart: sum(counter[x] for x in TARGET - support) for chart, support in accepted.items()}
        local = {}
        for menu in MENUS:
            rivals = [chart for chart in menus[menu] if chart != IDENTITY]
            rivals.sort(key=lambda chart: (loss[chart], chart))
            assert loss[rivals[0]] > 0
            outcomes = {}
            for outcome, strict in zip(OUTCOMES, (False, True)):
                threshold = {chart: loss[chart] + strict for chart in rivals}
                triangle_bound = {chart: (threshold[chart] + 1) // 2 for chart in rivals}
                arm = {}
                for mode in ("triangle", "pupil", "preserve_center"):
                    upper = min(CAP, 3 * triangle_bound[rivals[0]]) if mode != "preserve_center" else CAP
                    tested = 0
                    best = None
                    for chart in rivals:
                        if triangle_bound[chart] > upper:
                            break
                        tested += 1
                        choices = choices_for(counter, UNIVERSE, TARGET, accepted[chart], mode)
                        optimum, moves = minimum_by_gain(originals, choices, threshold[chart], upper)
                        assert optimum == maximum_by_budget(originals, choices, threshold[chart], upper)
                        if optimum is None:
                            continue
                        if mode == "triangle":
                            assert optimum == triangle_bound[chart]
                        if best is None or optimum < upper:
                            upper = optimum
                            best = (chart, moves)
                        if upper == triangle_bound[rivals[0]]:
                            break
                    if best is None:
                        arm[mode] = dict(minimum=None, lower=CAP + 1, tested_charts=tested)
                        continue
                    chart, moves = best
                    changes = build_witness({scope: moves}, by_scope)
                    replay = replay_weighted(changes, chart, scope, messages, events, mode, upper, strict)
                    arm[mode] = dict(minimum=upper, chart=chart_id(chart), changes=changes, scores_identity_rival=replay,
                                     tested_charts=tested)
                outcomes[outcome] = arm
            local[menu] = dict(weighted_best=len(originals), weighted_gap=loss[rivals[0]],
                               closest_charts=[chart_id(chart) for chart in rivals if loss[chart] == loss[rivals[0]]],
                               outcomes=outcomes)
            print(scope, menu, loss[rivals[0]], {outcome: {mode: data["minimum"] for mode, data in values.items()}
                                                for outcome, values in outcomes.items()}, flush=True)
        results[scope] = local
    output = ROOT / "results/work/W189/weighted_sensitivity.json"
    receipt = dict(inputs_sha256=hashes, tiny_controls=controls, physical_cap=CAP, results=results)
    output.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")


if __name__ == "__main__":
    assert __debug__
    main()
