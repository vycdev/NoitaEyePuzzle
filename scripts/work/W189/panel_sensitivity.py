"""Literal minimum-witness replay and panel-localized chart robustness."""

import hashlib
import json
from collections import Counter, defaultdict
from itertools import combinations, product

from chart_support import (CRITERIA, IDENTITY, NAMES, ROOT, TARGET, UNIVERSE, acceptance, as_mask,
                           axis_slices, chart_catalogue, chart_id, forward_map, load_eyes, popcount,
                           slice_acceptance)
from occurrence_radius import OUTCOMES, build_witness, min_by_dp, profiles, replay_witness


def subset_blocks(values, qualifying, k):
    groups = defaultdict(list)
    for subset in combinations(sorted(values), k):
        groups[sum(x in qualifying for x in subset)].append(subset)
    return groups


def replay_near_witnesses(accepted, mappings, primary):
    slices = axis_slices()
    results = {}
    for chart, rival in accepted.items():
        if chart == IDENTITY:
            continue
        cid = chart_id(chart)
        near = defaultdict(list)
        for criterion in CRITERIA:
            optimum = primary[cid]["minima"][criterion]
            if optimum and optimum["size"] in (2, 3):
                near[optimum["size"]].append(criterion)
        if not near:
            continue
        results[cid] = {}
        bitset = slice_acceptance(chart, slices)
        forward = mappings[chart]
        loss = len(TARGET - rival)
        for k, criteria in sorted(near.items()):
            remove_blocks = subset_blocks(TARGET, TARGET - rival, k)
            add_blocks = subset_blocks(UNIVERSE - TARGET, rival - TARGET, k)
            tallies = Counter()
            digests = {criterion: hashlib.sha256() for criterion in criteria}
            choices = {}
            for left, old_subsets in sorted(remove_blocks.items()):
                for right, new_subsets in sorted(add_blocks.items()):
                    gain = left + right - loss
                    qualifying = [criterion for criterion in criteria
                                  if (criterion == "at_least_tie" and gain >= 0)
                                  or (criterion == "exact_tie" and gain == 0)
                                  or (criterion == "strict_win" and gain > 0)]
                    if not qualifying:
                        continue
                    for remove, add in product(old_subsets, new_subsets):
                        changed = (TARGET - set(remove)) | set(add)
                        identity = len(changed & TARGET)
                        mapped = len(TARGET & {forward[x] for x in changed})
                        assert len(changed) == 83 and mapped - identity == gain and identity == 83 - k
                        assert mapped == popcount(as_mask(changed) & bitset)
                        for criterion in qualifying:
                            tallies[criterion] += 1
                            digests[criterion].update(bytes(remove + add))
                            choices[criterion] = min((remove, add), choices.get(criterion, (remove, add)))
            for criterion in criteria:
                expected = primary[cid]["minima"][criterion]
                assert tallies[criterion] == expected["inventory_count"]
                assert choices[criterion] == (tuple(expected["remove"]), tuple(expected["add"]))
                results[cid][criterion] = dict(size=k, replayed=tallies[criterion], sha256=digests[criterion].hexdigest())
    return results


def panel_incidences(events):
    panel_index = {name: index for index, name in enumerate(NAMES)}
    codes = {scope: [0] * 125 for scope in ("pooled", "down-tip", "up-tip")}
    support_sets = {scope: {name: set() for name in NAMES} for scope in codes}
    for name, tip, item in events:
        value = item["value"]
        for scope in ("pooled", tip):
            codes[scope][value] |= 1 << panel_index[name]
            support_sets[scope][name].add(value)
    return codes, support_sets


def panel_names(mask):
    return tuple(name for index, name in enumerate(NAMES) if mask & (1 << index))


def omitted_panel_census(events, accepted):
    known, explicit = panel_incidences(events)
    summaries = {scope: {menu: defaultdict(Counter) for menu in ("all", "center_anchored")} for scope in known}
    min_witnesses = {scope: {menu: {} for menu in ("all", "center_anchored")} for scope in known}
    mask_total = (1 << len(NAMES)) - 1
    slices = axis_slices()
    rivals = [(chart, support, slice_acceptance(chart, slices)) for chart, support in accepted.items() if chart != IDENTITY]
    for retained in range(1, mask_total + 1):
        names = panel_names(retained)
        for scope, table in known.items():
            observed = set.union(*(explicit[scope][name] for name in names))
            mask = sum(1 << value for value, panel_set in enumerate(table) if panel_set & retained)
            assert as_mask(observed) == mask
            margins = {chart: len(observed) - len(observed & support) for chart, support, _ in rivals}
            assert margins == {chart: len(observed) - popcount(mask & target) for chart, _, target in rivals}
            for menu in ("all", "center_anchored"):
                available = {chart: loss for chart, loss in margins.items() if menu == "all" or chart[0][0] == 0}
                margin = min(available.values())
                summary = summaries[scope][menu][len(names)]
                summary[margin] += 1
                witness = min_witnesses[scope][menu].get(len(names))
                if witness is None or margin < witness["margin"]:
                    min_witnesses[scope][menu][len(names)] = dict(margin=margin, panels=names,
                                                                  rival=chart_id(next(chart for chart in available
                                                                                      if available[chart] == margin)))
    return summaries, min_witnesses, known["pooled"]


def best_profile(counts, loss, allowed_bad, allowed_neutral, capacity, fixed, strict):
    candidates = profiles(counts, loss, loss, allowed_bad, allowed_neutral, fixed, strict)
    return candidates[0] if candidates and candidates[0][0] <= capacity else None


def check_small_panel_arms():
    universe = frozenset(range(5))
    reference = frozenset((0, 1, 2))
    panels = ((0, 1), (0, 2), (1, 2, 2))
    counts = Counter(x for panel in panels for x in panel)
    checked = 0
    for rival in map(frozenset, combinations(range(5), 3)):
        loss = len(reference - rival)
        if not loss:
            continue
        for selected in range(1, 1 << len(panels)):
            editable = [x for i, panel in enumerate(panels) if selected & (1 << i) for x in panel]
            held = {x for i, panel in enumerate(panels) if not selected & (1 << i) for x in panel}
            allowed = reference - held
            possible = {}
            for changes in product(sorted(universe), repeat=len(editable)):
                modified = set(changes) | held
                score = len(modified & rival) - len(modified & reference)
                flips = sum(x != y for x, y in zip(editable, changes))
                key = len(modified), score
                possible[key] = min(flips, possible.get(key, flips))
            for fixed, strict in product((False, True), repeat=2):
                literal = min((n for (size, diff), n in possible.items() if (not fixed or size == 3) and diff >= strict),
                              default=None)
                predicted = best_profile(counts, loss, allowed - rival, allowed & rival, len(editable), fixed, strict)
                assert literal == (predicted and predicted[0])
                checked += 1
    return checked


def occurrence_witness(chart, rival, droppable, edited_panels, counts, chosen, fixed, strict, messages, events):
    optimum, adverse, neutral, additions = chosen
    bad = sorted(droppable - rival, key=lambda x: (counts[x], x))[:adverse]
    shared = sorted(droppable & rival, key=lambda x: (counts[x], x))[:neutral]
    removed = bad + shared
    added = sorted(rival - TARGET)[:additions]
    good = sorted(TARGET - set(removed))
    mandatory = [x for x in removed for _ in range(counts[x])]
    scoped = defaultdict(list)
    for event in events:
        name, _, item = event
        if name in edited_panels:
            scoped[item["value"]].append(event)
    optional = [x for x in good for _ in scoped[x]]
    sources = (mandatory + optional)[:len(added)]
    moves = defaultdict(Counter)
    for source, target in zip(sources, added):
        moves[source][target] += 1
    for source in mandatory[len(added):]:
        moves[source][good[0]] += 1
    changes = build_witness({"pooled": moves}, {"pooled": scoped})
    assert len(changes) == optimum and {change["message"] for change in changes} <= set(edited_panels)
    replay = replay_witness(changes, chart, "pooled", messages, events)
    identity, alternative = replay["scores_identity_rival"]
    assert alternative - identity >= strict and (not fixed or replay["support_sizes"]["pooled"] == 83)
    if not strict or droppable - rival:
        assert min_by_dp(counts, len(TARGET - rival), len(TARGET - rival), droppable - rival,
                         droppable & rival, fixed, strict) == optimum
    return dict(editable_panels=edited_panels, chart=chart_id(chart), replay=replay, changes=changes)


def localized_census(events, known, accepted, counts, messages):
    full_panel_mask = (1 << len(NAMES)) - 1
    candidates = [(chart, accepted[chart]) for chart in accepted if chart != IDENTITY]
    best_by_size = defaultdict(dict)
    results = {}
    fixed_modes = (False, True)
    cache = {}
    for editable in range(1, full_panel_mask + 1):
        names = panel_names(editable)
        viable_changes = sum(name in names for name, _, _ in events)
        untouched = full_panel_mask ^ editable
        droppable = frozenset(x for x in TARGET if not (known[x] & untouched))
        result = {menu: {} for menu in ("all", "center_anchored")}
        for fixed, strict in product(fixed_modes, (False, True)):
            mode = ("fixed" if fixed else "variable") + "_" + ("win" if strict else "tie_or_win")
            key = droppable, viable_changes, fixed, strict
            if key not in cache:
                scored = []
                for chart, rival in candidates:
                    loss = len(TARGET - rival)
                    minima = best_profile(counts, loss, droppable - rival, droppable & rival, viable_changes, fixed, strict)
                    if minima:
                        scored.append((minima, chart))
                cache[key] = scored
            scored = cache[key]
            for menu in result:
                available = ((profile, chart) for profile, chart in scored if menu == "all" or chart[0][0] == 0)
                chosen = min(available, default=None)
                if chosen is None:
                    result[menu][mode] = None
                    continue
                score, chart = chosen
                result[menu][mode] = dict(moves=score[0], chart=chart_id(chart))
                current = best_by_size[menu, mode].get(len(names))
                if current is None or (score, chart, names) < current[:3]:
                    best_by_size[menu, mode][len(names)] = (score, chart, names, droppable, fixed, strict)
        results[editable] = dict(panels=names, extinguishable_types=sorted(droppable), minima=result)
    summaries = {}
    for (menu, mode), by_count in best_by_size.items():
        k = min(by_count)
        profile, chart, names, allowed, fixed, strict = by_count[k]
        witness = occurrence_witness(chart, accepted[chart], allowed, names, counts, profile,
                                     fixed, strict, messages, events)
        summaries.setdefault(menu, {})[mode] = dict(min_panels=k, witness=witness,
                                                     minima_by_panel_count={k: v[0][0] for k, v in by_count.items()})
    return summaries, results


def main():
    controls = check_small_panel_arms()
    print(f"{controls} small panel controls passed", flush=True)
    counts, events, hashes = load_eyes()
    assert all(frozenset(counter) == TARGET for counter in counts.values())
    output = ROOT / "results/work/W189"
    mappings = {chart: forward_map(chart) for chart in chart_catalogue()}
    accepted = {chart: acceptance(mapping) for chart, mapping in mappings.items()}
    primary = json.loads((output / "chart_distances_0.json").read_bytes())["charts"]
    near = replay_near_witnesses(accepted, mappings, primary)
    print(json.dumps({"near_charts": len(near), "criterion_witness_replays": sum(row["replayed"]
                    for chart in near.values() for row in chart.values())}), flush=True)
    margins, omission_witnesses, coverage = omitted_panel_census(events, accepted)
    messages = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    localized, panel_rows = localized_census(events, coverage, accepted, counts["pooled"], messages)
    report = dict(inputs_sha256=hashes, panel_controls=controls, near_type_witnesses=near, omission_margins=margins,
                  omission_margin_witnesses=omission_witnesses, localized=localized, panel_subsets=panel_rows)
    (output / "panel_sensitivity.json").write_text(json.dumps(report, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({menu: {name: [row["min_panels"], row["minima_by_panel_count"]] for name, row in data.items()}
                      for menu, data in localized.items()}))


if __name__ == "__main__":
    assert __debug__
    main()
