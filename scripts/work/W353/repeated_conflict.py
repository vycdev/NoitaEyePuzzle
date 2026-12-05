"""Fresh calibration of a contrary arrow observed in two distinct components."""

import argparse
import json
import time
from collections import defaultdict
from itertools import combinations

import audit
from carriers import CASES, one_case, plans
from screen import (
    GENERATED, RESULTS, NAMES, WIDTHS, components, deletion_ok, discover, donor_disjoint,
    forecast, glyph_pairs, read_inputs, starts_menu, two_donors, write_json,
)


def witness(tapes, panel, groups, flanks):
    for side in range(2):
        here, there = flanks[side], flanks[1 - side]
        donor_legs = defaultdict(list)
        opposing = defaultdict(list)
        for group in here:
            for leg in groups[group].legs:
                donor_legs[leg.donor].append((group, leg))
        for group in there:
            for leg in groups[group].legs:
                opposing[leg.donor].append((group, leg))
        for d in sorted(donor_legs.keys() & opposing.keys()):
            if len({k for k, _ in opposing[d]}) < 2:
                continue
            for teacher, train in donor_legs[d]:
                direct = dict(glyph_pairs(tapes, panel, train, True))
                inverse = {y: x for x, y in direct.items()}
                confirms = []
                for i, leg in donor_legs[d]:
                    if i != teacher and donor_disjoint((train, leg)):
                        n, predictions, inverse_conflict = forecast(tapes, panel, leg, direct, inverse)
                        if n >= 2 and not inverse_conflict and all(x == y for _, _, x, y in predictions):
                            confirms.append((i, leg))
                conflicting = defaultdict(list)
                for i, leg in opposing[d]:
                    if donor_disjoint((train, leg)):
                        n, predictions, _ = forecast(tapes, panel, leg, direct, inverse)
                        if n >= 2:
                            for arrow in sorted({(x, y, z) for _, x, y, z in predictions if y != z}):
                                conflicting[arrow].append((i, leg))
                for (u, a), (v, b) in combinations(confirms, 2):
                    if u == v or not donor_disjoint((a, b)):
                        continue
                    for arc, alternatives in conflicting.items():
                        for (z, c), (q, e) in combinations(alternatives, 2):
                            legs = (train, a, b, c, e)
                            if z == q or not donor_disjoint(legs):
                                continue
                            if not all(deletion_ok(flanks, groups, {teacher, u, v, k}) for k in (z, q)):
                                continue
                            return {"donor": d, "legs": [(l.start, l.other, l.width) for l in legs],
                                    "mismatch": arc, "component_ids": [teacher, u, v, z, q],
                                    "training_flank": side}
    return None


def call_menu(tapes, cuts, registry):
    evaluated = []
    for panel, (boundaries, groups) in enumerate(zip(cuts, components(registry))):
        for cut in boundaries:
            left = [i for i, g in enumerate(groups) if g.end <= cut]
            right = [i for i, g in enumerate(groups) if g.start >= cut]
            if min(len(left), len(right)) < 3 or not all(two_donors(f, groups) for f in (left, right)):
                continue
            selected = witness(tapes, panel, groups, (left, right))
            if selected:
                evaluated.append({"panel": panel, "cut": cut, "counts": [len(left), len(right)],
                                  "witness": selected})
    return evaluated


def independent_witnesses(tapes, panel, groups, flanks):
    for side in range(2):
        for teacher in flanks[side]:
            for train in groups[teacher]["legs"]:
                train_map = audit.observed(tapes, panel, train)[:-2]
                matched, conflicts = [], []
                for flank_id, collect in ((side, matched), (1 - side, conflicts)):
                    for gid in flanks[flank_id]:
                        if gid == teacher:
                            continue
                        for leg in groups[gid]["legs"]:
                            if train[0] != leg[0]:
                                continue
                            n, pairs, inverse = audit.forced(train_map, audit.observed(tapes, panel, leg))
                            if n < 2:
                                continue
                            wrong = {(x, a, b) for _, x, a, b in pairs if a != b}
                            if (not wrong and not inverse) if flank_id == side else bool(wrong):
                                collect.append((gid, leg, wrong))
                for (i, a, _), (j, b, _) in combinations(matched, 2):
                    if i == j:
                        continue
                    for (k, c, wrong_c), (l, d, wrong_d) in combinations(conflicts, 2):
                        if k == l or not wrong_c & wrong_d or not audit.separated((train, a, b, c, d)):
                            continue
                        if all(audit.retained(flanks, groups, (teacher, i, j, gid)) for gid in (k, l)):
                            yield (side, train[0], (teacher, i, j, k, l), (train, a, b, c, d), wrong_c & wrong_d)


def audit_registry(tapes, cuts, rows, calls):
    groups = audit.overlaps(rows)
    lookup = {(c["panel"], c["cut"]): c for c in calls}
    for panel, (boundaries, comps) in enumerate(zip(cuts, groups)):
        for cut in boundaries:
            flanks = [[i for i, c in enumerate(comps) if c["span"][1] <= cut],
                      [i for i, c in enumerate(comps) if c["span"][0] >= cut]]
            if min(map(len, flanks)) >= 3 and all(audit.diverse(flank, comps) for flank in flanks):
                feasible = list(independent_witnesses(tapes, panel, comps, flanks))
            else:
                feasible = []
            given = lookup.get((panel, cut))
            assert bool(given) == bool(feasible)
            if given:
                w = given["witness"]
                legs = tuple((w["donor"], *row) for row in w["legs"])
                ids = tuple(w["component_ids"])
                assert any(s == w["training_flank"] and d == w["donor"]
                           and k[0] == ids[0] and set(k[1:]) == set(ids[1:])
                           and a[0] == legs[0] and set(a[1:]) == set(legs[1:])
                           and tuple(w["mismatch"]) in m
                           for s, d, k, a, m in feasible)


def generation():
    begin = time.perf_counter()
    tapes, cuts, masks = read_inputs()
    lengths = list(map(len, tapes))
    menus = starts_menu(lengths, masks)[8]
    options = plans(cuts, menus)
    packs, truth = zip(*(one_case(4000 + i, lengths, menus, options) for i in range(CASES)))
    data = {"packets": packs, "cuts": cuts, "masks": [sorted(x) for x in masks]}
    source = write_json(GENERATED / "repeated_inputs.json", data)
    answer = write_json(GENERATED / "repeated_truth.json", truth)
    write_json(RESULTS / "repeated_inputs.json",
               {"sha256": source, "truth_commitment": answer, "seconds": time.perf_counter() - begin})


def seal():
    begin = time.perf_counter()
    data = json.loads((GENERATED / "repeated_inputs.json").read_text())
    cuts = data["cuts"]
    masks = list(map(set, data["masks"]))
    scores = []
    for pair in data["packets"]:
        out = []
        for tapes in pair:
            starts = starts_menu(list(map(len, tapes)), masks)
            rows, counts = discover(tapes, starts)
            calls = call_menu(tapes, cuts, rows)
            out.append({"cut_calls": calls, "width_counts": counts, "registry_hash": audit.registry_hash(rows)})
        scores.append(out)
    path = GENERATED / "repeated_scored.json"
    h = write_json(path, scores)
    write_json(RESULTS / "repeated_seal.json",
               {"sha256": h, "bytes": path.stat().st_size, "seconds": time.perf_counter() - begin})


def original_diagnostics():
    receipt = json.loads((RESULTS / "carrier_inputs.json").read_text())
    seal_receipt = json.loads((RESULTS / "carrier_seal.json").read_text())
    data = audit.read_bulk("carrier_inputs.json", receipt["sha256"])
    answer = audit.read_bulk("carrier_truth.json", receipt["truth_commitment"])
    original = audit.read_bulk("carrier_scored.json", seal_receipt["sha256"])
    results = []
    for pair, truth, scores in zip(data["packets"], answer, original):
        flag = 1 - truth["switch_arm"]
        arm, reference = pair[flag], scores[flag]
        if not reference["calls"]:
            continue
        rows = reference["registry"]
        calls = call_menu(arm, data["cuts"], rows)
        audit_registry(arm, data["cuts"], rows, calls)
        results.append({"case": truth["case"], "original": reference["calls"],
                        "retained": [[c["panel"], c["cut"]] for c in calls]})
    return results


def grade():
    begin = time.perf_counter()
    receipts = json.loads((RESULTS / "repeated_inputs.json").read_text())
    hashes = json.loads((RESULTS / "repeated_seal.json").read_text())
    data = audit.read_bulk("repeated_inputs.json", receipts["sha256"])
    truth = audit.read_bulk("repeated_truth.json", receipts["truth_commitment"])
    scores = audit.read_bulk("repeated_scored.json", hashes["sha256"])
    cuts, masks = data["cuts"], list(map(set, data["masks"]))
    lengths = list(map(len, data["packets"][0][0]))
    menus = {w: audit.allowed(masks, lengths, w) for w in WIDTHS}
    outcome = []
    for pair, answer, scored in zip(data["packets"], truth, scores):
        for tape, expected in zip(pair, scored):
            rows, counts = audit.validated_edges(tape, menus)
            assert audit.registry_hash(rows) == expected["registry_hash"]
            assert counts == expected["width_counts"]
            audit_registry(tape, cuts, rows, expected["cut_calls"])
        flag = answer["switch_arm"]
        positive, stationary = [scored[x]["cut_calls"] for x in (flag, 1 - flag)]
        target, actual = answer["focal"], answer["cut"]
        native = cuts[target]
        selection = min(positive, key=lambda e: (-min(e["counts"]), -sum(e["counts"]), e["panel"], e["cut"]),
                        default=None)
        correct = bool(selection and selection["panel"] == target
                       and abs(native.index(selection["cut"]) - native.index(actual)) <= 1)
        outcome.append({"case": answer["case"], "truth": [target, actual], "positive": positive,
                        "stationary": stationary, "correct": correct})
    correct = sum(row["correct"] for row in outcome)
    false = sum(bool(row["stationary"]) for row in outcome)
    results = {"correct": correct, "false": false, "records": outcome,
               "qualified": correct >= 18 and false <= 2, "original_stationary": original_diagnostics(),
               "independent_registries": 48, "cut_counts": 48 * sum(map(len, cuts)),
               "seconds": time.perf_counter() - begin}
    write_json(RESULTS / "repeated.json", results)
    print(json.dumps({k: results[k] for k in ("correct", "false", "qualified", "original_stationary")}))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=("generate", "score", "grade"))
    {"generate": generation, "score": seal, "grade": grade}[p.parse_args().stage]()
