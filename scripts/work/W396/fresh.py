"""Run the frozen W396 plant and paired control decisions."""

from collections import Counter
import json
import sys
import time

from engine import BULK, RESULTS, SOURCE, Budget, Decision, Native, cpu, demands, save, sha, utc
from packets import HOLD, fresh_packets, hex_digest, require, verify_witness


def plant_record(packet, budget):
    start = cpu()
    wire = packet["wire"]
    _, _, traces = demands(wire)
    witness = verify_witness(wire, traces, packet["cycles"], "clock", HOLD, packet["planted_sites"])
    require(witness["selector_sha256"] == packet["planted_tape_sha256"] and
            witness["total"] == packet["planted_sites"] and witness["events"] == 1018 and
            witness["sites_by_cycle"] == (2,) * 5 + packet["planted_widths"], "Plant replay differs")
    budget.spent["replay"] += cpu() - start
    return witness


def fresh(native):
    start, t0, wall = utc(), cpu(), time.monotonic()
    budget = Budget(2100, 580)  # The remaining 20 replay seconds cover toy qualification.
    geometry_path = BULK / "geometry.json"
    geometry = json.loads(geometry_path.read_bytes())
    packets = fresh_packets(geometry)
    save(BULK / "frozen_packets.json", packets)
    budget.spent["search"] += cpu() - t0
    rows = {}
    diagnostics = []
    controls = []
    source_hashes = {path.name: sha(path) for path in sorted(SOURCE.glob("*.py"))}
    common = {
        "start_utc": start, "geometry": geometry, "geometry_sha256": sha(geometry_path),
        "packet_sha256": sha(BULK / "frozen_packets.json"), "source_sha256": source_hashes,
        "python": sys.version.split()[0], "per_ticket_proposal_cap": 256,
        "budgets_initial": {"control": [100, 27], "plant_diagnostic": [100, 30]},
        "budgets_fresh": dict(budget.maximum),
    }

    def checkpoint():
        rates = {}
        for arm in ("plant", "euler", "row"):
            rate = Counter(row.get("60", {}).get("status", "NOT_RUN")
                           for row in rows.values() if row["arm"] == arm)
            rate["NOT_RUN"] += 8 - sum(rate.values())
            rates[arm] = dict(rate)
        enough_plants = rates["plant"].get("FEASIBLE", 0) >= 7
        defeated = any(rates[arm].get("FEASIBLE", 0) > 1 for arm in ("euler", "row"))
        all_controls = all(sum(rates[arm].get(status, 0) for status in ("FEASIBLE", "EXCLUDED")) == 8
                           for arm in ("euler", "row"))
        values = dict(common, last_utc=utc(), wall_seconds=time.monotonic() - wall,
                      cpu_seconds=dict(budget.spent), aggregate_cpu_seconds=cpu() - t0,
                      counts=rates, rates_decided=all_controls, boundary_discriminative=enough_plants
                      and all_controls and not defeated, criterion_defeated_by_feasible=defeated, rows=rows)
        save(RESULTS / "fresh.json", values)

    for packet in packets:
        arm, ticket = packet["arm"], packet["ticket"]
        key = f"{arm}_{ticket}"
        row = {field: packet[field] for field in ("arm", "ticket", "attempts", "seed")}
        rows[key] = row
        if "wire" not in packet:
            row["60"] = {"status": "UNKNOWN", "reason": "generation capped or parent unavailable"}
            if arm == "plant":
                row["59"] = row["60"]
            continue
        row["wire_sha256"] = hex_digest(packet["wire"])
        if arm == "plant":
            witness = plant_record(packet, budget)
            row["60"] = dict(status="FEASIBLE", method="supplied physical plant", witness=witness)
            if ticket <= 4:
                row["59"] = row["60"]
            else:
                diagnostics.append((key, row, packet, 59, [100, 30]))
        else:
            controls.append((key, row, packet, 60, [100, 27]))
    checkpoint()
    print(f"fresh generated: {len(controls)} controls, {len(diagnostics)} 60-site diagnostic plants", flush=True)

    outstanding = []
    for key, row, packet, cap, limits in controls + diagnostics:
        start_case = cpu()
        model = Decision(native, budget, BULK / key, packet["wire"])
        budget.spent["replay"] += cpu() - start_case
        budget.allocate(*limits)
        row["eligible_single_short_cycles"] = model.singles
        row[str(cap)] = model.decide(cap)
        row["catalogs"] = model.catalogs
        if row[str(cap)]["status"] == "UNKNOWN":
            outstanding.append((key, row, model, cap))
        checkpoint()
        print(f"{key} <= {cap}: {row[str(cap)]['status']} ({budget.spent})", flush=True)

    for key, row, model, cap in outstanding:
        if budget.spent["search"] >= budget.maximum["search"] - 0.1:
            break
        budget.allocate(budget.maximum["search"], budget.maximum["replay"])
        row["initial_status"] = row[str(cap)]["status"]
        row[str(cap)] = model.decide(cap)
        checkpoint()
        print(f"continued {key} <= {cap}: {row[str(cap)]['status']} ({budget.spent})", flush=True)
    checkpoint()


if __name__ == "__main__":
    require((RESULTS / "qualification.json").is_file(), "Qualify the native decision first")
    fresh(Native(BULK / "w396.dylib"))
