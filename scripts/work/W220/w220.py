"""Run the frozen W220 controls and the four-map bounded Eye test."""

import argparse
from collections import Counter
import json
from time import monotonic

from inputs import (GENERATED, IDS, PLANT_SEED, RESULTS, TINY_SEED, Packet,
                    f83_packets, input_csv, input_json, tiny_packets)
from repair import Budget, Native, repair_search
from certificates import (exhaustive_coverage, mask_for, omission_menu, tiny_oracle,
                    validate_chart, verify_tree)


def save(name, value):
    path = RESULTS / (name + ".json")
    payload = (json.dumps(value, separators=(",", ":"), sort_keys=True) + "\n").encode()
    assert len(payload) < 1024**2
    path.write_bytes(payload)


def serialize(data):
    return {"proofs": data["proofs"],
            "nodes": [{"omitted": k, **v} for k, v in sorted(data["nodes"].items())]}


def tiny_controls(native, budget):
    results = []
    for index, packet in enumerate(tiny_packets()):
        oracle = tiny_oracle(packet, 3)
        decision = repair_search(packet, 3, budget, native)
        verify_tree(packet, decision, 3, native)
        counts, wins = exhaustive_coverage(packet, decision, 3, budget.check)
        expected = set()
        for subset in omission_menu(len(packet.types), 3):
            key = mask_for(subset)
            chart = next((w for missing, w in oracle.items() if missing & key == missing), None)
            if chart is not None:
                validate_chart(packet, subset, chart)
                expected.add(subset)
        assert not any(row["unknown"] for row in counts)
        assert set(wins) == expected
        results.append({
            "index": index, "types": len(packet.types), "counts": counts,
            "nodes": len(decision["nodes"]), "proofs": dict(Counter(
                proof["kind"] for proof in decision["proofs"])),
            "full_calls": sum("native" in node for node in decision["nodes"].values()) +
            sum("native" in proof for proof in decision["proofs"]),
        })
    return results


def f83_controls(native, budget):
    results = []
    for clean, corrupt, supplied, injected, record in f83_packets():
        cuts = tuple(sorted(corrupt.by_arrow[arrow] for arrow in injected))
        for cut in cuts:
            assert len(corrupt.offsets[cut]) == record["multiplicity"]
        truth = validate_chart(clean, (), supplied)
        after = validate_chart(corrupt, cuts, supplied)
        slopes = tuple(supplied["params"][i][0] for i in IDS)
        native_truth, native_witness = native.solve(clean, set(range(len(clean.types))),
                                                  slopes=(slopes,))
        assert native_truth["status"] in ("U", "S")
        rhs = record["types_injected"] - 1
        decision = repair_search(corrupt, rhs, budget, native)
        verify_tree(corrupt, decision, rhs, native)
        counts, wins = exhaustive_coverage(corrupt, decision, rhs, budget.check)
        if wins:
            minimum = min(map(len, wins))
            if any(row["unknown"] for row in counts[:minimum]):
                minimum = None
        else:
            minimum = None if any(row["unknown"] for row in counts) else len(cuts)
        results.append({**record, "truth_replayed": truth, "repair_replayed": after,
                        "injections": sorted(injected), "minimum": minimum, "statuses": counts,
                        "proofs": decision["proofs"], "arrow_types": corrupt.types,
                        "injection_indices": cuts, "native_control": native_truth,
                        "supplied_chart": supplied, "solver_chart": native_witness,
                        "evidence": serialize(decision)})
        print("F83 plant", record["index"], "minimum", minimum, "target", len(cuts), flush=True)
    return results


def eyes(native, budget):
    json_rows, json_hash = input_json()
    csv_rows, csv_hash = input_csv()
    assert csv_rows == json_rows
    packet = Packet(83, json_rows)
    independent = Packet(83, csv_rows)
    assert (packet.types == independent.types and packet.offsets == independent.offsets
            and packet.boundary == independent.boundary)
    decision = repair_search(packet, 3, budget, native)
    verify_tree(independent, decision, 3, native)
    counts, wins = exhaustive_coverage(independent, decision, 3, budget.check)
    minimum = min(map(len, wins), default=None)
    exact_minimum = minimum if minimum is not None and not any(
        c["unknown"] for c in counts[:minimum]) else None
    winners = [choice for choice in wins if len(choice) == minimum]
    return {"input_hashes": {"json": json_hash, "csv": csv_hash}, "registered_rows": json_rows,
            "arrow_types": packet.types, "occurrences": packet.offsets,
            "boundary": sorted(packet.boundary), "counts": counts, "minimum": exact_minimum,
            "best_witness_bound": minimum, "winners": winners,
            "boundary_only": [win for win in winners if set(win) <= packet.boundary],
            **serialize(decision)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=float, default=1900)
    args = parser.parse_args()
    assert 0 < args.cpu <= 2700
    budget = Budget(args.cpu)
    start = monotonic()
    native = Native(budget)
    tiny = tiny_controls(native, budget)
    save("tiny", {"seed": TINY_SEED, "time_cpu_seconds": budget.used, "packets": tiny})
    print("F5 packets", len(tiny), "CPU seconds", round(budget.used, 3), flush=True)
    began = budget.used
    plants = f83_controls(native, budget)
    save("plants", {"seed": PLANT_SEED, "time_cpu_seconds": budget.used - began,
                    "packets": plants})
    began = budget.used
    eye = eyes(native, budget)
    eye["time_cpu_seconds"] = budget.used - began
    eye["run_cpu_seconds"] = budget.used
    eye["run_wall_seconds"] = monotonic() - start
    save("eyes", eye)
    print("Eyes", eye["counts"], "CPU seconds overall", round(budget.used, 3), flush=True)


if __name__ == "__main__":
    main()
