"""Exact center allocation check using two necessary second-label covers."""

import ctypes
from itertools import combinations
from math import comb
from pathlib import Path
import subprocess
import time

from decide48 import cpu
from geometry import BULK, CELL_SECONDS, RESULTS, frame, prior, read_json, write_receipt
from marginal48 import ranking, verify_witness
from qualification import TICKS, TINY_LENGTHS, exhaustive_menu


def load(build=True):
    source = Path(__file__).with_name("marginal_supports.cpp")
    target = BULK / "center_supports.dylib"
    if build:
        subprocess.run(["c++", "-O3", "-Wall", "-Wextra", "-std=c++17", "-dynamiclib",
                        str(source), "-o", str(target)], check=True)
    routine = ctypes.CDLL(str(target)).constrained_supports
    routine.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                        ctypes.POINTER(ctypes.c_uint64), ctypes.c_uint64, ctypes.c_int,
                        ctypes.c_double, ctypes.POINTER(ctypes.c_uint64), ctypes.POINTER(ctypes.c_int)]
    routine.restype = ctypes.c_int
    return routine


def completion_count(period, cap, mask):
    fixed = mask.bit_count()
    return comb(period - fixed, cap - fixed) if fixed <= cap else 0


class SecondLabelCover:
    def __init__(self, ticks, period):
        self.period = period
        self.residues = [{tick % period for tick in demand} for demand in ticks]
        self.bits = [sum(1 << x for x in row) for row in self.residues]
        self.buffer = (ctypes.c_uint64 * len(ticks))(*self.bits)
        universe = (1 << period) - 1
        self.shifted = [[((mask << origin) | (mask >> (period - origin))) & universe
                         for origin in range(period)] for mask in self.bits]

    def cover(self, anchor, cap, direction):
        p = self.period
        fixed = self.bits[anchor]
        plain = completion_count(p, cap, fixed)
        if not plain:
            return {"kind": "anchor_oversized", "masks": [], "menu": 0, "direct_menu": 0}
        later = range(anchor + 1, len(self.bits))
        origins = range(1, p)
        if direction == 0:
            # Every one of these origins is filled by some later label.
            counts = {origin: sum(completion_count(p, cap, fixed | self.shifted[x][origin])
                                  for x in later) for origin in origins}
            origin = min(counts, key=lambda x: (counts[x], x))
            choices = [(label, origin) for label in later]
            selector = {"kind": "forced_origin", "origin": origin}
        else:
            # Leaving out all selected labels supplies only p-2 choices.
            counts = {label: sum(completion_count(p, cap, fixed | self.shifted[label][origin])
                                 for origin in origins) for label in later}
            ranked = sorted(later, key=lambda x: (counts[x], x))
            group = ranked[:len(ranked) - p + 2]
            choices = [(label, origin) for label in group for origin in origins]
            selector = {"kind": "forced_label_set", "labels": group}
        raw = {fixed | self.shifted[label][origin] for label, origin in choices}
        raw = {mask for mask in raw if mask.bit_count() <= cap}
        minimal = []
        for mask in sorted(raw, key=lambda value: (value.bit_count(), value)):
            if not any(small & mask == small for small in minimal):
                minimal.append(mask)
        menu = sum(completion_count(p, cap, mask) for mask in minimal)
        if menu > plain:
            return {"kind": "all_anchor_supports", "masks": [fixed], "menu": plain, "direct_menu": plain}
        # Verify the cover with modular set addition rather than the primary
        # construction of rotated bit patterns.
        literal = set()
        for label, origin in choices:
            used = self.residues[anchor] | {(residue + origin) % p for residue in self.residues[label]}
            if len(used) <= cap:
                literal.add(sum(1 << residue for residue in used))
        if (literal != raw or any(not any(mask & candidate == mask for mask in minimal)
                                  for candidate in literal)
                or (direction == 1 and len(later) - len(selector["labels"]) != p - 2)):
            raise ValueError("Second-label cover misses a necessary support pattern")
        return {**selector, "masks": minimal, "menu": menu, "direct_menu": plain}

    def anchor(self, engine, anchor, cap, direction, deadline, matching_direction=None):
        matching_direction = direction if matching_direction is None else matching_direction
        cover = self.cover(anchor, cap, direction)
        plan = {key: value for key, value in cover.items() if key != "masks"}
        plan["forced_masks"] = len(cover["masks"])
        plan["masks_sha256"] = prior.prior.digest(cover["masks"])
        result = {"anchor_rank": anchor, "supports": 0, "finished_masks": 0, "cover": plan}
        period = self.period
        for mask in cover["masks"]:
            left = deadline - time.process_time()
            if left <= 0:
                return {**result, "status": "UNKNOWN"}
            counts = (ctypes.c_uint64 * 2)()
            order = (ctypes.c_int * period)()
            code = engine(period, len(self.bits), cap, anchor, self.buffer, mask, matching_direction, left,
                          counts, order)
            result["supports"] += counts[0]
            if code == -1:
                return {**result, "status": "UNKNOWN"}
            if code == 0:
                if counts[0] != completion_count(period, cap, mask):
                    raise ValueError("A forced-mask traversal omitted an exact support completion")
                result["finished_masks"] += 1
                continue
            if code != 1:
                raise ValueError("Native forced-mask search rejected the input")
            order = list(order)
            used = {(tick + offset) % period for offset, label in enumerate(order)
                    for tick in self.residues[label]}
            if (order[0] != anchor or len(set(order)) != period or len(used) > cap
                    or any(not anchor < label < len(self.bits) for label in order[1:])):
                raise ValueError("Native forced-mask search returned illegal origins")
            return {**result, "status": "MARGINAL_WITNESS", "order": order}
        if result["supports"] != cover["menu"]:
            raise ValueError("Complete second-label cover has the wrong support count")
        return {**result, "status": "EXHAUSTED"}

    def full(self, engine, cap, direction, deadline):
        rows = []
        for anchor in range(len(self.bits) - self.period + 1):
            if time.process_time() >= deadline:
                return {"status": "UNKNOWN", "anchors": rows}
            row = self.anchor(engine, anchor, cap, direction, deadline)
            rows.append(row)
            if row["status"] != "EXHAUSTED":
                return {"status": row["status"], "anchors": rows}
        return {"status": "EXHAUSTED", "anchors": rows}


def qualify(engine):
    raw = exhaustive_menu(TICKS, TINY_LENGTHS)
    tests, positives = 0, 0
    for p, widths, caps in zip(TINY_LENGTHS, raw, ((0, 5, 6, 7), (0, 1, 2)), strict=True):
        rank = ranking(range(len(TICKS)), TICKS, p)
        model = SecondLabelCover([TICKS[x] for x in rank], p)
        for cap in caps:
            for a in range(len(rank) - p + 1):
                expected = any(widths[tuple(sorted((rank[a], *rest)))] <= cap
                               for rest in combinations(rank[a + 1:], p - 1))
                for side in (0, 1):
                    result = model.anchor(engine, a, cap, side, time.process_time() + 2)
                    if result["status"] != ("MARGINAL_WITNESS" if expected else "EXHAUSTED"):
                        raise ValueError("Second-label cover changes exhaustive tiny truth")
                    tests += 1
                    positives += expected
        singleton = SecondLabelCover([{0}] * p, p)
        for side in (0, 1):
            fail = singleton.anchor(engine, 0, p - 1, side, time.process_time() + 1)
            fit = singleton.anchor(engine, 0, p, side, time.process_time() + 1)
            if fail["status"] != "EXHAUSTED" or fit["status"] != "MARGINAL_WITNESS":
                raise ValueError("Second-label cover failed the Hall and saturation fixture")
    return {"thresholds": tests, "positives": positives, "negatives": tests - positives,
            "hall_and_saturated_checks": 8}


def main():
    before, wall = cpu(), time.monotonic()
    report = read_json(RESULTS / "decision.json")
    if [10, 19, 19] not in report["open_frontier"]:
        return
    routine = load()
    controls = qualify(routine)
    times, traces, panels, digest = frame()
    if digest != report["frame_sha256"]:
        raise ValueError("Center check uses another physical tape")
    cell = report["allocations"][2]
    allowed = min(100, CELL_SECONDS - cell["charged_cpu_seconds"])
    if allowed <= 1:
        return
    began = cpu()
    period, cap = 35, 19
    rank = ranking(times, times, period)
    model = SecondLabelCover([times[x] for x in rank], period)
    deadline = time.process_time() + allowed - 0.6
    first = model.full(routine, cap, 0, time.process_time() + allowed * 0.55 - 0.3)
    second = (None if first["status"] == "MARGINAL_WITNESS"
              else model.full(routine, cap, 1, deadline))
    runs = [row for row in (first, second) if row is not None]
    statuses = {row["status"] for row in runs}
    result = {"status": "UNKNOWN", "index": 2, "length": period, "ceiling": cap,
              "aggregate_followup_allowance": allowed, "controls": controls,
              "first": first, "independent": second, "frame_sha256": digest}
    if statuses == {"MARGINAL_WITNESS", "EXHAUSTED"}:
        raise ValueError("Independent second-label covers contradict")
    if statuses == {"EXHAUSTED"} and len(runs) == 2:
        result["status"] = "EXCLUDED_SPLIT"
    elif "MARGINAL_WITNESS" in statuses:
        selection = next(row["anchors"][-1] for row in runs if row["status"] == "MARGINAL_WITNESS")
        result["witness"] = verify_witness(times, traces, panels, rank, selection["order"], 0, cap)
        result["status"] = "MARGINAL_WITNESS"
    result["cpu_seconds"] = cpu() - began
    if result["cpu_seconds"] > allowed:
        result["status"] = "UNKNOWN"
        result["reason"] = "Aggregate allocation cap exceeded"
    result.update(shared_setup_and_controls_cpu_seconds=cpu() - before - result["cpu_seconds"],
                  wall_seconds=time.monotonic() - wall, utc=prior.placement.stamp())
    write_receipt("center_supports", result)
    print(result["status"], flush=True)


if __name__ == "__main__":
    main()
