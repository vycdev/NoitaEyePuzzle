"""Use literal interval placements to qualify full-field distinctness proofs."""

import itertools
import time
from collections import Counter

from packing import replay_rejection, solve_slope
from replay import ArrowForest, verify_witness
from run332 import native, save

P = 83
PROFILES = ((42, 41), (27, 27, 29), (39, 23, 21), (47, 18, 18))
STEPS = (1, 2, 3, 4, 5, 6, 7, 8, 11, 13, 17, 19)


def paths(sizes, steps):
    maps = {}
    offset = 0
    for g, length in enumerate(sizes):
        maps[g] = {label: label + 1 for label in range(offset, offset + length - 1)}
        if g:
            maps[g][0] = steps[g - 1]
        offset += length
    return maps


def placement_oracle(sizes, steps):
    occupied = set(range(sizes[0]))
    domains = []
    for length, step in zip(sizes[1:], steps):
        placements = [{(start + step * i) % P for i in range(length)} for start in range(P)]
        domains.append([cells for cells in placements if not (cells & occupied)])
    if len(domains) == 1:
        count = len(domains[0])
    else:
        count = sum(not (left & right) for left, right in itertools.product(*domains))
    return count, list(map(len, domains))


def main():
    cases = [(sizes, steps, paths(sizes, steps))
             for sizes in PROFILES for steps in itertools.product(STEPS, repeat=len(sizes) - 1)]
    start = time.process_time()
    packets = [(P, maps, [(1,) * len(sizes)], True) for sizes, _, maps in cases]
    answers, native_cpu = native(packets, 180)
    outcomes = {}
    for (sizes, steps, maps), answer in zip(cases, answers):
        assert answer["complete"]
        row = outcomes.setdefault(sizes, {"statuses": Counter(), "examples": {}, "placement_counts": Counter()})
        count, domains = placement_oracle(sizes, steps)
        row["placement_counts"][count] += 1
        forest = ArrowForest(P, maps)
        slopes = (1,) * len(sizes)
        packing_kind, packing_result = solve_slope(forest, slopes, float("inf"), 100_000)
        assert (packing_kind == "witness") == (count > 0)
        if packing_kind != "witness":
            replay_rejection(forest, maps, slopes, packing_kind, packing_result, float("inf"))
        else:
            coordinates, _ = packing_result
            verify_witness(P, maps, {"coordinates": [coordinates[x] for x in range(P)],
                                     "slopes": slopes, "intercepts": [1, *steps]})
        witness = answer["witness"]
        assert bool(witness) == (count > 0)
        if witness:
            kind = "feasible"
            verify_witness(P, maps, witness)
        else:
            assert answer["counts"]["E"] == 1
            [branch] = answer["ledger"]
            forest.check_rejection(slopes, branch, float("inf"))
            kind = "joint_conflict" if all(domains) else "path_without_placement"
        row["statuses"][kind] += 1
        row["examples"].setdefault(kind, {"steps": steps, "placements": count, "individual_domains": domains,
                                          "witness": witness, "ledger": answer["ledger"]})
    assert any(row["statuses"]["joint_conflict"] for row in outcomes.values())
    report = {"cases": len(cases), "packing_qualified": True, "step_menu": STEPS, "profiles": [
        {"sizes": sizes, **row} for sizes, row in outcomes.items()],
        "timing": {"native_cpu_seconds": native_cpu, "python_cpu_seconds": time.process_time() - start}}
    save("path_controls.json", report)
    print({"cases": len(cases), "statuses": {str(sizes): row["statuses"] for sizes, row in outcomes.items()},
           "timing": report["timing"]}, flush=True)


if __name__ == "__main__":
    main()
