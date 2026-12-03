"""Exact conditional relabelling controls for the registered held-out flank."""

import random
import time
from collections import Counter, defaultdict
from itertools import permutations, product
from math import factorial, prod
from runpy import run_path

from common import ARMS, CORE, GENERATED, HALO, HERE, RESULTS, load, no_doubles, record, save, utc
from score import classify

WIDTH = 16
CAP = 1_000_000
LAWS = ("preserve_visibility", "fix_core_names")


def chart_of(edges):
    a_map, b_map = {}, {}
    for a, b in edges:
        if a_map.setdefault(a, b) != b or b_map.setdefault(b, a) != a:
            return None
    return a_map, b_map


def orbits(outer, known_labels, law):
    groups = defaultdict(list)
    for label, count in sorted(Counter(outer).items()):
        visible = label in known_labels
        pinned = label if visible and law == "fix_core_names" else None
        groups[count, visible, pinned].append(label)
    return list(groups.values())


def constraints(packet, coordinates):
    a, b = packet["bodies"]
    a_start, b_start = packet["starts"]
    ae, be = a_start + CORE, b_start + CORE
    x, y = a[ae:], b[be:]
    core_edges = list(zip(a[a_start:ae], b[b_start:be]))
    core_forward, core_back = chart_of(core_edges)
    outer = y[HALO:HALO + WIDTH]
    neighbors = set(((outer[0], y[HALO - 1]), (outer[-1], y[HALO + WIDTH])))
    menu = [("none", None)] + [(kind, pos) for kind in ARMS[:3] for pos in range(HALO)]
    candidates = []
    for index, (kind, at) in enumerate(menu):
        pairs = coordinates(kind, at, HALO + WIDTH)
        # Inside pairs on the second side fix labels even for a seam.
        fixed = chart_of(core_edges + [(x[i], y[j]) for i, j in pairs if j < HALO])
        outer_pairs = [(x[i], y[j]) for i, j in pairs if j >= HALO]
        linked = chart_of(outer_pairs)
        predict = {x[i] for i, j in pairs if min(i, j) >= HALO and x[i] in core_forward}
        if fixed is None or linked is None or len(predict) < 2:
            continue
        fixed_forward, fixed_back = fixed
        _, class_to_a = linked
        domain = {}
        for original, a_label in class_to_a.items():
            if a_label in fixed_forward:
                domain[original] = {fixed_forward[a_label]}
            else:
                domain[original] = set(outer) - fixed_back.keys()
        candidates.append((index, domain))
    return menu, candidates, outer, neighbors, set(core_back), be + HALO


def permitted_masks(groups, candidates):
    return {(x, y): sum(1 << i for i, domain in candidates if x not in domain or y in domain[x])
            for group in groups for x, y in product(group, repeat=2)}


def orbit_distribution(groups, neighbors, initial, allowed):
    global_masks = Counter({initial: 1})
    transitions = 0
    for group in groups:
        partial = Counter({(0, initial): 1})
        for label in group:
            updated = Counter()
            for (filled, mask), weight in partial.items():
                for j, new in enumerate(group):
                    bit = 1 << j
                    if filled & bit or (label, new) in neighbors:
                        continue
                    transitions += 1
                    if transitions > CAP:
                        return None, transitions
                    updated[filled | bit, mask & allowed[label, new]] += weight
            partial = updated
        local = Counter()
        for (_, mask), weight in partial.items():
            local[mask] += weight
        both = Counter()
        for (one, a), (two, b) in product(global_masks.items(), local.items()):
            both[one & two] += a * b
        global_masks = both
    return global_masks, transitions


def literal_permutation(packet, change, begin, original, menu, initial, allowed):
    q = [change[x] for x in original]
    a, b = packet["bodies"]
    varied = b[:begin] + q + b[begin + WIDTH:]
    if not no_doubles(varied):
        return None
    assert Counter(varied) == Counter(b)
    assert chart_of(zip(original, q)) is not None
    result = classify({"bodies": [a, varied], "starts": packet["starts"]}, WIDTH)
    found = sum(1 << i for i, row in enumerate(result["rows"]) if row["status"] == "supported")
    combined = initial
    for before, after in change.items():
        combined &= allowed[before, after]
    assert found == combined
    assert [(r["kind"], r["site"]) for r in result["rows"]] == menu
    return found


def type_call(mask, menu):
    supported = {kind for i, (kind, _) in enumerate(menu) if mask & (1 << i)}
    if len(supported) == 1:
        return next(iter(supported))
    return "ambiguous" if supported else "silent"


def main():
    started_utc, started = utc(), time.perf_counter()
    inputs = load(RESULTS / "inputs.json")
    assert all(record(GENERATED / f"{n}.json") == inputs[n] for n in ("packets", "answers"))
    packets, truth = (load(GENERATED / f"{n}.json") for n in ("packets", "answers"))
    literal = run_path(str(HERE / "replay.py"))
    source_key = literal["source_key"]
    planted_group = {source_key(answer["language"], answer["source"]) for answer in truth.values()
                     if answer["arm"] == "unrelated"}
    placements = [ident for ident, answer in truth.items() if answer["arm"] in ARMS[:3]
                  and source_key(answer["language"], answer["source"]) in planted_group]
    assert len(placements) == 48
    rng = random.Random(1370601)
    rows = {}
    totals = defaultdict(Counter)
    for ident in placements:
        packet = packets[ident]
        answer = truth[ident]
        menu, candidates, flank, neighbors, known, begin = constraints(packet, literal["coordinates"])
        initial = sum(1 << i for i, _ in candidates)
        details = {}
        for law in LAWS:
            groups = orbits(flank, known, law)
            allowed = permitted_masks(groups, candidates)
            masks, transitions = orbit_distribution(groups, neighbors, initial, allowed)
            tally = totals[law]
            tally["assignment_transitions"] += transitions
            if masks is None:
                tally["caps"] += 1
                details[law] = {"unresolved": "assignment cap", "transitions": transitions}
                continue
            whole = sum(masks.values())
            raw = prod(factorial(len(group)) for group in groups)
            assert 0 < whole <= raw
            identity = literal_permutation(packet, {x: x for x in flank}, begin, flank, menu, initial, allowed)
            assert identity in masks
            actual = Counter()
            if raw <= 128:
                for option in product(*(permutations(group) for group in groups)):
                    change = {x: y for group, perm in zip(groups, option) for x, y in zip(group, perm)}
                    observed = literal_permutation(packet, change, begin, flank, menu, initial, allowed)
                    if observed is not None:
                        actual[observed] += 1
                assert masks == actual
                tally["exhaustive_literal_orbits"] += 1
            else:
                for _ in range(32):
                    for _ in range(1024):
                        change = {x: y for group in groups for x, y in zip(group, rng.sample(group, len(group)))}
                        observed = literal_permutation(packet, change, begin, flank, menu, initial, allowed)
                        if observed is not None:
                            assert observed in masks
                            actual[observed] += 1
                            break
                    else:
                        raise RuntimeError("literal permutation sample cap")
                tally["sampled_literal_orbits"] += 1
            tally["literal_checks"] += sum(actual.values()) + 1
            calls = Counter()
            for mask, weight in masks.items():
                calls[type_call(mask, menu)] += weight
            identity_type = type_call(identity, menu)
            edited_calls = sum(calls[kind] for kind in ARMS[:3])
            changed, changed_calls = whole - 1, edited_calls - (identity_type in ARMS[:3])
            tally["scored"] += 1
            tally["legal_permutations"] += whole
            tally["changed_permutations"] += changed
            tally["changed_edit_calls"] += changed_calls
            tally["informative"] += changed > 0
            tally["informative_at_most_five_percent"] += changed > 0 and 20 * changed_calls <= changed
            tally["unchanged_edit_call"] += identity_type in ARMS[:3]
            details[law] = {"raw": raw, "legal": whole, "changed": changed, "calls": calls, "identity": identity_type,
                            "changed_edit_calls": changed_calls, "masks": masks, "assignment_transitions": transitions}
        rows[ident] = {"arm": answer["arm"], "language": answer["language"],
                       "density": answer["density"], "references": details}
    out = {"tallies": totals, "cases": rows,
           "visibility_specificity_condition": totals[LAWS[0]]["informative_at_most_five_percent"] >= 40,
           "code": record(HERE / "outer_controls.py"), "start_utc": started_utc, "end_utc": utc(),
           "seconds": time.perf_counter() - started}
    save(RESULTS / "outer_controls.json", out)
    print({"tallies": totals, "visibility_specificity_condition": out["visibility_specificity_condition"],
           "seconds": out["seconds"]})


if __name__ == "__main__":
    main()
