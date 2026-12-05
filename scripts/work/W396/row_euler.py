"""A closer matched null preserving each row's transitions and counts."""

from collections import Counter, defaultdict
import json
from random import Random
import sys
import time

from engine import BULK, RESULTS, SOURCE, Budget, Decision, Native, cpu, demands, save, sha, utc
from packets import HOLD, PROPOSALS, geometry_check, hex_digest, require, verify_witness
from physical import invert_physical, sites_used

BASE = 3962026120800


def edges(previous, row):
    return Counter(zip((previous, *row), row))


def euler(previous, original, rng):
    outgoing = defaultdict(list)
    for first, second in zip((previous, *original), original):
        outgoing[first].append(second)
    for label in sorted(outgoing):
        rng.shuffle(outgoing[label])
    path, stack = [], [previous]
    while stack:
        last = stack[-1]
        if outgoing[last]:
            stack.append(outgoing[last].pop())
        else:
            path.append(stack.pop())
    row = tuple(reversed(path[:-1]))
    require(len(row) == len(original), "Row Euler trail lost a token")
    return row


def proposal(parent, rng):
    wire = []
    for panel in parent:
        rows = [tuple(panel[0])]
        for original in panel[1:]:
            rows.append(euler(rows[-1][-1], original, rng))
        wire.append(tuple(rows))
    return tuple(wire)


def validate(parent, wire, geometry):
    geometry_check(wire, geometry)
    distances = []
    for original, altered in zip(parent, wire, strict=True):
        require(tuple(original[0]) == altered[0], "Row Euler altered the opening")
        previous = altered[0][-1]
        for before, after in zip(original[1:], altered[1:], strict=True):
            require(before[-1] == after[-1] and Counter(before) == Counter(after)
                    and edges(previous, before) == edges(previous, after),
                    "A stricter row-Euler match failed replay")
            distances.append(sum(a != b for a, b in zip(before, after, strict=True)))
            previous = before[-1]
    return sum(distances), sum(value > 0 for value in distances)


def prior_spend(reserve_primary, earlier):
    prior = {name: json.loads((RESULTS / f"{name}.json").read_bytes())
             for name in ("archive", "fresh", "qualification", "overcapacity")}
    primary = prior["fresh"]
    if reserve_primary:
        primary = dict(cpu_seconds=primary["budgets_fresh"])
    actual = (prior["archive"], primary, prior["qualification"], prior["overcapacity"], earlier)
    spend = {mode: sum(value["cpu_seconds"][mode] for value in actual)
             for mode in ("search", "replay")}
    # The margins cover native compilation outside qualification, startup, checkpointing,
    # and end-of-call accounting outside the bounded native functions.
    return spend, Budget(max(0, 2700 - spend["search"] - 20), max(0, 900 - spend["replay"] - 20))


def main(mode):
    t0, wall, started = cpu(), time.monotonic(), utc()
    previous_path = RESULTS / "row_euler.json"
    earlier = (json.loads(previous_path.read_bytes()) if mode == "continue" else
               dict(cpu_seconds={"search": 0.0, "replay": 0.0}, aggregate_cpu_seconds=0.0, rows=[]))
    spent, budget = prior_spend(mode == "reserved", earlier)
    resumed = {row["ticket"]: row for row in earlier["rows"]}
    source_packets = BULK / "frozen_packets.json"
    fresh = json.loads((RESULTS / "fresh.json").read_bytes())
    require(sha(source_packets) == fresh["packet_sha256"], "Frozen parents changed")
    parents = [packet for packet in json.loads(source_packets.read_bytes()) if packet["arm"] == "plant"]
    native = Native(BULK / "w396.dylib")
    geometry = json.loads((BULK / "geometry.json").read_bytes())
    rows = []
    candidates = []

    def checkpoint():
        rates = Counter(row.get("60", {}).get("status", "NOT_RUN") for row in rows)
        rates["NOT_RUN"] += 8 - sum(rates.values())
        save(RESULTS / "row_euler.json", {
            "start_utc": earlier.get("start_utc", started), "last_utc": utc(),
            "wall_seconds": earlier.get("wall_seconds", 0.0) + time.monotonic() - wall, "phase": mode,
            "parent_packet_sha256": fresh["packet_sha256"], "source_sha256": sha(SOURCE / "row_euler.py"),
            "previous_cpu_seconds": spent, "cpu_limits": budget.maximum,
            "cpu_seconds": {name: used + earlier["cpu_seconds"][name] for name, used in budget.spent.items()},
            "aggregate_cpu_seconds": cpu() - t0 + earlier["aggregate_cpu_seconds"],
            "counts": rates, "rows": rows,
        })

    for parent in parents:
        ticket = parent["ticket"]
        row = resumed.get(ticket, dict(ticket=ticket, seed=BASE + ticket, attempts=0))
        rows.append(row)
        if "wire" not in parent:
            row["60"] = {"status": "UNKNOWN", "reason": "frozen parent unavailable"}
            continue
        original = tuple(tuple(tuple(word) for word in panel) for panel in parent["wire"])
        rng = Random(row["seed"])
        start = cpu()
        for attempt in range(1, PROPOSALS + 1):
            row["attempts"] = attempt
            wire = proposal(original, rng)
            if wire != original:
                break
        budget.spent["search"] += cpu() - start
        if wire == original:
            row["60"] = {"status": "UNKNOWN", "reason": "proposal cap"}
            continue
        start = cpu()
        changed, changed_rows = validate(original, wire, geometry)
        if "wire_sha256" in row:
            require(row["wire_sha256"] == hex_digest(wire), "Continued control changed")
        if row.get("60", {}).get("status") in ("FEASIBLE", "EXCLUDED"):
            budget.spent["replay"] += cpu() - start
            continue
        row.update(changed_positions=changed, changed_rows=changed_rows, wire_sha256=hex_digest(wire))
        cycles = parent["cycles"]
        tape = invert_physical(wire, cycles, "clock", HOLD)
        support = sum(sites_used(tape, cycles))
        row["parent_placement_sites"] = support
        if support <= 60:
            _, _, traces = demands(wire)
            witness = verify_witness(wire, traces, cycles, "clock", HOLD, 60)
            require(witness["total"] == support, "Parent placement replay differs")
            row["60"] = dict(status="FEASIBLE", method="replayed parent placement", witness=witness)
        else:
            candidates.append((row, wire))
        budget.spent["replay"] += cpu() - start
    checkpoint()
    print(f"row-Euler generated {len(rows)} tickets, needs exact search on {len(candidates)}", flush=True)

    outstanding = []
    for row, wire in candidates:
        start = cpu()
        model = Decision(native, budget, BULK / f"row_euler_{row['ticket']}", wire)
        budget.spent["replay"] += cpu() - start
        row["eligible_single_short_cycles"] = model.singles
        model.catalogs.update(row.get("catalogs", {}))
        for earlier_split in row.get("60", {}).get("rows", []):
            key = "/".join(map(str, earlier_split["split"]))
            model.joins[key] = {name: value for name, value in earlier_split.items() if name != "split"}
        budget.allocate(100, 27)
        row["60"] = model.decide(60)
        row["catalogs"] = model.catalogs
        if row["60"]["status"] == "UNKNOWN":
            outstanding.append((row, model))
        checkpoint()
        print(f"row-Euler {row['ticket']}: {row['60']['status']} ({budget.spent})", flush=True)
    for row, model in outstanding:
        if budget.spent["search"] >= budget.maximum["search"] - 0.1:
            break
        budget.allocate(*budget.maximum.values())
        row["initial_status"] = row["60"]["status"]
        row["60"] = model.decide(60)
        checkpoint()
        print(f"continued row-Euler {row['ticket']}: {row['60']['status']} ({budget.spent})", flush=True)
    checkpoint()


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    require(mode in ("reserved", "continue", "full"), "Unknown follow-up phase")
    main(mode)
