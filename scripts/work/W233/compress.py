"""Find smaller raw-row certificates for the exact registered repair census."""

import argparse
from itertools import product
import os
import random
import resource
import subprocess
from time import monotonic

from w233 import (BINARY, GENERATED, HERE, IDS, MENU, RESULTS, Budget, Native, eye_menu,
                  execute, read, save, slope_ordinal, trial)

PROBE = GENERATED / "sparse"


def probe(packet, kept, budget, points=(), reverse=False, inspect=-2, composed=False):
    ordered = sorted(kept, reverse=reverse)
    lines = [(len(ordered), len(points), inspect, int(composed))]
    lines.extend((x, y, IDS.index(m), i) for i in ordered for m, x, y in (packet.types[i],))
    if points:
        lines.append(points)
    payload = "\n".join(" ".join(map(str, row)) for row in lines) + "\n"
    cap = min(90, budget.remaining - 2)
    if cap < 0.1:
        raise TimeoutError("sparse proof time expired")
    process = subprocess.run([str(PROBE), str(cap)], input=payload, text=True, capture_output=True,
                             preexec_fn=Native.watchdog(cap + 1))
    if process.returncode:
        raise RuntimeError(f"core probe exit {process.returncode}: {process.stderr}")
    verdict, *data = process.stdout.split()
    return verdict, tuple(map(int, data))


def sample_ordinals():
    rng = random.Random(2026120423397)
    anchors = {slope_ordinal((a, a * c % 83, c, d), 83, True)
               for a, c, d in product((1, 2, 41, 82), repeat=3)}
    return anchors | set(rng.sample([j for j in range(MENU) if j not in anchors], 160))


def independent_positive_proof(packet, kept, budget):
    points = tuple(i * (MENU - 1) // 63 for i in range(64))
    base = tuple(sorted(set(range(len(packet.types))) - kept))
    cuts = {k: (False, 0, MENU) for k in (-1, *sorted(kept))}
    payload = trial("audit", packet, base, cuts, 0, MENU, triangle=True,
                    points=points, trace=True, direct=True, reverse=True)
    check = execute(payload, {"audit": (packet, base)}, budget, 60)["audit"]
    assert check["processed"] == len(points)
    assert all(c["trace"] == "X" * len(points) for c in check["choices"].values())
    return len(cuts) * len(points)


def build_core(packet, base, original_sample, allowed_anchors, budget):
    all_types = set(range(len(packet.types))) - set(base)
    triangles = [tri for tri in allowed_anchors if set(tri) <= all_types][:3]
    protected = set().union(*map(set, triangles))
    assert len(triangles) == 3 and len(protected) == 9
    moves = sorted(all_types - protected, reverse=True)
    seeds = set(original_sample)
    history = []
    answer = {"base": base, "anchors": triangles, "attempts": history}
    for _ in range(6):
        kept = all_types.copy()
        for cut in moves:
            candidate = kept - {cut}
            state, data = probe(packet, candidate, budget, tuple(sorted(seeds)))
            if state == "P":
                assert data[0] == len(seeds)
                kept = candidate
            elif state == "U":
                return answer
            else:
                assert state == "X" and data[0] in seeds and data[1] in candidate | {-1}
        verdict, details = probe(packet, kept, budget, reverse=True)
        history.append({"row_count": len(kept), "sample_size": len(seeds),
                        "verdict": verdict, "details": details})
        print("sparse", base, "types", len(kept), verdict, details[:3],
              "CPU", round(budget.used, 3), flush=True)
        if verdict == "U":
            return answer
        if verdict == "X":
            ordinal, bad_cut, _ = details
            assert ordinal not in seeds and bad_cut in kept | {-1}
            state, data = probe(packet, kept, budget, (ordinal,), inspect=bad_cut)
            assert state == "I"
            history[-1]["independent_dimension"] = data[0]
            seeds.add(ordinal)
            continue
        assert verdict == "P" and details[0] == MENU
        minimality = []
        for cut in sorted(kept - protected):
            candidate = kept - {cut}
            state, data = probe(packet, candidate, budget, tuple(sorted(seeds)))
            if state == "X":
                ordinal, bad_cut, _ = data
                checked, dimension = probe(packet, candidate, budget, (ordinal,), inspect=bad_cut)
                assert checked == "I"
                minimality.append({"removed": cut, "ordinal": ordinal, "other_cut": bad_cut,
                                   "dimension": dimension[0]})
            elif state == "P":
                minimality.append({"removed": cut, "sample_passed": True})
            else:
                break
        answer["accepted"] = {"rows": sorted(kept), "raw_arrows": [packet.types[j] for j in sorted(kept)],
                              "rank_only_checks": (len(kept) + 1) * MENU,
                              "row_sums": details[1], "zero_rows": details[2], "directions": details[3],
                              "independent_slope_cells": independent_positive_proof(packet, kept, budget),
                              "single_shrink_checks": minimality,
                              "single_shrink_minimal": len(minimality) == len(kept - protected)
                              and all("ordinal" in row for row in minimality)}
        return answer
    return answer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=float, required=True)
    opts = parser.parse_args()
    budget = Budget(opts.cpu)
    then = monotonic()
    exact = read(RESULTS / "coverage.json")
    assert all(not row["unknown"] and not row["witness"] for row in exact["counts"])
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                    str(HERE / "sparse.cpp"), "-o", str(PROBE)], check=True,
                   env={**os.environ, "TMPDIR": str(GENERATED)},
                   preexec_fn=Native.watchdog(30))
    packet, bases, _, _, _, _, data = eye_menu()
    sample = sample_ordinals()
    summary = {"initial_slope_ordinals": sorted(sample), "input": data, "cores": []}
    try:
        for base in bases:
            record = build_core(packet, base, sample, data["composition_anchors"], budget)
            summary["cores"].append(record)
            summary.update(cpu_seconds=budget.used, wall_seconds=monotonic() - then)
            save("cores", summary)
    except TimeoutError:
        summary["budget_capped"] = True
        summary.update(cpu_seconds=budget.used, wall_seconds=monotonic() - then)
        save("cores", summary)
    print("core sizes", [len(row.get("accepted", {}).get("rows", ())) for row in summary["cores"]],
          "child peak RSS", resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, flush=True)


if __name__ == "__main__":
    main()
