"""Compare checked reset-law support intervals with W315's body-only floor."""

from collections import Counter
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from math import comb
from pathlib import Path
import struct
import sys
import time

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from allocation import Allocation, Capacity, SupportBank
from independent import controls, release_demands, replay_cap30, size_of_matching
from physical import (
    HOLD, LAWS, PARTITION, ROOT, coordinate_replay, demand_inverse, emit, hex_digest,
    invert_physical, pinned, read_eyes, require, verify_witness,
)

_driver_spec = spec_from_file_location("w348_driver", Path(__file__).resolve().parents[1] / "run.py")
_driver = module_from_spec(_driver_spec)
_driver_spec.loader.exec_module(_driver)
LIMIT, RESULTS, SCRATCH = _driver.LIMIT, _driver.RESULTS, _driver.SCRATCH
cpu, paired_demands, pins, utc, write = (_driver.cpu, _driver.paired_demands,
                                       _driver.pins, _driver.utc, _driver.write)

import native
from incumbent import Proposer

ARCHIVED_FLOOR = 57
UPPER_SECONDS = 90
CLOSEOUT_SECONDS = 20
SEEDS = {"full": 34820261206, "clock": 34820261207}


def plain_receipt(value):
    def scalar(item):
        if isinstance(item, np.generic):
            return item.item()
        raise TypeError(f"Unexpected receipt type: {type(item).__name__}")

    return json.loads(json.dumps(value, default=scalar, allow_nan=False))


class Compare:
    def __init__(self, law, wire, coordinates, traces, times, inverse, archived):
        self.law, self.wire, self.coordinates = law, wire, coordinates
        self.traces, self.times = traces, times
        self.capacity = Capacity(times, *PARTITION[-2:])
        self.models = {period: (native.Model(times, period), native.Model(inverse, period))
                       for period in PARTITION[-2:]}
        require(all(1 in residues for residues in self.capacity.parity),
                "A short cycle could use fewer than two sites")
        self.native = native.Native()
        self.floors = {}
        self.banks, self.joins, self.exclusions = {}, {}, {}
        self.visits = Counter()
        self.improvements = []
        self.floor = 31
        self.seal(archived, "archived_cycle_order", 0)

    def seal(self, cycles, origin, step):
        receipt = verify_witness(self.wire, self.traces, cycles, self.law, HOLD, sum(PARTITION))
        require(tuple(map(len, cycles)) == PARTITION, "Wrong witness partition")
        coordinate_replay(self.coordinates, emit(invert_physical(self.wire, cycles, self.law, HOLD),
                                                 cycles, self.law, HOLD))
        if self.improvements and receipt["total"] >= self.improvements[-1]["total"]:
            return
        require(receipt["total"] >= self.floor, "Upper witness is below a checked floor")
        self.improvements.append(dict(receipt, source=origin, step=step))
        print(f"{self.law} verified upper {receipt['total']} at {receipt['sites_by_cycle']}", flush=True)

    def upper(self):
        return self.improvements[-1]["total"]

    def rank_floors(self):
        for period in PARTITION[-2:]:
            self.floors[period] = next(
                cap for cap in range(period + 1) if self.capacity.anchored(period, cap)[0]
            )
        return tuple(self.floors.values())

    def propose(self, limit):
        proposer = Proposer(self.times, PARTITION, SEEDS[self.law])

        def verify(order, trial):
            spare = sorted(set(self.times) - set(order))
            cycles = [spare[i:i + 2] for i in range(0, 10, 2)] + [order[:35], order[35:]]
            self.seal(cycles, "hungarian_proposal", trial)

        return proposer.search(limit, self.improvements[-1]["cycle_orders"],
                               tuple(self.floors.values()), verify)

    def open_splits(self):
        while self.floor < min(ARCHIVED_FLOOR, self.upper()):
            active = []
            for a in range(self.floors[35], min(35, self.floor - 10 - self.floors[37]) + 1):
                b = self.floor - 10 - a
                if b > 37:
                    continue
                caps = (a, b)
                if caps not in self.exclusions:
                    accepted, rejected = self.capacity.screen([Allocation(a, b, 0, 0, 5)])
                    if not accepted:
                        _, tag, evidence = rejected[0]
                        self.exclusions[caps] = [tag, evidence]
                if caps not in self.exclusions:
                    active.append(caps)
            if active:
                return active
            self.floor += 1
            print(f"{self.law} checked floor {self.floor}", flush=True)
        return []

    def bank(self, period, cap):
        key = period, cap
        if key not in self.banks:
            viable, _ = self.capacity.anchored(period, cap)
            require(viable, "Ineligible marginal bank reached native census")
            self.banks[key] = SupportBank(native, *self.models[period], cap, viable)
        return self.banks[key]

    def search(self, deadline):
        step = 0
        active = self.open_splits()
        while active and time.process_time() + 0.1 < deadline:
            step += 1
            caps = min(active, key=lambda cap: (self.visits[cap], cap)) if step % 12 == 0 else active[0]
            self.visits[caps] += 1
            left, right = self.bank(35, caps[0]), self.bank(37, caps[1])
            seconds = min(6, deadline - time.process_time() - 0.07)
            if seconds < 0.1:
                break
            incomplete = [bank for bank in (left, right) if not bank.complete]
            if incomplete:
                chosen = min(incomplete, key=lambda bank: (bank.attempts, bank.primary.period))
                chosen.turn(self.native, seconds)
                if chosen.complete:
                    period = chosen.primary.period
                    if not chosen.supports:
                        self.floors[period] = max(self.floors[period], chosen.cap + 1)
                    print(f"{self.law} catalog {period}/{chosen.cap} closed with "
                          f"{len(chosen.supports)} candidates", flush=True)
            else:
                require(left.supports and right.supports, "Empty completed bank remained active")
                if caps not in self.joins:
                    self.joins[caps] = native.Join()
                join = self.joins[caps]
                order = join.advance(self.native, left, right, seconds)
                if order:
                    spare = sorted(set(self.times) - set(order))
                    cycles = [spare[i:i + 2] for i in range(0, 10, 2)] + [order[:35], order[35:]]
                    self.seal(cycles, "exact_disjoint_match", step)
                    require(self.upper() <= sum(caps) + 10, "Joined witness exceeds exact cap")
                elif join.complete:
                    self.exclusions[caps] = ["disjoint", join.counts]
                    print(f"{self.law} rejected split {caps} with {join.counts[0]} checked pairs", flush=True)
            active = self.open_splits()
        return active, step

    def export_banks(self):
        recipe = {}
        details = []
        for (period, cap), bank in sorted(self.banks.items()):
            full = bank.report()["complete"]
            original = bank.primary
            independent = self.models[period][1]
            covered, entries = 0, {}
            for row in bank.rows:
                total = comb(period - independent.bits[independent.order[row.rank]].bit_count(),
                             cap - independent.bits[independent.order[row.rank]].bit_count())
                require(row.menu == total == original.menu(row.rank, cap), "Menu cardinality changed")
                endpoint = 0
                for start, stop, count, candidates, pin in row.replay:
                    require(endpoint == start < stop <= total and 0 <= candidates <= count <= stop - start,
                            "Missing or inconsistent fragment")
                    require(len(pin) == 64, "Malformed proof fragment hash")
                    endpoint = stop
                require(endpoint == row.covered and (not full or endpoint == total),
                        "A complete catalog has an uncovered suffix")
                entries[row.rank] = row.replay
                covered += endpoint
            require(covered == bank.report()["covered"], "Covered support sum changed")
            recipe[f"{period}/{cap}"] = entries
            details.append(bank.report())
        return details, recipe


def regenerate_comparison(proof, bank, row, library, deadline):
    start, stop, records, candidates, digest = proof
    pathname = SCRATCH / "independent_depth.proof"
    output = SCRATCH / "independent_depth.supports"
    args = bank.independent.params(row.rank, bank.cap)
    stats = (native.U64 * 5)()
    code = library.make(*args, start, records, max(0.001, (deadline - time.process_time()) * 0.66),
                        stats, bytes(pathname))
    if code == -1 and stats[2] < records:
        return {"status": "UNKNOWN", "reason": "regeneration cap", "rank": row.rank,
                "period": bank.primary.period, "cap": bank.cap, "interval": [start, stop]}
    require(code in (0, -1) and list(stats[1:4]) == [stop - start, records, candidates]
            and sha256(pathname.read_bytes()).hexdigest() == digest, "Fragment failed exact reproduction")
    remaining = deadline - time.process_time()
    if remaining <= 0:
        return {"status": "UNKNOWN", "reason": "audit cap", "rank": row.rank,
                "period": bank.primary.period, "cap": bank.cap, "interval": [start, stop]}
    audited = (native.U64 * 3)()
    code = library.check(*args, start, int(stop == row.menu), remaining, audited, bytes(pathname), bytes(output))
    if code == -1:
        return {"status": "UNKNOWN", "reason": "audit cap", "rank": row.rank,
                "period": bank.primary.period, "cap": bank.cap, "interval": [start, stop]}
    require(code == 0 and list(audited) == [stop, records, candidates], "Fragment failed second audit")
    candidate = None
    if candidates:
        with output.open("rb") as stream:
            candidate = struct.unpack("<Q", stream.read(8))[0]
    return {"status": "VERIFIED", "period": bank.primary.period, "cap": bank.cap,
            "rank": row.rank, "interval": [start, stop], "records": records, "positive_masks": candidates,
            "sha256": digest, "first_candidate_mask": candidate}


def replay_fragments(comparison, budget):
    deadline = time.process_time() + budget
    queue = []
    for (period, cap), bank in comparison.banks.items():
        for row in bank.rows:
            for proof in row.replay:
                priority = 0 if proof[3] else 1 if bank.complete and not bank.supports else 2
                queue.append(((priority, period, cap, row.rank, proof[0]), bank, row, proof))
    selected, categories = [], set()
    for key, bank, row, proof in sorted(queue, key=lambda entry: entry[0]):
        if len(selected) == 4:
            break
        category = key[:3]
        if category not in categories:
            selected.append((bank, row, proof))
            categories.add(category)
    checks = []
    for position, (bank, row, proof) in enumerate(selected):
        seconds = (deadline - time.process_time()) / (len(selected) - position)
        if seconds < 0.1:
            break
        check = regenerate_comparison(proof, bank, row, comparison.native,
                                      time.process_time() + seconds)
        if check.get("first_candidate_mask") is not None:
            p = check["period"]
            _, indices = comparison.capacity.long_slots(p, (check["first_candidate_mask"], row.rank))
            labels = list(range(comparison.capacity.size))
            require(size_of_matching(indices, labels) == p, "Sparse replay rejected a positive marginal")
            check["sparse_matching_origins"] = p
        checks.append(check)
    return checks


def main(law):
    require(law in LAWS, "Unknown reset law")
    native.BULK = SCRATCH
    start = cpu()
    wall = time.monotonic()
    started = utc()
    qualification = json.loads((RESULTS / "qualification.json").read_text())
    require(pins() == qualification["sources"], "Base sources changed after qualification")
    base = json.loads((RESULTS / f"{law}.json").read_text())
    existing_charge = sum(base[key] for key in ("qualification_cpu_seconds",
                                               "framing_cpu_seconds", "target_cpu_seconds"))
    independent_controls = controls(34820261299)

    wire, other, coordinates = read_eyes()
    times, trace, conflicts = paired_demands(wire, other, law, HOLD, 83)
    literal = release_demands(other, law, HOLD, 83)
    require(not conflicts and literal == times, "Independent clean demand tape disagrees")
    replay = replay_cap30(literal, base)
    replay.update({"law": law, "cpu_seconds_with_controls": cpu() - start,
                   "synthetic_cases": independent_controls, "start_utc": started, "finish_utc": utc(),
                   "demand_sha256": hex_digest({label: sorted(uses) for label, uses in times.items()})})
    write(RESULTS / f"{law}_independent.json", replay)
    print(f"{law} independent replay confirmed {replay['complete']} cap-30 allocations", flush=True)

    body = tuple((tuple(glyph for row in panel for glyph in row),) for panel in wire)
    historical = json.loads(pinned("results/work/W315/nine.json"))
    historical_placement = historical["incumbents"][-1]
    original = historical_placement["cycle_orders"]
    original_trace = demand_inverse(body, "clock", HOLD, 83)[1]
    replayed = verify_witness(body, original_trace, original, "clock", HOLD, historical["upper"])
    require(replayed["total"] == historical["upper"]
            and list(replayed["sites_by_cycle"]) == historical_placement["site_counts"],
            "Archived placement did not replay on the original body clock")

    optimizer = Compare(law, wire, coordinates, trace, times, literal, original)
    necessary = optimizer.rank_floors()
    proposals = optimizer.propose(UPPER_SECONDS)
    deadline = time.process_time() + LIMIT - existing_charge - (cpu() - start) - CLOSEOUT_SECONDS
    active, turns = optimizer.search(deadline)
    catalogs, recipe = optimizer.export_banks()
    available = LIMIT - existing_charge - (cpu() - start) - 3
    replayed_fragments = replay_fragments(optimizer, max(0, min(15, available)))
    write(SCRATCH / f"{law}_depth_recipe.json", recipe)

    if optimizer.upper() < ARCHIVED_FLOOR:
        compare = "BELOW_ARCHIVED_FLOOR"
    elif optimizer.floor >= ARCHIVED_FLOOR:
        compare = "EXCLUDED_THROUGH_56"
    else:
        compare = "UNKNOWN"
    receipt = {
        "law": law, "compare_to_archived": compare, "floor": optimizer.floor, "upper": optimizer.upper(),
        "marginal_floors": optimizer.floors, "necessary_marginal_floors": necessary,
        "improvements": optimizer.improvements, "proposals": proposals, "proposal_seed": SEEDS[law],
        "open_lowest_splits": active, "turns": turns, "catalogs": catalogs, "replayed_fragments": replayed_fragments,
        "exclusions": [[caps, proof] for caps, proof in sorted(optimizer.exclusions.items())],
        "joins": [[caps, join.complete, join.counts, [join.i, join.j, join.cursor]]
                  for caps, join in sorted(optimizer.joins.items())],
        "visits": sorted(optimizer.visits.items()),
        "anchor_evidence": {f"{p}_{k}": value for (p, k), value in optimizer.capacity.anchor_rows.items()},
        "recipe_sha256": hex_digest(recipe),
        "started_utc": started, "finished_utc": utc(), "wall_seconds": time.monotonic() - wall,
        "cpu_seconds": cpu() - start, "previous_cpu_seconds": existing_charge,
        "aggregate_cpu_limit": LIMIT,
        "followup_source_pins": {p.name: sha256(p.read_bytes()).hexdigest()
                                 for p in (Path(__file__), Path(__file__).with_name("independent.py"),
                                           ROOT / "scripts/work/W315/incumbent.py")},
    }
    require(receipt["cpu_seconds"] + existing_charge <= LIMIT, "Shared law CPU limit exceeded")
    write(RESULTS / f"{law}_depth.json", plain_receipt(receipt))
    print(json.dumps({key: receipt[key] for key in (
        "law", "compare_to_archived", "floor", "upper", "cpu_seconds", "wall_seconds")}), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
