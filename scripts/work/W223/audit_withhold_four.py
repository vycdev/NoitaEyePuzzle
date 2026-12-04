"""Replay the copy-graph geometry and both held-out subset selectors."""

import random
import time
from collections import Counter
from itertools import combinations

from audit import GENERATED, LENGTHS, RESULTS, check_sample, read_json, read_lines, reconstruct_runes
from audit_comb import check_decision
from audit_histogram import check_histogram
from audit_networks import verify_graphs
from audit_origins import PAIRS, cross_geometry, literal_edges
from audit_robust import all_and_deleted, project, score_from_margins
from run import write_json


def removed_sets(count):
    return tuple(
        tuple(index for index, edge in enumerate(PAIRS) if set(edge) & out)
        for out in map(set, combinations(range(9), count))
    )


def from_projected(prepared_hits, exposures, omissions):
    subset_hits = all_and_deleted(prepared_hits, omissions)
    return [
        [score_from_margins(counts[-1], margins[-1], count, pairs)
         for count, pairs in zip(counts[:-1], margins[:-1])]
        for counts, margins in zip(subset_hits, exposures)
    ]


def replay_five_geometry(record):
    ordered = record["order"]
    hub, *receivers = ordered
    layouts = {
        "hub_8": [(receiver, hub) for receiver in receivers],
        "cycle_7": [(receivers[index], receivers[(index + 1) % 7]) for index in range(7)],
        "cycle_8": [(receivers[index], receivers[(index + 1) % 8]) for index in range(8)],
    }
    counts = {}
    for arm, edges in layouts.items():
        counts[arm] = sum(
            all(not (set(edge) <= kept) for edge in edges)
            for kept in map(set, combinations(range(9), 5))
        )
    assert counts == record["five_zero_subsets"] == {"hub_8": 56, "cycle_7": 7, "cycle_8": 2}


def check_capped_draws(record, clean):
    rng = random.Random(f"W223|withhold_four|hold|{record['index']}|layout")
    charts = record["clock"]["charts"]
    inverse = [{label: symbol for symbol, label in enumerate(row)} for row in charts]
    cached = {}

    def valid_edge(start, donor, receiver):
        receive_at = start + 34
        for kind, packet in clean.items():
            tract = packet[donor][start:start + 28]
            if kind == "clock":
                tract = [
                    charts[(receive_at + i) % len(charts)][inverse[(start + i) % len(charts)][label]]
                    for i, label in enumerate(tract)
                ]
            receiver_body = packet[receiver]
            boundary = receiver_body[receive_at - 1:receive_at] + tract + receiver_body[receive_at + 28:receive_at + 29]
            if any(a == b for a, b in zip(boundary, boundary[1:])):
                return False
        return True

    for _ in range(4096):
        hub, *receivers = rng.sample(range(9), 9)
        start = rng.randrange(min(LENGTHS) - 61)
        edges = [(hub, receiver) for receiver in receivers]
        for n in (3, 5, 7, 8):
            edges.extend((receivers[position], receivers[(position + 1) % n]) for position in range(n))
        for donor, receiver in edges:
            cell = (start, donor, receiver)
            if cell not in cached:
                cached[cell] = valid_edge(*cell)
            if not cached[cell]:
                break
        else:
            raise AssertionError("A capped case had an eligible sampled layout")


def main():
    start = time.perf_counter()
    initial = GENERATED / "four_calibration_first.json"
    if initial.exists():
        assert initial.read_bytes() == (RESULTS / "four_calibration.json").read_bytes()
    runes = reconstruct_runes()
    geometry = [project(row) for row in cross_geometry()]
    methods = ("robust_cross", "robust_five")
    exclusions = {name: removed_sets(count) for name, count in zip(methods, (2, 4))}
    opportunities = {name: all_and_deleted(geometry, masks) for name, masks in exclusions.items()}
    calibration = read_json(RESULTS / "four_calibration.json")["references"]
    seven = read_json(RESULTS / "robust_calibration.json")["references"]
    reference = {}
    five = "robust_five"
    for law, values in calibration.items():
        assert seven[law]["robust_cross"] == values["robust_cross"]
        replayed = []
        for index, row in enumerate(read_lines(GENERATED / f"robust_cal_{law}.jsonl")):
            packet = row["null"]["clean"] if law == "hist" else row["clean"]
            hit_counts = [project(edge) for edge in literal_edges(packet)]
            profiles = from_projected(hit_counts, opportunities[five], exclusions[five])
            maximum = max(map(max, profiles))
            assert abs(maximum - values[five][index]) <= 1e-14
            replayed.append(maximum)
        reference[law] = {"robust_cross": values["robust_cross"], five: replayed}

    calls = {(row["period"], row["index"], row["kind"], row["arm"]): row["outputs"]
             for row in read_lines(GENERATED / "four_cases.jsonl")}
    tallies, paired = {}, {}
    observations, accepted = 0, 0
    capped = []
    for case in read_lines(GENERATED / "four_held_out.jsonl"):
        check_sample(runes, case["clock"])
        check_sample(runes, case["stationary"])
        check_histogram({"plant": case["clock"], "null": case["hist"]})
        clean = {kind: case[kind]["clean"] for kind in ("clock", "stationary", "hist")}
        within = {kind: case[kind]["copy"] for kind in clean}
        arms = {"clean": clean, "within_copy": within}
        if "copies" in case:
            verify_graphs(case)
            replay_five_geometry(case)
            arms.update({name: case["copies"][name] for name in ("hub_8", "cycle_7", "cycle_8")})
            accepted += 1
        else:
            check_capped_draws(case, clean)
            capped.append([case["period"], case["index"]])
        for arm, specimens in arms.items():
            for kind, packet in specimens.items():
                period = case["period"]
                outcomes = calls.pop((period, case["index"], kind, arm))
                hit_counts = [project(edge) for edge in literal_edges(packet)]
                label = f"{period}/{kind}/{arm}"
                tally = tallies.setdefault(label, {name: Counter() for name in methods})
                for name in methods:
                    profiles = from_projected(hit_counts, opportunities[name], exclusions[name])
                    check_decision(list(map(min, zip(*profiles))), outcomes[name], reference, name)
                    result = outcomes[name]
                    call = result["call"]
                    tally[name][str(call) if call is not None else result["decision"]] += 1
                    observations += 1
                first, second = [outcomes[name]["call"] for name in methods]
                paired.setdefault(label, Counter())["same" if first == second else f"{first}->{second}"] += 1
    recorded = read_json(RESULTS / "four.json")
    assert not calls and recorded["summary"] == tallies and recorded["paired"] == paired
    assert recorded["capped_graph_layouts"] == capped and accepted + len(capped) == 96
    write_json(RESULTS / "four_audit.json", {
        "seconds": time.perf_counter() - start,
        "directions_and_ranks": observations, "accepted_graphs": accepted,
        "independently_replayed_capped_layouts": len(capped),
        "five_body_reference_maxima": 798, "five_body_subsets": 126,
        "zero_direct_edge_subsets": {"hub_8": 56, "cycle_7": 7, "cycle_8": 2},
    })


if __name__ == "__main__":
    main()
