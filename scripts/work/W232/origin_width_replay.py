"""Revisit the two width intervals with independent support branching."""

import ctypes
from math import ceil
import subprocess
import time

from projection_47 import BULK, ROOT, finish, guard, invert_csv, limited, prior, read
from simultaneous import (choose_anchor, exhaustive_supports, load_support_search, origin_controls,
                          physical_replay, read_sites)


def load_alternate():
    source = ROOT / "scripts/work/W232/support_branch.cpp"
    target = BULK / "support_branch.dylib"
    subprocess.run(["c++", "-O3", "-std=c++17", "-dynamiclib", str(source), "-o", str(target)], check=True)
    routine = ctypes.CDLL(str(target)).branch_supports
    routine.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.POINTER(ctypes.c_uint64),
                        ctypes.c_double, ctypes.POINTER(ctypes.c_int), ctypes.POINTER(ctypes.c_uint64)]
    routine.restype = ctypes.c_int

    def alternate(ticks, ceiling, seconds):
        length = len(ticks)
        first = choose_anchor(ticks)
        residues = [{tick % length for tick in demand} for demand in ticks]
        anchor = min((i for i in range(length) if i != first), key=lambda i: (-len(residues[i]), i))
        packed = (ctypes.c_uint64 * length)(*(sum(1 << t for t in values) for values in residues))
        origins = (ctypes.c_int * length)()
        stats = (ctypes.c_uint64 * 4)()
        status = routine(length, ceiling, anchor, packed, seconds, origins, stats)
        row = dict(zip(("site_branch_nodes", "empty_domain_prunes", "assignment_calls", "assignment_nodes"),
                       stats, strict=True))
        row.update(anchor_index=anchor, status={-1: "UNKNOWN", 0: "EXHAUSTED", 1: "WITNESS"}[status])
        if status == 1:
            row["origins"] = list(origins)
            sites = read_sites(ticks, row["origins"])
            if len(sites) > ceiling or origins[anchor] != 0:
                raise ValueError("Alternate traversal returned an invalid assignment")
            row["used_sites"] = sorted(sites)
        return row

    return alternate


def close_interval(native, alternate, members, times, saved, deadline):
    ticks = [times[x] for x in members]
    cached = {row["ceiling"]: row["native"] for row in saved["attempts"]}
    lower, upper = saved["lower"], saved["upper"]
    best = saved["best_origins"]
    result = {"length": saved["length"], "incoming_bounds": [lower, upper], "attempts": []}
    try:
        while lower < upper:
            midpoint = (lower + upper) // 2
            current = {"ceiling": midpoint, "cached_original": midpoint in cached}
            result["attempts"].append(current)
            first = cached.get(midpoint)
            if first is None:
                first = exhaustive_supports(native, ticks, midpoint, min(25, guard(deadline) / 2))
            second = None
            if first["status"] != "WITNESS":
                second = alternate(ticks, midpoint, min(25, guard(deadline)))
            current.update(original=first, independent=second)
            candidate = first if second is None else second
            if candidate["status"] == "WITNESS":
                if first["status"] == "EXHAUSTED":
                    raise ValueError("Independent support traversal contradicts prior exhaustion")
                upper = len(candidate["used_sites"])
                best = candidate["origins"]
                if not lower <= upper <= midpoint:
                    raise ValueError("Positive contradicts a checked width bound")
            elif first["status"] == candidate["status"] == "EXHAUSTED":
                lower = midpoint + 1
            else:
                result["reason"] = "At least one exact traversal did not finish."
                break
    except TimeoutError as error:
        result["reason"] = str(error)
    result.update(status="EXACT" if lower == upper else "BOUNDED", lower=lower, upper=upper,
                  best_origins=best, best_read_sites=sorted(read_sites(ticks, best)))
    return result


def main():
    first, width = read("origins"), read("origin_width")
    charged = sum(row["cpu_seconds"] + row["child_cpu_seconds"] for row in (first, width))
    start, wall, deadline = limited(min(225, 294 - ceil(charged)))
    native, alternate = load_support_search(), load_alternate()
    controls = origin_controls(native, deadline, alternate)
    times, _ = invert_csv()
    if prior.times_digest(times) != read(f"audit_{first['split']}")["frame_sha256"]:
        raise ValueError("Origin replay changed the verified frame")
    cycles = []
    for members, cycle in zip(first["memberships"], width["cycles"], strict=True):
        beginning = time.process_time()
        row = close_interval(native, alternate, members, times, cycle, min(deadline - 3, beginning + 105))
        row["cpu_seconds"] = time.process_time() - beginning
        cycles.append(row)
    lower = 10 + sum(row["lower"] for row in cycles)
    upper = 10 + sum(row["upper"] for row in cycles)
    physical = physical_replay(first["memberships"], [row["best_origins"] for row in cycles],
                               [row["upper"] for row in cycles])
    if physical["used_counts"] != [*(row["upper"] for row in cycles), *(2,) * 5]:
        raise ValueError("Physical replay used a different support")
    finish("origin_width_replay", {"status": "EXACT" if lower == upper else "BOUNDED",
                                  "split": first["split"], "lower": lower, "upper": upper, "cycles": cycles,
                                  "physical": physical, "controls": controls,
                                  "prior_origin_cpu_seconds": charged}, start, wall)


if __name__ == "__main__":
    main()
