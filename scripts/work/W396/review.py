"""Check every reported synthetic decision against its replay records."""

from collections import Counter
from itertools import chain
import json
from random import Random
import time

from engine import BULK, RESULTS, SOURCE, cpu, save, sha, utc
from packets import HOLD, control_check, fresh_packets, geometry_check, hex_digest, require
from physical import demand_inverse, emit, invert_physical, sites_used
from row_euler import proposal, validate


def expected_menu(target):
    return {(a, b, s) for a in range(36) for b in range(38) for s in range(6)
            if a + b + 10 - s == target}


def positive(wire, result, cap):
    witness = result["witness"]
    cycles = witness["cycle_orders"]
    tape = invert_physical(wire, cycles, "clock", HOLD)
    width = sites_used(tape, cycles)
    require(list(width) == witness["sites_by_cycle"] and sum(width) == witness["total"] <= cap,
            "Witness support differs on closeout")
    require(hex_digest(tape) == witness["selector_sha256"] and emit(tape, cycles, "clock", HOLD) == wire,
            "Witness did not re-emit its full synthetic wire")
    return sum(len(row) for panel in wire for row in panel)


def audit_decision(wire, receipt, cap):
    result = receipt[str(cap)]
    checked = Counter()
    if result["status"] == "FEASIBLE":
        checked["replayed_witnesses"] = 1
        checked["replayed_events"] = positive(wire, result, cap)
    if "rows" not in result:
        return checked
    rows = result["rows"]
    present = {tuple(row["split"]) for row in rows}
    complete = expected_menu(cap)
    require(result["menu_size"] == len(complete) and len(rows) == len(present) and present <= complete,
            "Split menu count or coverage differs")
    if result["status"] == "EXCLUDED":
        require(present == complete and all(row["status"] == "EXCLUDED" for row in rows),
                "An exclusion has an open split")
    inverse, _, bad = demand_inverse(wire, "clock", HOLD, 83)
    require(not bad and all(inverse.values()), "Missing physical origin or hold conflict")
    parity = Counter(tuple(sorted({t % 2 for t in visits})) for visits in inverse.values())
    zero = {tuple(map(int, key.split("/"))) for key, row in receipt["catalogs"].items()
            if row.get("replay_status") == 0 and row["replay_counts"]["banks"] == 0}
    for row in rows:
        a, b, s = row["split"]
        if row["status"] != "EXCLUDED":
            checked[f"{row['status'].lower()}_splits"] += 1
            continue
        reason = row.get("reason", "joint")
        checked[f"{reason.replace(' ', '_')}_excluded_splits"] += 1
        if reason == "short parity":
            require(s > min(parity[(0,)], parity[(1,)]), "Uncertified short-cycle exclusion")
        elif reason == "marginal":
            require(a <= 0 or b <= 0 or any((p == 35 and a <= w) or (p == 37 and b <= w)
                                            for p, w in zero), "Uncertified marginal exclusion")
        else:
            stats = row["replay_counts"]
            require(row["replay_status"] == 0 and stats == row["search_counts"] and
                    stats["full_bank_pairs"] + stats["union_bank_pairs"] ==
                    stats["left_banks"] * stats["right_banks"] and
                    stats["full_group_pairs"] + stats["union_group_pairs"] ==
                    stats["left_groups"] * stats["right_groups"], "Joint proof coverage differs")
    return checked


def main():
    t0, wall, start = cpu(), time.monotonic(), utc()
    path = BULK / "geometry.json"
    geometry = json.loads(path.read_bytes())
    fresh = json.loads((RESULTS / "fresh.json").read_bytes())
    local = json.loads((RESULTS / "row_euler.json").read_bytes())
    archived = json.loads((RESULTS / "archive.json").read_bytes())
    require(archived["geometry_sha256"] == fresh["geometry_sha256"] == sha(path), "Geometry pin differs")
    require(archived["lower_bound_replayed"] and len(archived["witnesses"]) == 4,
            "Archived exact-60 replay is incomplete")
    for filename, pin in fresh["source_sha256"].items():
        require(sha(SOURCE / filename) == pin, f"Frozen runtime source differs at {filename}")
    parent_wires = {}
    counts = Counter()
    distances = {"euler": [], "row": [], "row_euler": []}
    packets = fresh_packets(geometry)
    for packet in packets:
        arm, ticket = packet["arm"], packet["ticket"]
        receipt = fresh["rows"][f"{arm}_{ticket}"]
        require(packet["attempts"] == receipt["attempts"], "Proposal replay count changed")
        wire = packet.get("wire")
        if wire is None:
            continue
        require(hex_digest(wire) == receipt["wire_sha256"], "Frozen packet does not replay")
        if arm == "plant":
            geometry_check(wire, geometry)
            parent_wires[ticket] = wire
            counts.update(audit_decision(wire, receipt, 59))
        else:
            parent = parent_wires[ticket]
            control_check(parent, wire, arm, geometry)
            distances[arm].append(sum(a != b for a, b in zip(chain.from_iterable(chain.from_iterable(parent)),
                                                              chain.from_iterable(chain.from_iterable(wire)),
                                                              strict=True)))
        counts.update(audit_decision(wire, receipt, 60))
    for row in local["rows"]:
        if "wire_sha256" not in row:
            continue
        parent = parent_wires[row["ticket"]]
        rng = Random(row["seed"])
        for attempt in range(1, row["attempts"] + 1):
            wire = proposal(parent, rng)
            if wire != parent:
                break
        require(attempt == row["attempts"] and hex_digest(wire) == row["wire_sha256"],
                "Local Euler ticket does not replay")
        changed, changed_rows = validate(parent, wire, geometry)
        require((changed, changed_rows) == (row["changed_positions"], row["changed_rows"]),
                "Local Euler edits differ on closeout")
        distances["row_euler"].append(changed)
        counts.update(audit_decision(wire, row, 60))
    save(RESULTS / "audit.json", {
        "start_utc": start, "end_utc": utc(), "wall_seconds": time.monotonic() - wall,
        "cpu_seconds": cpu() - t0, "coverage": counts, "controls_changed_positions": distances,
    })
    print(dict(counts), flush=True)


if __name__ == "__main__":
    main()
