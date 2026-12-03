"""Verify the full quartet classifications independently of the primary solver."""

import ctypes
from itertools import combinations
from math import comb
import random
import resource
import time

from common import BULK, LENGTHS, MENU, guard, placement, read, write

from closeout import invert_csv
from five import exact_by_permutations
from placement import LiteralOrbit


def load():
    routine = ctypes.CDLL(str(BULK / "census.dylib")).run_census
    routine.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int,
                        ctypes.POINTER(ctypes.c_uint8), ctypes.POINTER(ctypes.c_uint64), ctypes.c_double]
    routine.restype = ctypes.c_int
    return routine


def scan(routine, ticks, length, floor, ceiling, deadline):
    residues = [{tick % length for tick in row} for row in ticks]
    masks = (ctypes.c_uint8 * (length * len(ticks)))(
        *(int(residue in used) for used in residues for residue in range(length))
    )
    counts = (ctypes.c_uint64 * (3 * (ceiling - floor + 1)))()
    if not routine(length, len(ticks), floor, ceiling, masks, counts, guard(deadline)):
        raise TimeoutError("independent census CPU cap")
    return {budget: tuple(counts[i:i + 3]) for budget, i in
            zip(range(floor, ceiling + 1), range(0, len(counts), 3), strict=True)}


def controls(routine, deadline):
    rng = random.Random(19220261204)
    stats = []
    for length in (7, 8):
        classified = 0
        for i in range(8):
            ticks = [set(rng.sample(range(3 * length), rng.randrange(1, length + 2))) for _ in range(length)]
            orbit = LiteralOrbit(ticks, length)
            triple = {part: exact_by_permutations(orbit, part)
                      for part in combinations(range(length), 3)}
            expected = {budget: [0, 0, 0] for budget in range(length + 1)}
            for part in combinations(range(length), 4):
                bound = max(triple[subset] for subset in combinations(part, 3))
                optimum = exact_by_permutations(orbit, part)
                for budget, counts in expected.items():
                    counts[0 if bound > budget else (1 if optimum > budget else 2)] += 1
                    classified += 1
            actual = scan(routine, ticks, length, 0, length, deadline)
            if actual != {budget: tuple(counts) for budget, counts in expected.items()}:
                raise ValueError(f"Tiny census differs from literal exhaustive orders at {length}/{i}")
        stats.append({"length": length, "schedules": 8, "quartet_thresholds": classified})
    return stats


def main():
    start, wall = time.process_time(), time.monotonic()
    closeout, attribution = read("closeout"), read("attribution")
    used = (closeout["quartet_cpu_before_replay"] + closeout["cpu_seconds"]
            + attribution["cpu_seconds"] + read("triple_retry")["cpu_seconds"])
    cap = min(600, 2400 - used)
    if cap < 1:
        return
    resource.setrlimit(resource.RLIMIT_CPU, (int(cap) + 2, int(cap) + 2))
    deadline = start + cap
    result = {"status": "UNKNOWN", "prior_cpu_seconds": used, "counts": []}
    try:
        routine = load()
        result["controls"] = controls(routine, deadline)
        times, _ = invert_csv()
        series = [times[x] for x in sorted(times)]
        for group, length in enumerate(LENGTHS):
            verified = scan(routine, series, length, 16, 19, deadline)
            for index, pair in enumerate(MENU):
                budget = pair[group]
                pruned, strict, compatible = verified[budget]
                primary = read(f"split_{index}")["quartets"]["groups"][group]
                total = pruned + strict + compatible
                if (total, pruned, strict) != (
                    primary["examined"], primary["redundant_by_triple"], primary["strict"]
                ) or total != comb(82, 4):
                    raise ValueError(f"Census disagreement at length {length}, ceiling {budget}")
                result["counts"].append({"length": length, "ceiling": budget, "examined": total,
                                         "redundant_by_triple": pruned, "strict": strict,
                                         "compatible": compatible})
        guard(deadline)
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    result.update(utc=placement.stamp(), cpu_seconds=time.process_time() - start,
                  wall_seconds=time.monotonic() - wall)
    write("census", result)


if __name__ == "__main__":
    main()
