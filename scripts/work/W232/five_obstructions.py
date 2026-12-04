"""Census size-five conflicts in the single selected W232 membership."""

import ctypes
from itertools import combinations
from math import ceil, comb
import random
import subprocess
import time

from projection_47 import (BULK, ROOT, finish, five, guard, invert_csv, limited, placement, prior, read)

SEED = 2322026120405
QUINT = ctypes.c_int * 5


def load_native():
    source = ROOT / "scripts/work/W232/five_offsets.cpp"
    target = BULK / "five_offsets.dylib"
    subprocess.run(["c++", "-O3", "-std=c++17", "-dynamiclib", str(source), "-o", str(target)], check=True)
    library = ctypes.CDLL(str(target))
    library.new_five_orbits.argtypes = [ctypes.c_int, ctypes.POINTER(ctypes.c_uint64)]
    library.new_five_orbits.restype = ctypes.c_void_p
    library.place_five.argtypes = [ctypes.c_void_p, QUINT, ctypes.c_int, QUINT]
    library.place_five.restype = ctypes.c_int
    library.drop_five_orbits.argtypes = [ctypes.c_void_p]
    library.drop_five_orbits.restype = None
    return library


class FiveOrbits:
    def __init__(self, ticks, native):
        length = len(ticks)
        if not 5 <= length < 63:
            raise ValueError(f"Unsupported length: {length}")
        residues = [{t % length for t in values} for values in ticks]
        bits = [sum(1 << r for r in used) for used in residues]
        self.native = native
        self.handle = native.new_five_orbits(length, (ctypes.c_uint64 * length)(*bits))
        self.output = QUINT()

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.native.drop_five_orbits(self.handle)

    def fits(self, labels, ceiling):
        if self.native.place_five(self.handle, QUINT(*labels), ceiling, self.output):
            return tuple(self.output)
        return None


def controls(library, deadline):
    rng = random.Random(SEED)
    rows = []
    for length in (7, 8):
        count = 0
        for _ in range(8):
            series = [set(rng.sample(range(3 * length), rng.randrange(1, length + 1)))
                      for _ in range(length)]
            literal = placement.LiteralOrbit(series, length)
            with FiveOrbits(series, library) as native:
                for chosen in combinations(range(length), 5):
                    guard(deadline)
                    best = five.exact_by_permutations(literal, chosen)
                    for ceiling in (best - 1, best):
                        answer = native.fits(chosen, ceiling)
                        replay = five.literal_five(literal, chosen, ceiling, deadline)
                        if ((answer is None) != (ceiling < best) or (replay is None) != (ceiling < best)
                                or (answer is not None and literal.measure(chosen, answer) != best)):
                            raise ValueError("Five-label threshold disagrees with all injective offsets")
                        count += 1
        rows.append({"length": length, "schedules": 8, "threshold_checks": count})
    return rows


def scan(library, times, members, ceiling, deadline):
    length = len(members)
    series = [times[x] for x in members]
    literal = placement.LiteralOrbit(series, length)
    result = {"status": "UNKNOWN", "possible": comb(length, 5), "verified": 0, "positives": 0,
              "negatives": 0}
    try:
        with FiveOrbits(series, library) as native:
            for chosen in combinations(range(length), 5):
                if result["verified"] % 128 == 0:
                    guard(deadline)
                answer = native.fits(chosen, ceiling)
                if answer is None:
                    if five.literal_five(literal, chosen, ceiling, deadline) is not None:
                        raise ValueError("Native five-label conflict fails independent literal replay")
                    result["negatives"] += 1
                    if "first_conflict" not in result:
                        result["first_conflict"] = [members[i] for i in chosen]
                else:
                    if literal.measure(chosen, answer) > ceiling:
                        raise ValueError("Five-label witness exceeds the ceiling")
                    result["positives"] += 1
                result["verified"] += 1
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    if result["negatives"]:
        result["minimum_conflicting_arity"] = 5
    return result


def main():
    origin = read("origins")
    index = origin["split"]
    spent = sum(row["cpu_seconds"] + row["child_cpu_seconds"]
                for row in (read(f"split_{index}"), read(f"audit_{index}")))
    cap = min(160, 400 - ceil(spent))
    start, wall, deadline = limited(cap)
    library = load_native()
    result = {"status": "COMPLETE", "split": index, "seed": SEED, "controls": controls(library, deadline),
              "ceilings": origin["ceilings"], "cycles": []}
    times, _ = invert_csv()
    if prior.times_digest(times) != read(f"audit_{index}")["frame_sha256"]:
        raise ValueError("Five-label clock differs from the verified membership")
    begun = time.process_time()
    needs_scan = sum(row["status"] != "WITNESS" for row in origin["cycles"])
    for cycle, labels in zip(origin["cycles"], origin["memberships"], strict=True):
        length, ceiling = cycle["length"], cycle["ceiling"]
        row = {"length": length, "ceiling": ceiling}
        if cycle["status"] == "WITNESS":
            row.update(status="COMPATIBLE_BY_GLOBAL_WITNESS", possible=comb(length, 5),
                       verified=comb(length, 5), positives=comb(length, 5), negatives=0)
        else:
            split_deadline = time.process_time() + (deadline - begun) / needs_scan
            row.update(scan(library, times, labels, ceiling, min(deadline, split_deadline)))
        result["cycles"].append(row)
    if any(row["status"] == "UNKNOWN" for row in result["cycles"]):
        result["status"] = "PARTIAL"
    finish("five", result, start, wall)


if __name__ == "__main__":
    main()
