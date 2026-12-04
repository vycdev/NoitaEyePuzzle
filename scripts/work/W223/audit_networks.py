"""Verify exactly which copy links survive and replay the two period calls."""

import time
from collections import Counter
from itertools import combinations

from audit import (
    GENERATED, LENGTHS, RESULTS, check_sample, read_json, read_lines, reconstruct_runes,
)
from audit_comb import check_decision, direct_likelihood
from audit_histogram import check_histogram
from audit_origins import cross_geometry, literal_edges
from audit_robust import all_and_deleted, independent_profiles_from_counts, project
from run import write_json


def verify_graphs(row):
    order, start = row["order"], row["start"]
    assert sorted(order) == list(range(9)) and 1 <= row["attempts"] <= 4096
    assert 0 <= start <= min(LENGTHS) - 62
    clean = {kind: row[kind]["clean"] for kind in ("clock", "stationary", "hist")}
    columns = row["clock"]["charts"]
    counts = {}
    for arm, realized in row["copies"].items():
        topology, number = arm.split("_")
        n = int(number)
        assert n in (3, 5, 7, 8)
        receivers = order[1:n + 1]
        predecessor = {receiver: receivers[position - 1] for position, receiver in enumerate(receivers)}
        if topology == "hub":
            predecessor = dict.fromkeys(receivers, order[0])
        elif topology != "cycle":
            raise AssertionError(f"Unknown topology: {topology}")

        per_mask = [
            sum(not ({receiver, donor} & set(removed)) for receiver, donor in predecessor.items())
            for removed in combinations(range(9), 2)
        ]
        minimum = min(per_mask)
        assert minimum == row["minimum_edges"][arm]
        assert minimum == (max(0, n - 4) if topology == "cycle" else 0)
        counts[arm] = minimum
        receiving = start + 34
        for kind, packet in realized.items():
            assert tuple(map(len, packet)) == LENGTHS
            for cell, body in enumerate(packet):
                original = clean[kind][cell]
                donor = predecessor.get(cell)
                if donor is None:
                    assert body == original
                else:
                    assert body[:receiving] == original[:receiving]
                    assert body[receiving + 28:] == original[receiving + 28:]
                    expected = clean[kind][donor][start:start + 28]
                    if kind == "clock":
                        expected = [
                            columns[(receiving + offset) % len(columns)][
                                columns[(start + offset) % len(columns)].index(label)
                            ]
                            for offset, label in enumerate(expected)
                        ]
                    assert body[receiving:receiving + 28] == expected
                assert all(a != b for a, b in zip(body, body[1:]))
    assert len(counts) == 8
    return clean, counts


def main():
    start = time.perf_counter()
    runes = reconstruct_runes()
    geometry = cross_geometry()
    full_exposure = list(map(sum, zip(*geometry)))
    subset_exposure = all_and_deleted([project(edge) for edge in geometry])
    cross = read_json(RESULTS / "comb_calibration.json")["references"]
    robust = read_json(RESULTS / "robust_calibration.json")["references"]
    case_rows = {(row["period"], row["index"], row["kind"], row["layout"]): row
                 for row in read_lines(RESULTS / "network_cases.jsonl")}
    counts, decisions = {}, 0
    for row in read_lines(GENERATED / "network_held_out.jsonl"):
        check_sample(runes, row["clock"])
        check_sample(runes, row["stationary"])
        check_histogram({"plant": row["clock"], "null": row["hist"]})
        clean, geometry_minima = verify_graphs(row)
        for layout, variant in {"clean": clean, **row["copies"]}.items():
            for kind, packet in variant.items():
                period = row["period"]
                result = case_rows.pop((period, row["index"], kind, layout))
                assert result["minimum_direct_edges"] == geometry_minima.get(layout, 0)
                edge_counts = literal_edges(packet)
                full_hits = list(map(sum, zip(*edge_counts)))
                profiles = independent_profiles_from_counts(edge_counts, subset_exposure)
                methods = (
                    ("cross", direct_likelihood(full_hits, full_exposure), cross),
                    ("robust_cross", list(map(min, zip(*profiles))), robust),
                )
                group = counts.setdefault(f"{period}/{kind}/{layout}", {name: Counter() for name, _, _ in methods})
                for name, scores, reference in methods:
                    outcome = result["outputs"][name]
                    check_decision(scores, outcome, reference, name)
                    key = str(outcome["call"]) if outcome["call"] is not None else outcome["decision"]
                    group[name][key] += 1
                    decisions += 1
    assert not case_rows
    assert counts == read_json(RESULTS / "network.json")["summary"]
    write_json(RESULTS / "network_audit.json", {
        "seconds": time.perf_counter() - start, "decisions_replayed": decisions,
        "independent_geometry_minima": 48 * 8,
    })


if __name__ == "__main__":
    main()
