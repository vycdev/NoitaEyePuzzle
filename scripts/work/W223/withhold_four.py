"""Extend the conservative cross-body comparison from two to four omissions."""

import time
from collections import Counter
from itertools import combinations

from comb import LAWS, PAIRS, cross_pair_counts, decide, infer_all, label_positions
from histogram import erase_clock
from networks import CopyLayoutCap, graph_copies, graph_layouts
from panel import CLOCKS, GENERATED, RESULTS, draw_pair, sha256, source_runes
from robust import EDGES_EXPOSURE, METHOD, SUBSET_EDGES, SUBSET_EXPOSURE
from run import HELD_OUT, dump_row, write_json
from audit import read_json, read_lines

NAMESPACE = "W223|withhold_four|hold"
FIVE = "robust_five"
FIVE_SUBSETS = tuple(combinations(range(9), 5))
FIVE_EDGES = tuple(
    tuple(edge for edge, (left, right) in enumerate(PAIRS) if left in subset and right in subset)
    for subset in FIVE_SUBSETS
)
FIVE_EXPOSURE = [
    list(map(sum, zip(*(EDGES_EXPOSURE[index] for index in edges))))
    for edges in FIVE_EDGES
]
GEOMETRY = ((METHOD, SUBSET_EDGES, SUBSET_EXPOSURE), (FIVE, FIVE_EDGES, FIVE_EXPOSURE))


def edge_counts(packet):
    positions = label_positions(packet)
    return [cross_pair_counts(positions[left], positions[right]) for left, right in PAIRS]


def subset_profiles(hits, edge_sets, exposures):
    return [
        infer_all(list(map(sum, zip(*(hits[index] for index in edges)))), exposure)
        for edges, exposure in zip(edge_sets, exposures)
    ]


def references_for_five():
    frozen_seven = read_json(RESULTS / "robust_calibration.json")["references"]
    reference = {}
    source_hashes = {}
    for law in LAWS:
        path = GENERATED / f"robust_cal_{law}.jsonl"
        source_hashes[law] = sha256(path)
        peaks = []
        for record in read_lines(path):
            clean = record["null"]["clean"] if law == "hist" else record["clean"]
            values = subset_profiles(edge_counts(clean), FIVE_EDGES, FIVE_EXPOSURE)
            peaks.append(max(map(max, values)))
        reference[law] = {FIVE: peaks, METHOD: frozen_seven[law][METHOD]}
    write_json(RESULTS / "four_calibration.json", {
        "references": reference, "source_bulk_sha256": source_hashes,
        "seven_body_reference_sha256": sha256(RESULTS / "robust_calibration.json"),
    })
    return reference


def five_body_geometry(order, donor_start):
    layouts = graph_layouts(order, donor_start)
    counts = {}
    for arm in ("hub_8", "cycle_7", "cycle_8"):
        edges = layouts[arm]
        counts[arm] = sum(
            not any(donor in subset and receiver in subset for donor, receiver, _ in edges)
            for subset in FIVE_SUBSETS
        )
    return counts


def main():
    start = time.perf_counter()
    runes = source_runes()
    reference = references_for_five()
    print("Both five-body reference banks frozen", flush=True)
    source_path = GENERATED / "four_held_out.jsonl"
    outputs_path = GENERATED / "four_cases.jsonl"
    summary, paired = {}, {}
    capped = []
    with source_path.open("x", encoding="utf-8") as handle, outputs_path.open("x", encoding="utf-8") as output:
        for period in CLOCKS[:4]:
            for index in range(HELD_OUT):
                clock = draw_pair(runes, index, period, NAMESPACE)
                stationary = draw_pair(runes, index, 0, NAMESPACE)
                hist = erase_clock(clock, NAMESPACE)
                variants = {"clock": clock, "stationary": stationary, "hist": hist}
                clean = {name: variant["clean"] for name, variant in variants.items()}
                copied = {name: variant["copy"] for name, variant in variants.items()}
                arms = {"clean": clean, "within_copy": copied}
                record = {"index": index, "period": period, **variants}
                try:
                    order, donor_start, attempts, decks, minima = graph_copies(
                        index, clean, {"clock": clock["charts"]}, NAMESPACE,
                    )
                except CopyLayoutCap:
                    capped.append((period, index))
                    print("UNKNOWN graph layout", period, index, flush=True)
                else:
                    record.update({
                        "order": order, "start": donor_start, "attempts": attempts,
                        "minimum_edges": minima, "copies": decks,
                        "five_zero_subsets": five_body_geometry(order, donor_start),
                    })
                    arms.update({name: decks[name] for name in ("hub_8", "cycle_7", "cycle_8")})
                dump_row(handle, record)
                for arm, variants in arms.items():
                    for kind, packet in variants.items():
                        hits = edge_counts(packet)
                        scores = {
                            method: list(map(min, zip(*subset_profiles(hits, edge_sets, exposures))))
                            for method, edge_sets, exposures in GEOMETRY
                        }
                        results = decide(scores, reference)
                        dump_row(output, {
                            "period": period, "index": index, "kind": kind, "arm": arm, "outputs": results,
                        })
                        key = f"{period}/{kind}/{arm}"
                        group = summary.setdefault(key, {method: Counter() for method in results})
                        pair = paired.setdefault(key, Counter())
                        calls = []
                        for method, result in results.items():
                            call = result["call"]
                            calls.append(call)
                            group[method][str(call) if call is not None else result["decision"]] += 1
                        pair["same" if calls[0] == calls[1] else f"{calls[0]}->{calls[1]}"] += 1
    write_json(RESULTS / "four.json", {
        "seconds": time.perf_counter() - start, "summary": summary, "paired": paired,
        "capped_graph_layouts": capped,
        "calibration_sha256": sha256(RESULTS / "four_calibration.json"),
        "bulk_sha256": {"held_out": sha256(source_path), "case_decisions": sha256(outputs_path)},
    })


if __name__ == "__main__":
    main()
