"""Replay W375's pinned 60-site certificate and six joined exclusions."""

import json
from math import comb
import time

from engine import BULK, ROOT, RESULTS, Budget, Decision, Native, cpu, save, sha, utc
from packets import HOLD, emit, hex_digest, read_eye_geometry_and_archive, require, verify_witness
from physical import coordinate_replay, selector_tape
from independent import size_of_matching

ARCHIVE_PINS = {
    "decision": "c2e49fca62c136cc9b514c9d3534b669e995b71e1ec0f4cecfb504308bdf275b",
    "optimum_splits": "e8486aa55066a64e2438a16bec428be9aa985c71f9198480bffbacc8a303b37f",
    "cardinality": "aff69c70ceaa1b2adda679a2304ca8b7b3264597036e183e6f80e244f368753a",
    "complement": "504899f26a73a380d68afb5bfefbc947e7ef11ffbe82b23af33cdc649f32602b",
}


def archive_receipts():
    out = {}
    for name, pin in ARCHIVE_PINS.items():
        path = ROOT / "results/work/W375" / f"{name}.json"
        require(sha(path) == pin, f"Archived {name} pin differs")
        out[name] = json.loads(path.read_bytes())
    for filename, pin in out["decision"]["source_pins"].items():
        require(sha(ROOT / filename) == pin, f"Archived source pin differs at {filename}")
    return out


def archived_counts(replay, archive, budget):
    checks = {}
    def histogram(values):
        return {str(i): count for i, count in enumerate(values) if count}

    for name, call in (("complement", replay.native.complement), ("cardinality", replay.native.cardinality)):
        checks[name] = []
        for original in archive[name]["rows"]:
            if original["status"] != "checked":
                continue
            caps = original["caps"]
            paths = tuple(replay.bank(p, a) for p, a in zip((35, 37), caps, strict=True))
            args = (paths,) if name == "complement" else (replay.cross, paths)
            result, used = budget.invoke("replay", call, *args)
            row = {"caps": caps, "replay_cpu_seconds": used, "status": "UNKNOWN"}
            if result is not None and result[0] == 0:
                if name == "complement":
                    _, hist, banks, totals = result
                    require(histogram(hist) == original["group_histogram"], "Archived flat union sum changed")
                    require(sum(banks[72:]) == original["bank_pairs_above_cut"], "Archived union cutoff changed")
                    require(totals[:2] == original["group_counts"], "Archived group widths changed")
                    row.update(maximum_union=original["maximum_union"], groups=sum(hist))
                else:
                    _, hist, counts = result
                    require(histogram(hist) == original["exact_cardinality_histogram"],
                            "Archived origin cardinality changed")
                    sample = [{label for label, residues in replay.cross.items()
                               if all(mask & (1 << ((tick + origin) % period)) for tick in residues)}
                              for period, mask in zip((35, 37), counts[5:7], strict=True)
                              for origin in range(period)]
                    maximum = budget.measure("replay", size_of_matching, sample, sorted(replay.cross))
                    require(maximum == original["maximum_matched_origins"], "Sparse match differs")
                    row.update(maximum_matched_origins=maximum, bank_pairs=sum(hist))
                row["status"] = "CHECKED"
            checks[name].append(row)
    return checks


def main():
    start, wall, t0 = utc(), time.monotonic(), cpu()
    budget = Budget(600, 300)
    budget.allocate(600, 300)
    archive = archive_receipts()
    past = archive["decision"]
    require(past["status"] == "EXACT" and past["floor"] == past["upper"] == 60,
            "Wrong archive for exact clock-reset threshold")
    native = Native.compile()
    geometry, wire, cross, coordinates = read_eye_geometry_and_archive()
    save(BULK / "geometry.json", geometry)
    replay = Decision(native, budget, BULK / "archive", wire, cross)
    budget.spent["search"] += cpu() - t0
    require(replay.singles == 0 and all(any(t % 2 for t in r) for r in replay.ticks.values()),
            "Archived short-cycle floor differs")
    require(hex_digest({label: sorted(uses) for label, uses in replay.ticks.items()}) == past["demands_sha256"],
            "Archived clock demands differ")
    witness = []
    require(archive["optimum_splits"]["witnesses"][0]["cycle_orders"] == past["incumbents"][-1]["cycle_orders"],
            "The two archives pin different primary witnesses")
    for original in archive["optimum_splits"]["witnesses"]:
        cycles = original["cycle_orders"]
        checked = budget.measure("replay", verify_witness, wire, replay.traces, cycles, "clock", HOLD, 60)
        for field in ("total", "events", "selector_sha256"):
            require(checked[field] == original[field], f"Archived witness {field} differs")
        require(list(checked["sites_by_cycle"]) == original["sites_by_cycle"], "Archived site usage changed")
        tape = selector_tape(cycles, replay.traces)
        budget.measure("replay", coordinate_replay, coordinates, emit(tape, cycles, "clock", HOLD))
        witness.append({key: value for key, value in checked.items() if key != "cycle_orders"})

    required = [(35, 22), (37, 23)]
    closed = []
    secondary = {}
    def checkpoint():
        save(RESULTS / "archive.json", {
            "start_utc": start, "last_utc": utc(), "wall_seconds": time.monotonic() - wall,
            "archive_pins": ARCHIVE_PINS, "demands_sha256": past["demands_sha256"],
            "geometry_sha256": sha(BULK / "geometry.json"), "witnesses": witness,
            "lower_bound_replayed": len(closed) == 6, "splits": closed, "catalogs": replay.catalogs,
            "secondary": secondary, "cpu_seconds": dict(budget.spent), "aggregate_cpu_seconds": cpu() - t0,
        })

    for p, cap in required:
        detail = replay.catalog(p, cap)
        if detail.get("replay_status") != 0:
            checkpoint()
            return
        require(detail["replay_counts"]["banks"] == 0, "Archived marginal floor did not replay")
    require(set(map(tuple, past["complete_splits"])) == {(23, 24), (23, 25), (24, 24),
                                                           (23, 26), (24, 25), (25, 24)},
            "Archived sub-60 split menu changed")
    for a, b in sorted(past["complete_splits"], key=lambda widths: (sum(widths), widths[0])):
        row = replay.split((a, b), 0)
        if row["status"] != "EXCLUDED":
            checkpoint()
            return
        recorded = past["joint_results"][f"{a}/{b}"]
        require(row["replay_counts"] == recorded["replay_counts"], "Archived grouped exclusion differs")
        closed.append(dict(caps=[a, b], **row))
        checkpoint()
        print(f"archive {a}/{b}: {row['status']}", flush=True)
    for key, detail in replay.catalogs.items():
        recorded = past["catalog_results"][key]
        for field in ("bank_sha256", "proof_sha256", "proof_bytes", "producer_counts", "replay_counts"):
            require(detail[field] == recorded[field], f"Archived catalog replay differs at {key}/{field}")
    secondary.update(archived_counts(replay, archive, budget))
    checkpoint()
    print(f"archive closed: {budget.spent}", flush=True)


if __name__ == "__main__":
    main()
