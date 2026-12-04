"""Rebuild W197 wiring and grade the sealed decisions against synthetic truth."""

import argparse
import random
from collections import Counter
from itertools import product
from time import perf_counter

import endpoint_screen as model
from audit import (endpoint_ranges, independent_index, literal_source, mask_contains,
                   mismatch_counts, replay_closure, summarize_mode, verify_draws)
from precision import replay_options
from scripts.work.W103.replay import wire_by_source_slot
from scripts.work.W154.replay import graph_summary

w177 = model.w177


def verify_population(public, truths, seed_base, order_seed, separate_cues=False):
    groups = {}
    ordered_keys = []
    by_id = {packet["id"]: packet for packet in public}
    for record in truths["packets"]:
        group = groups.setdefault(record["seed"], {})
        assert record["arm"] not in group
        group[record["arm"]] = record
        packet = by_id[record["id"]]
        for leg, (_, b, width) in enumerate(record["tracts"]):
            cue_seed = (record["seed"] << 1) if separate_cues else record["seed"]
            error = model.ERRORS[random.Random(cue_seed + 600000 + leg).randrange(8)]
            assert error == record["errors"][leg]
            assert packet["starts"][leg] == b
            assert packet["lengths"][leg] == width + error
    saved_seed = w177.SEED_BASE
    try:
        # W177's independent reconstruction accepts a fixed module seed base.
        w177.SEED_BASE = seed_base
        checked = verify_draws(truths["counts"], groups)
    finally:
        w177.SEED_BASE = saved_seed
    for seed, group in sorted(groups.items()):
        ordered_keys.extend((seed, arm) for arm in w177.ARMS)
        assert len({tuple(by_id[r["id"]]["lengths"]) for r in group.values()}) == 1
    random.Random(order_seed).shuffle(ordered_keys)
    assert ordered_keys == [(truth["seed"], truth["arm"]) for truth in truths["packets"]]
    return checked


def graph_edges(wiring, receiver, span):
    a, b, width = span
    return {(wiring[0][i, axis], wiring[receiver][j, axis])
            for i, j in zip(range(a, a + width), range(b, b + width))
            for axis in (0, 1, 2)}


def graph_frontier(rows, menus):
    """Independently reconstruct the graph at every possible retained pair."""
    tables, counts = [], []
    for periods in w177.PERIODS:
        maps = [wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
        usable = []
        for receiver, windows in enumerate(menus, 1):
            labels = {}
            for i, span in enumerate(windows):
                edges = graph_edges(maps, receiver, span)
                if not graph_summary([edges])["rejected"]:
                    labels[i] = edges
            usable.append(labels)
        first, second = usable
        counts.append(len(first) * len(second))
        table = [[i, j] for i, j in product(first, second)
                 if not graph_summary([first[i], second[j]])["rejected"]]
        tables.append(table)
    return tables, counts


def audit_mask(mode, window, start, cue):
    assert window[1] == start
    width = window[2]
    if mode == "start":
        return True
    lower, upper = {"tolerance1": (-1, 1), "tolerance2": (-2, 2), "shifted3": (1, 5)}[mode]
    return lower <= width - cue <= upper


def verify_projections(pairs, menus, expected):
    projection = [sorted({pair[leg] for pair in pairs}) for leg in range(2)]
    ranges = [endpoint_ranges([menu[index] for index in values])
              for menu, values in zip(menus, projection)]
    assert expected == {"pairs": len(pairs), "projection": projection, "ranges": ranges}


def strict_overhangs(table, menus, actual, source):
    changed = [
        {i for i, (a, b, n) in enumerate(menu)
         if [a, b] == planted[:2] and n > planted[2]
         and source[0][a:a + n] != source[receiver][b:b + n]}
        for receiver, (menu, planted) in enumerate(zip(menus, actual), 1)
    ]
    truth_ids = [menu.index(window) for menu, window in zip(menus, actual)]
    return [[i, j, int(i in changed[0]) + 2 * int(j in changed[1]),
             i == truth_ids[0] or j == truth_ids[1]]
            for i, j in table if i in changed[0] or j in changed[1]]


def summarize_packet(packet, forecast, truth, index, tallies, shifts):
    rows = packet["rows"]
    mode_hits = {}
    true_period, tracts, arm = (truth[key] for key in ("tuple_index", "tracts", "arm"))
    periods = w177.PERIODS[true_period]
    chart = truth["chart"]
    source = literal_source(rows, periods, chart, tuple(map(tuple, truth["bank"])))
    assert source == [list(map(tuple, row)) for row in truth["source"]]
    mismatches = mismatch_counts(source, tracts)
    assert [i + 1 for i, n in enumerate(mismatches) if n] == (
        [] if arm == "two" else [truth["absent"]])

    menus = [[list(window) for window in w177.GEOMETRIES
              if window[1] == start and window[2] <= 18 and mask_contains(window, "hinted")]
             for start in packet["starts"]]
    assert menus == forecast["menus"]
    table, checks = graph_frontier(rows, menus)
    assert table == forecast["table"] and checks == forecast["union_checks"]
    oracle_pairs = (strict_overhangs(table[true_period], menus, tracts, source)
                    if arm == "two" else [])
    exact_ids = [menu.index(tract) for menu, tract in zip(menus, tracts)]
    if arm == "two":
        assert exact_ids in table[true_period]
    options = replay_options(rows, index)
    assert [sorted(leg) for leg in forecast["options"]] == [
        sorted(item for item in leg if item[2] in menu) for leg, menu in zip(options, menus)]
    for mode, record in forecast["modes"].items():
        allowed_ids = [[i for i, span in enumerate(menu) if audit_mask(mode, span, start, cue)]
                       for menu, start, cue in zip(menus, packet["starts"], packet["lengths"])]
        assert allowed_ids == record["admitted"]
        admitted = [{tuple(menu[i]) for i in ids} for menu, ids in zip(menus, allowed_ids)]
        filtered = [[hit for hit in leg if tuple(hit[2]) in mask]
                    for leg, mask in zip(options, admitted)]
        choices = [leg[0] if leg else None for leg in filtered]
        assert choices == record["choices"]
        survivor_sets, chart_mismatches = replay_closure(rows, choices, chart, record["closure"])
        assert list(survivor_sets.values()) == record["periods"]
        tally = tallies[mode][arm]
        outcome = summarize_mode(tally, arm, {"choices": choices}, truth,
                                 survivor_sets, chart_mismatches[true_period])
        eligible = [{(item[3], tuple(item[2])) for item in leg} for leg in filtered]
        counts = Counter()
        for setting, pairs in enumerate(table):
            survivors = [(i, j) for i, j in pairs
                         if i in allowed_ids[0] and j in allowed_ids[1]]
            aliased = [(i, j) for i, j in survivors
                       if (setting, tuple(menus[0][i])) in eligible[0]
                       and (setting, tuple(menus[1][j])) in eligible[1]]
            verify_projections(survivors, menus, record["endpoints"][setting])
            verify_projections(aliased, menus, record["aliased_endpoints"][setting])
            counts["closure_pairs"] += len(survivors)
            counts["aliased_pairs"] += len(aliased)
        if arm == "two":
            admitted_truths = [tuple(tract) in mask for tract, mask in zip(tracts, admitted)]
            alias_truths = [(true_period, tuple(tract)) in mask for tract, mask in zip(tracts, eligible)]
            retained_overhangs = [n for n, (i, j, _, _) in enumerate(oracle_pairs)
                                  if i in allowed_ids[0] and j in allowed_ids[1]]
            counts.update({
                "true_legs_admitted": sum(admitted_truths), "both_true_admitted": all(admitted_truths),
                "true_legs_aliased": sum(alias_truths), "both_true_aliased": all(alias_truths),
                "strict_overhang_pairs": len(retained_overhangs),
                "strict_overhang_packets": bool(retained_overhangs),
                "fixed_other_overhangs": sum(oracle_pairs[n][3] for n in retained_overhangs),
                "fixed_other_packets": any(oracle_pairs[n][3] for n in retained_overhangs),
            })
            assert bool(admitted_truths[0] and admitted_truths[1]) == (
                exact_ids[0] in allowed_ids[0] and exact_ids[1] in allowed_ids[1])
            for leg, error in enumerate(truth["errors"]):
                shifts[mode][error].update({"total": 1, "geometric": admitted_truths[leg],
                                            "alias_eligible": alias_truths[leg],
                                            "selected_exact": outcome["exact"][leg]})
            outcome["overhang_ids"] = retained_overhangs
        tally.update(counts)
        mode_hits[mode] = {"grade": outcome, "counts": counts, "sizes": list(map(len, allowed_ids)),
                           "endpoint_sets": record["endpoints"], "alias_sets": record["aliased_endpoints"]}
    return {"id": packet["id"], "arm": arm, "tuple_index": true_period, "tracts": tracts,
            "errors": truth["errors"], "menus": menus, "overhangs": oracle_pairs, "modes": mode_hits}


def grades(stem="primary", seed_base=model.SEED, order_seed=model.ORDER, separate_cues=False):
    files = model.paths(stem)
    public, truths, sealed = (w177.read(files[k]) for k in ("public", "truth", "seal"))
    assert sealed["public"] == w177.digest(files["public"])
    assert sealed["protocol"] == truths["protocol"] == model.protocol_pin()
    cohorts = verify_population(public, truths, seed_base, order_seed, separate_cues)
    assert len(public) == len(sealed["packets"]) == len(truths["packets"]) == 3 * sum(cohorts)
    index = independent_index()
    tallies = {mode: {arm: Counter() for arm in w177.ARMS} for mode in model.MODES}
    shifts = {mode: {error: Counter() for error in sorted(set(model.ERRORS))} for mode in model.MODES}
    records = []
    for packet, forecast, truth in zip(public, sealed["packets"], truths["packets"]):
        assert packet["id"] == forecast["id"] == truth["id"]
        records.append(summarize_packet(packet, forecast, truth, index, tallies, shifts))
    paired = {mode: Counter() for mode in model.MODES}
    for packet in records:
        if packet["arm"] != "two":
            continue
        def exact(mode):
            grade = packet["modes"][mode]["grade"]
            return all(grade["exact"]) and grade["survivors"]["union"] == [packet["tuple_index"]]
        old = exact("start")
        for mode, counter in paired.items():
            new = exact(mode)
            counter.update({f"{int(old)}->{int(new)}": 1})
    base = tallies["start"]["two"]["exact_dual_unique_true"]
    primary = tallies["tolerance2"]
    compared = primary["two"]["exact_dual_unique_true"]
    criteria = {"full_cohort": cohorts == [8] * 6, "exact_dual_36": compared >= 36,
                "gain_12": compared - base >= 12,
                "false_dual_max_4": all(primary[arm]["false_dual"] <= 4 for arm in ("one", "renamed"))}
    opportunity_counts = {mode: {
        "trials": 6 * sum(sum(packet["modes"][mode]["sizes"]) for packet in records),
        "dual_geometries": 6 * sum(record["modes"][mode]["sizes"][0] *
                                   record["modes"][mode]["sizes"][1] for record in records),
    } for mode in model.MODES}
    summary = {"draws": truths["counts"], "tallies": tallies, "by_signed_error": shifts,
               "paired_exact": paired, "criteria": criteria, "primary_pass": all(criteria.values()),
               "menu_counts": opportunity_counts, "chart_cells": len(public) * 78,
               "all_stage_checks": 18 * len(public) * len(model.MODES),
               "union_graph_checks": sum(sum(p["union_checks"]) for p in sealed["packets"])}
    if separate_cues:
        # Complete interval sets remain in the pinned seal. Keep its evaluated copy compact.
        for record in records:
            for mode in record["modes"].values():
                del mode["endpoint_sets"], mode["alias_sets"]
    w177.write(model.RESULTS / f"{stem}.json", {"pins": {name: w177.digest(path) for name, path in files.items()},
                                              **summary, "packets": records})
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    start = perf_counter()
    print(w177.json.dumps({**grades(), "wall_seconds": perf_counter() - start}, indent=2))
