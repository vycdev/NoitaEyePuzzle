"""Shared branch-and-bound for W315, with a sealed first-eight boundary."""

from dataclasses import asdict
import json
import subprocess
import sys
import time

from fixtures315 import SEED, tamper, tiny, transfers
from frames import (BULK, RESULTS, SOURCE, PINS, PARTITION, demand_digest, eye_frames,
                    full_cycles, make_cycles, placement_report, transfer_report)
from incumbent import Proposer
from native import Catalog, Join, Model, Native, pin

CPU_LIMIT = 1200
EXACT_RESERVE = 12
FIRST_SLICE = 45
PROPOSAL_SECONDS = 110
QUANTUM = 6
FLOORS = (20, 19)
PAIR_FLOOR = 10
SOURCE_NAMES = ("frames.py", "run.py", "fixtures315.py", "native.py", "incumbent.py",
                "matching.hpp", "catalog.cpp", "audit.cpp", "pairs.cpp")


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def save(path, data):
    raw = json.dumps(data, separators=(",", ":"), sort_keys=True).encode() + b"\n"
    if path.parent == RESULTS and len(raw) >= 1_048_576:
        raise ValueError(f"Oversize result {path.name}")
    temp = BULK / (path.name + ".tmp")
    temp.write_bytes(raw)
    temp.replace(path)


def source_pins():
    return {name: pin(SOURCE / name) for name in SOURCE_NAMES}


def build_controls():
    started = time.process_time()
    start = utc()
    native = Native(build=True)
    results = {"tiny": tiny(native), "transfers": transfers(native), "tamper": tamper(native)}
    result = {"utc_started": start, "utc_finished": utc(), "cpu_seconds": time.process_time() - started,
              "pins": source_pins(), "controls": results}
    save(RESULTS / "qualification.json", result)
    print(json.dumps(results, sort_keys=True), flush=True)


class Optimizer:
    def __init__(self, native, first, second, name, initial_floor, initial_cycles):
        self.native = native
        self.frames = first, second
        self.name = name
        self.lengths = PARTITION[-2:]
        self.models = {period: (Model(first[0], period), Model(second[0], period))
                       for period in self.lengths}
        self.catalogs = {}
        self.joins = {}
        self.tested = {}
        self.marginal_floors = dict(zip(self.lengths, FLOORS, strict=True))
        self.seed_floor = initial_floor
        self.floor = initial_floor
        self.sequence = 0
        self.iterations = 0
        self.improvements = []
        self.proposal = None
        self.seal(initial_cycles, "initial", 0)

    def seal(self, cycles, origin, step):
        report = placement_report(cycles, *self.frames)
        if report["total"] < self.floor:
            raise ValueError("Physical witness contradicts a checked lower bound")
        if not self.improvements or report["total"] < self.improvements[-1]["total"]:
            report["origin"] = origin
            report["step"] = step
            report["search_sequence"] = self.sequence
            self.improvements.append(report)
            print(f"{self.name} upper {report['total']} via {origin}, {report['site_counts']}",
                  flush=True)
        return report

    def upper(self):
        return self.improvements[-1]["total"]

    def cells(self, cost):
        p, q = self.lengths
        a, b = FLOORS
        for first in range(a, p + 1):
            second = cost - PAIR_FLOOR - first
            if b <= second <= q:
                yield first, second

    def exclusion(self, caps):
        if any(cap < self.marginal_floors[period]
               for period, cap in zip(self.lengths, caps, strict=True)):
            return "marginal"
        if any(join.complete and caps[0] <= exact[0] and caps[1] <= exact[1]
               for exact, join in self.joins.items()):
            return "joint"
        return None

    def update_floor(self):
        old = self.floor
        while self.floor < self.upper() and all(self.exclusion(caps)
                                               for caps in self.cells(self.floor)):
            self.floor += 1
        if self.floor != old:
            print(f"{self.name} certified floor {self.floor}", flush=True)

    def catalog(self, period, cap):
        key = period, cap
        if key not in self.catalogs:
            self.catalogs[key] = Catalog(*self.models[period], cap, f"{self.name}_{period}_{cap}")
        return self.catalogs[key]

    def advance(self, caps, deadline):
        self.sequence += 1
        p, q = self.lengths
        left = self.catalog(p, caps[0])
        right = self.catalog(q, caps[1])
        self.tested[caps] = self.tested.get(caps, 0) + 1
        available = deadline - time.process_time()
        if available < 0.1:
            return
        if not left.complete() or not right.complete():
            # Start on 37/19 at the seed, then alternate shared catalogs.
            ordered = sorted([right, left], key=lambda cat: (cat.attempts, cat.cap))
            chosen = next(cat for cat in ordered if not cat.complete())
            chosen.advance(self.native, available)
            if chosen.complete():
                print(f"{self.name} catalog {chosen.primary.period}/{chosen.cap} "
                      f"closed with {len(chosen.supports)} candidates "
                      f"after {chosen.cpu:.2f} CPU s", flush=True)
                if not chosen.supports:
                    period = chosen.primary.period
                    self.marginal_floors[period] = max(self.marginal_floors[period], chosen.cap + 1)
        elif left.supports and right.supports:
            joint = self.joins.setdefault(caps, Join())
            order = joint.advance(self.native, left, right, available)
            if order:
                cycles = make_cycles(order, PARTITION, self.frames[0][0])
                cert = self.seal(cycles, "exact_disjoint_match", self.sequence)
                if any(cost > cap for cost, cap in zip(cert["site_counts"][-2:], caps, strict=True)):
                    raise ValueError("Joint witness exceeds its assigned caps")
                print(f"{self.name} exact witness at {caps}, {joint.counts[0]} pairs", flush=True)
            elif joint.complete:
                print(f"{self.name} excluded {caps} after {joint.counts[0]} checked support pairs",
                      flush=True)
        self.update_floor()

    def exact_seed(self, deadline):
        caps = (20, 19)
        while time.process_time() < deadline - 0.2 and self.upper() > 49 and not self.exclusion(caps):
            self.advance(caps, min(deadline, time.process_time() + QUANTUM))

    def search(self, deadline):
        while self.floor < self.upper() and time.process_time() < deadline - 0.2:
            unresolved = [caps for cost in range(self.floor, self.upper())
                          for caps in self.cells(cost) if not self.exclusion(caps)]
            if not unresolved:
                self.update_floor()
                break
            self.iterations += 1
            if self.iterations % 12 == 0:
                selected = min(unresolved, key=lambda caps: (self.tested.get(caps, 0), sum(caps), caps))
            else:
                selected = unresolved[0]
            self.advance(selected, min(deadline, time.process_time() + QUANTUM))

    def propose(self, limit, seed):
        proposer = Proposer(self.frames[0][0], PARTITION, seed)

        def check(order, trial):
            self.sequence += 1
            placement = make_cycles(order, PARTITION, self.frames[0][0])
            self.seal(placement, "structural_hungarian_proposal", trial)

        self.proposal = proposer.search(limit, self.improvements[-1]["cycle_orders"],
                                        tuple(self.marginal_floors.values()), check)

    def export(self):
        rows = []
        regeneration = {}
        for (period, cap), cell in sorted(self.catalogs.items()):
            status = "EXHAUSTED" if cell.complete() else "OPEN"
            rows.append({"period": period, "cap": cap, "status": status, "cpu_seconds": cell.cpu,
                         "survived": len(cell.supports), "attempts": cell.attempts,
                         "anchors": [{key: value for key, value in asdict(row).items()
                                      if key != "replay"} for row in cell.anchors]})
            regeneration[f"{period}/{cap}"] = {str(row.rank): row.replay for row in cell.anchors
                                                if row.replay}
        pairs = {f"{a}/{b}": {"counts": joint.counts, "open_tile": [joint.i, joint.j, joint.cursor],
                              "exhausted": joint.complete}
                 for (a, b), joint in self.joins.items()}
        visited = [{"caps": [PAIR_FLOOR, *caps], "advances": count, "exclusion": self.exclusion(caps)}
                   for caps, count in sorted(self.tested.items(), key=lambda entry: (sum(entry[0]),
                                                                                     entry[0]))]
        unresolved = [[PAIR_FLOOR, *caps] for cost in range(self.floor, self.upper())
                      for caps in self.cells(cost) if not self.exclusion(caps)]
        return {
            "initial_floor": self.seed_floor, "floor": self.floor, "upper": self.upper(),
            "status": "EXACT" if self.floor == self.upper() else "UNKNOWN",
            "marginal_floors": self.marginal_floors, "incumbents": self.improvements,
            "proposal": self.proposal, "catalogs": rows, "pairs": pairs, "visited": visited,
            "open_allocations_below_upper": unresolved,
        }, regeneration


def optimize(name):
    wall = time.monotonic()
    started = time.process_time()
    deadline = started + CPU_LIMIT
    start_utc = utc()
    pins = source_pins()
    qualification = RESULTS / "qualification.json"
    if json.loads(qualification.read_bytes())["pins"] != pins:
        raise ValueError("Current code differs from the qualified code")
    native = Native()
    nine = name == "nine"
    if nine:
        boundary = json.loads((RESULTS / "first_eight_seal.json").read_bytes())
        if (boundary["pins"] != pins or pin(RESULTS / "eight.json") != boundary["receipt_sha256"]
                or pin(RESULTS / "eight_replay.json") != boundary["replay_sha256"]):
            raise ValueError("The first-eight boundary is missing or changed")
        initial = boundary["selected_witness"]["cycle_orders"]
        floor = boundary["floor"]
    else:
        boundary = None
        floor = 49
        initial = None

    first, second = eye_frames(ninth=nine)
    before = None
    if nine:
        before = transfer_report(initial, first, second)
        if before["base"] != {key: value for key, value in boundary["selected_witness"].items()
                             if key not in ("origin", "step", "search_sequence")}:
            raise ValueError("Frozen first-eight witness was changed")
        print(f"frozen placement E5 uses {before['appended_events_using_old_sites']} old events; "
              f"union {before['joint']['total']}", flush=True)
    else:
        initial = full_cycles(first[0], PARTITION)
    optimizer = Optimizer(native, first, second, name, floor, initial)
    expected_menu = sum(1 for cost in range(49, 83) for _ in optimizer.cells(cost))
    if expected_menu != 304:
        raise ValueError(f"Unexpected ceiling grid size {expected_menu}")

    if not nine:
        optimizer.exact_seed(min(deadline - EXACT_RESERVE, time.process_time() + FIRST_SLICE))
    if optimizer.floor < optimizer.upper():
        optimizer.propose(min(PROPOSAL_SECONDS, deadline - time.process_time() - EXACT_RESERVE),
                          SEED + int(nine))
    optimizer.search(deadline - EXACT_RESERVE)

    receipt, regeneration = optimizer.export()
    receipt.update(utc_started=start_utc, utc_finished=utc(), cpu_seconds=time.process_time() - started,
                   wall_seconds=time.monotonic() - wall, demand_sha256=demand_digest(first[0]),
                   panels=list(map(len, first[2])), input_pins=PINS, source_pins=pins,
                   cpu_limit=CPU_LIMIT, full_ceiling_grid=expected_menu)
    if nine:
        receipt["transfer"] = before
        receipt["transfer_status"] = ("STRICT" if receipt["floor"] > boundary["upper"] else
                                      "EQUAL_MINIMA" if receipt["upper"] == boundary["floor"] else
                                      "UNKNOWN")
        receipt["transfer_gap_interval"] = [max(0, receipt["floor"] - boundary["upper"]),
                                           receipt["upper"] - boundary["floor"]]
    save(RESULTS / f"{name}_replay.json", regeneration)
    save(RESULTS / f"{name}.json", receipt)
    if not nine:
        save(RESULTS / "first_eight_seal.json", {
            "utc": utc(), "pins": pins, "receipt_sha256": pin(RESULTS / "eight.json"),
            "replay_sha256": pin(RESULTS / "eight_replay.json"),
            "floor": receipt["floor"], "upper": receipt["upper"],
            "status": receipt["status"], "selected_witness": receipt["incumbents"][-1],
        })
    if time.process_time() - started > CPU_LIMIT:
        raise RuntimeError("The objective exceeded its aggregate CPU cap")
    print(f"{name} {receipt['status']} [{receipt['floor']}, {receipt['upper']}] "
          f"in {receipt['cpu_seconds']:.2f} CPU seconds", flush=True)


def main():
    (mode,) = sys.argv[1:]
    if mode == "controls":
        build_controls()
    elif mode in ("eight", "nine"):
        optimize(mode)
    else:
        raise ValueError(f"Unknown mode {mode}")


if __name__ == "__main__":
    main()
