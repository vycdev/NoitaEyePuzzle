"""Close unfinished center anchors by matching partial omitted-site families."""

import ctypes
from itertools import combinations
from math import comb
from pathlib import Path
import random
import subprocess
import time

from decide48 import cpu
from geometry import BULK, CELL_SECONDS, RESULTS, frame, prior, read_json, write_receipt
from marginal48 import ranking, verify_witness
from qualification import TICKS, TINY_LENGTHS, exhaustive_menu


def load_engine():
    target = BULK / "partial_supports.dylib"
    subprocess.run(["c++", "-O3", "-Wall", "-Wextra", "-std=c++17", "-dynamiclib",
                    str(Path(__file__).with_suffix(".cpp")), "-o", str(target)], check=True)
    lib = ctypes.CDLL(target)
    run = lib.partial_supports
    run.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_uint64),
                    ctypes.c_uint64, ctypes.c_int, ctypes.c_double,
                    ctypes.POINTER(ctypes.c_uint64), ctypes.POINTER(ctypes.c_int)]
    run.restype = ctypes.c_int
    return run


class Marginal:
    def __init__(self, ticks, period):
        self.period = period
        self.residues = [{t % period for t in values} for values in ticks]
        self.bits = [sum(1 << r for r in used) for used in self.residues]

    def anchor(self, engine, ceiling, anchor, direction, seconds):
        period = self.period
        anchor_size = len(self.residues[anchor])
        possible = comb(period - anchor_size, ceiling - anchor_size) if anchor_size <= ceiling else 0
        later = self.bits[anchor + 1:]
        buffer = (ctypes.c_uint64 * len(later))(*later)
        stats = (ctypes.c_uint64 * 3)()
        solution = (ctypes.c_int * period)()
        code = engine(period, len(later), ceiling, buffer, self.bits[anchor], direction, seconds,
                      stats, solution)
        if code not in (-1, 0, 1):
            raise ValueError("Invalid native anchor parameters")
        result = {"anchor_rank": anchor, "nodes": stats[0], "rejected_subtrees": stats[1],
                  "rejected_supports": stats[2], "support_menu": possible,
                  "status": {-1: "UNKNOWN", 0: "EXHAUSTED", 1: "MARGINAL_WITNESS"}[code]}
        if stats[2] > possible or code == 0 and stats[2] != possible:
            raise ValueError("Counted subtrees disagree with the full anchored support menu")
        if code == 1:
            origins = [anchor, *(anchor + 1 + x for x in solution[1:])]
            sites = {(t + offset) % period for offset, label in enumerate(origins)
                     for t in self.residues[label]}
            if (len(set(origins)) != period or len(sites) > ceiling
                    or any(not anchor < x < len(self.bits) for x in origins[1:])):
                raise ValueError("Partial-support witness failed literal modular replay")
            result.update(order=origins, sites=sorted(sites))
        return result

    def traverse(self, engine, ceiling, start, direction, budget):
        deadline = time.process_time() + budget
        rows = []
        last = len(self.bits) - self.period
        for anchor in range(start, last + 1):
            left = deadline - time.process_time()
            if left <= 0:
                return {"status": "UNKNOWN", "anchors": rows, "next_anchor_rank": anchor}
            row = self.anchor(engine, ceiling, anchor, direction, left)
            rows.append(row)
            if row["status"] != "EXHAUSTED":
                return {"status": row["status"], "anchors": rows, "next_anchor_rank": anchor}
        return {"status": "EXHAUSTED", "anchors": rows}


def qualify(engine):
    rng = random.Random("W271|partial-support|0")
    fresh = [set(rng.sample(range(7), rng.randint(1, 3))) for _ in range(10)]
    thresholds = positives = hall_cases = 0
    for fixture in (TICKS, fresh):
        widths = exhaustive_menu(fixture, TINY_LENGTHS)
        for period, caps, by_group in zip(TINY_LENGTHS, ((0, 5, 6, 7), (0, 1, 2)), widths, strict=True):
            rank = ranking(range(len(fixture)), fixture, period)
            model = Marginal([fixture[x] for x in rank], period)
            for cap in caps:
                for anchor in range(len(rank) - period + 1):
                    feasible = any(by_group[tuple(sorted((rank[anchor], *rest)))] <= cap
                                   for rest in combinations(rank[anchor + 1:], period - 1))
                    expected = "MARGINAL_WITNESS" if feasible else "EXHAUSTED"
                    for direction in (0, 1):
                        row = model.anchor(engine, cap, anchor, direction, 0.2)
                        if row["status"] != expected:
                            raise ValueError("Matching with partial supports changes exhaustive truth")
                        thresholds += 1
                        positives += feasible
    for period in TINY_LENGTHS:
        model = Marginal([{0}] * period, period)
        for direction in (0, 1):
            for cap, expected in ((period - 1, "EXHAUSTED"), (period, "MARGINAL_WITNESS")):
                row = model.anchor(engine, cap, 0, direction, 0.2)
                if row["status"] != expected:
                    raise ValueError("Tiny saturation or Hall deficiency disagrees")
                hall_cases += 1
    return {"thresholds": thresholds, "positives": positives, "negatives": thresholds - positives,
            "hall_and_saturated_checks": hall_cases}


def main():
    before, wall = cpu(), time.monotonic()
    engine = load_engine()
    controls = qualify(engine)
    controls["aggregate_cpu_seconds"] = cpu() - before
    if controls["aggregate_cpu_seconds"] > 30:
        raise TimeoutError("Synthetic qualification exceeded its separate allowance")

    start = cpu()
    ledger = read_json(RESULTS / "decision.json")
    saved = read_json(RESULTS / "center_supports.json")
    if saved["status"] != "UNKNOWN":
        raise ValueError("Only a capped center run may enter this continuation")
    times, traces, panels, digest = frame()
    if digest != saved["frame_sha256"] or digest != ledger["frame_sha256"]:
        raise ValueError("This continuation changed the suffix demand tape")
    used = ledger["allocations"][2]["charged_cpu_seconds"] + saved["cpu_seconds"]
    available = CELL_SECONDS - used
    allowed = (available - (cpu() - start) - 0.4) / 2
    if available <= 1 or allowed <= 0:
        raise TimeoutError("No useful center-allocation residual budget")

    period, cap = 35, 19
    rank = ranking(times, times, period)
    model = Marginal([times[label] for label in rank], period)
    results = []
    for direction, mode in enumerate(("first", "independent")):
        old = saved[mode]["anchors"]
        completed = [row for row in old if row["status"] == "EXHAUSTED"]
        if [row["anchor_rank"] for row in completed] != list(range(len(completed))):
            raise ValueError("Saved complete anchors are not a contiguous prefix")
        result = model.traverse(engine, cap, len(completed), direction, allowed)
        result["retained_prefix"] = len(completed)
        results.append(result)

    states = {row["status"] for row in results}
    if states == {"EXHAUSTED", "MARGINAL_WITNESS"}:
        raise ValueError("Independent continuation traversals disagree")
    report = {"status": "UNKNOWN", "index": 2, "length": period, "ceiling": cap,
              "frame_sha256": digest, "controls": controls, "inherited_cpu_seconds": used,
              "aggregate_followup_allowance": available, "allowance_per_direction": allowed,
              "first": results[0], "independent": results[1]}
    if states == {"EXHAUSTED"}:
        report["status"] = "EXCLUDED_SPLIT"
    elif "MARGINAL_WITNESS" in states:
        witness = next(row["anchors"][-1] for row in results if row["status"] == "MARGINAL_WITNESS")
        report["witness"] = verify_witness(times, traces, panels, rank, witness["order"], 0, cap)
        report["status"] = "MARGINAL_WITNESS"
    report.update(cpu_seconds=cpu() - start, wall_seconds=time.monotonic() - wall,
                  utc=prior.placement.stamp())
    if report["cpu_seconds"] > available:
        report.update(status="UNKNOWN", reason="Aggregate allocation cap exceeded")
    write_receipt("partial_supports", report)
    print(report["status"], [(x["retained_prefix"], x.get("next_anchor_rank")) for x in results],
          flush=True)


if __name__ == "__main__":
    main()
