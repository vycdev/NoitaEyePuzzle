"""Certify a minimum number of changes away from the selected memberships."""

from collections import Counter
from itertools import combinations, islice
from math import ceil
import time
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import coo_array

from five_obstructions import FiveOrbits, load_native
from projection_47 import finish, five, guard, invert_csv, limited, placement, prior, read


def block_candidates(conflicts, literal):
    edges = set(conflicts)
    if not edges:
        return []
    candidates = edges.copy()
    length = literal.length
    widths = [len(row) for row in literal.residues]
    largest = sorted(conflicts, key=lambda row: (-sum(widths[i] for i in row), row))[:192]
    spread = [conflicts[(i * len(conflicts)) // 192] for i in range(192)]
    frequency = Counter(label for conflict in conflicts for label in conflict)
    order = sorted(range(length), key=lambda label: (-frequency[label], label))
    for seed in (*largest, *spread):
        block = list(seed)
        for label in order:
            if label not in block and all(tuple(sorted((*part, label))) in edges
                                          for part in combinations(block, 4)):
                block.append(label)
        if len(block) > 5:
            candidates.add(tuple(sorted(block)))
    return sorted(candidates, key=lambda row: (-len(row), row))


def best_pack(blocks, length, deadline):
    rows, cols = zip(*((label, index) for index, block in enumerate(blocks) for label in block), strict=True)
    matrix = coo_array((np.ones(len(rows)), (rows, cols)), shape=(length, len(blocks))).tocsc()
    values = np.asarray([len(block) - 4 for block in blocks])
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected")
        solution = milp(-values, integrality=np.ones(len(blocks)), bounds=Bounds(0, 1),
                        constraints=LinearConstraint(matrix, -np.inf, 1),
                        options={"threads": 1, "time_limit": min(12, guard(deadline))})
    if solution.x is None:
        chosen = []
        used = set()
        for part in blocks:
            if used.isdisjoint(part):
                chosen.append(part)
                used.update(part)
    else:
        rounded = np.rint(solution.x)
        if max(abs(rounded - solution.x)) > 1e-5 or not np.all(matrix @ rounded <= 1):
            raise ValueError("Block proposal was nonbinary or overlapped")
        chosen = [block for block, take in zip(blocks, rounded, strict=True) if take]
    if sum(map(len, chosen)) != len(set().union(*chosen)):
        raise ValueError("Independent block disjointness check failed")
    return chosen, int(solution.status)


def pack_control(deadline):
    blocks = [tuple(range(6)), tuple(range(5, 11)), (*range(6, 11), 0), tuple(range(11, 16))]
    truth = 0
    for size in range(len(blocks) + 1):
        for chosen in combinations(blocks, size):
            if sum(map(len, chosen)) == len(set().union(*chosen)):
                truth = max(truth, sum(len(block) - 4 for block in chosen))
    proposal, _ = best_pack(blocks, 16, deadline)
    score = sum(len(block) - 4 for block in proposal)
    if score != truth or truth != 3:
        raise ValueError("Packing disagrees with tiny exhaustive enumeration")
    return {"packings": 2 ** len(blocks), "exact_score": truth}


def cycle_packing(native, series, members, ceiling, recorded, deadline):
    length = len(members)
    orbit = placement.LiteralOrbit(series, length)
    result = {"length": length, "ceiling": ceiling, "status": "UNKNOWN", "blocks": [],
              "prefix": recorded["verified"], "verified_quintuplets": 0}
    try:
        with FiveOrbits(series, native) as offsets:
            conflicts = []
            for index, row in enumerate(islice(combinations(range(length), 5), recorded["verified"])):
                if index % 256 == 0:
                    guard(deadline)
                if offsets.fits(row, ceiling) is None:
                    conflicts.append(row)
        if len(conflicts) != recorded["negatives"]:
            raise ValueError("Reconstructed prefix had a different conflict count")
        choices = block_candidates(conflicts, orbit)
        picked, status = best_pack(choices, length, deadline)
        result.update(conflicts=len(conflicts), block_candidates=len(choices), solver_status=status)
        used = set()
        for block in picked:
            count = 0
            for quintuplet in combinations(block, 5):
                guard(deadline)
                if five.literal_five(orbit, quintuplet, ceiling, deadline) is not None:
                    raise ValueError("Selected block contains a compatible quintuplet")
                count += 1
            if not used.isdisjoint(block):
                raise ValueError("Reported blocks overlap")
            used.update(block)
            result["blocks"].append([members[i] for i in block])
            result["verified_quintuplets"] += count
        result["status"] = "COMPLETE"
    except TimeoutError as error:
        result["reason"] = str(error)
    result["minimum_omissions"] = sum(len(block) - 4 for block in result["blocks"])
    return result


def main():
    selected, verified = read("origins"), read("five")
    index = selected["split"]
    stages = ("five", f"split_{index}", f"audit_{index}")
    spent = sum(row["cpu_seconds"] + row["child_cpu_seconds"] for row in (read(name) for name in stages))
    start, wall, deadline = limited(min(95, 400 - ceil(spent)))
    library = load_native()
    control = pack_control(deadline)
    times, _ = invert_csv()
    if prior.times_digest(times) != read(f"audit_{index}")["frame_sha256"]:
        raise ValueError("Conflict-packing replay changed the clock")
    cycles = []
    allotted = guard(deadline) / 2
    for members, row in zip(selected["memberships"], verified["cycles"], strict=True):
        series = [times[x] for x in members]
        cycles.append(cycle_packing(library, series, members, row["ceiling"], row,
                                    min(deadline, time.process_time() + allotted)))
    status = "COMPLETE" if all(row["status"] == "COMPLETE" for row in cycles) else "PARTIAL"
    finish("conflict_packing", {"status": status, "split": index, "controls": control, "cycles": cycles,
                               "total_minimum_omissions": sum(row["minimum_omissions"] for row in cycles)},
           start, wall)


if __name__ == "__main__":
    main()
