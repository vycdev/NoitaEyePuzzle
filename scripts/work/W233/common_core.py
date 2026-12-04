"""Build a deletion-resistant proof on rows shared among registered bases."""

import argparse
import os
import resource
import subprocess
from time import monotonic

from compress import independent_positive_proof, probe, sample_ordinals
from w233 import GENERATED, HERE, IDS, MENU, Budget, Native, eye_menu, save

UNION = GENERATED / "support_union"


def construct(packet, parent, candidate, budget):
    lines = [(len(parent),)]
    for j in sorted(parent):
        passage, x, y = packet.types[j]
        lines.append((x, y, IDS.index(passage), j, int(j in candidate)))
    payload = "\n".join(" ".join(map(str, row)) for row in lines) + "\n"
    cap = min(90, budget.remaining - 2)
    if cap < 0.1:
        raise TimeoutError("common core construction CPU cap")
    process = subprocess.run([str(UNION), str(cap)], input=payload, text=True, capture_output=True,
                             preexec_fn=Native.watchdog(cap + 1))
    if process.returncode:
        raise RuntimeError(f"support union exit {process.returncode}: {process.stderr}")
    status, *raw = process.stdout.split()
    if status == "U":
        raise TimeoutError(f"common support incomplete at slope ordinal {raw[0]}")
    assert status == "P"
    rounds, cuts, sums, zero, *ids = map(int, raw)
    accepted = set(ids)
    assert candidate <= accepted <= parent and len(ids) == len(accepted)
    return accepted, {"expansions": rounds, "unproved_cuts_repaired": cuts, "parent_row_sums": sums,
                      "parent_zero_rows": zero}


def select_support(packet, group, scope, budget, receipt, commit):
    universe = set(range(len(packet.types)))
    parent = universe - set().union(*(set(base) for base in group))
    state, data = probe(packet, parent, budget, reverse=True)
    record = {"scope": scope, "parent_types": len(parent), "bases": group,
              "verdict": state, "details": data}
    receipt["support_checks"].append(record)
    if state == "X":
        ordinal, cut, _ = data
        replay, dimension = probe(packet, parent, budget, (ordinal,), inspect=cut)
        assert replay == "I"
        record["rank_at_failure"] = dimension[0]
    commit()
    print("common scope", scope, "types", len(parent), "state", state, data[:2],
          "CPU", round(budget.used, 3), flush=True)
    if state == "U":
        raise TimeoutError("parent support CPU cap")
    return parent if state == "P" else None


def smaller_support(packet, parent, anchors, budget):
    triangles = [tri for tri in anchors if set(tri) <= parent][:3]
    protected = set().union(*map(set, triangles))
    assert len(triangles) == 3 and len(protected) == 9
    points = tuple(sorted(sample_ordinals()))
    seed = set(parent)
    for cut in sorted(parent - protected, reverse=True):
        status, _ = probe(packet, seed - {cut}, budget, points)
        if status == "P":
            seed.remove(cut)
        elif status == "U":
            raise TimeoutError("candidate selection CPU cap")
        else:
            assert status == "X"
    support, construction = construct(packet, parent, seed, budget)
    state, counts = probe(packet, support, budget, reverse=True)
    assert state != "X", "constructed support failed exact replay"
    if state == "U":
        raise TimeoutError("constructed support replay CPU cap")
    assert counts[0] == MENU and state == "P"
    direct = independent_positive_proof(packet, support, budget)
    return support, {"anchors": triangles, "initial_rows": sorted(seed), "rows": sorted(support),
                     "raw_arrows": [packet.types[j] for j in sorted(support)], **construction,
                     "independent_slope_cells": direct, "rank_only_checks": (len(support) + 1) * MENU,
                     "full_replay": counts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=float, required=True)
    opts = parser.parse_args()
    budget = Budget(opts.cpu)
    wall = monotonic()
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                    str(HERE / "support_union.cpp"), "-o", str(UNION)], check=True,
                   env={**os.environ, "TMPDIR": str(GENERATED)},
                   preexec_fn=Native.watchdog(30))
    packet, bases, _, _, _, _, data = eye_menu()
    receipt = {"input": data, "support_checks": [], "cores": []}

    def commit():
        receipt.update(cpu_seconds=budget.used, wall_seconds=monotonic() - wall)
        save("common_core", receipt)

    def subsets(group, key):
        parent = select_support(packet, group, key, budget, receipt, commit)
        if parent is not None:
            yield group, parent
        elif len(group) == 9:
            for j in sorted(data["bad_type_paths"][0]):
                yield from subsets([base for base in group if j in base], [j])
        else:
            assert len(group) == 3
            for base in group:
                singleton = select_support(packet, [base], list(base), budget, receipt, commit)
                assert singleton is not None
                yield [base], singleton

    try:
        for group, parent in subsets(list(bases), []):
            support, core = smaller_support(packet, parent, data["composition_anchors"], budget)
            assert all(not set(base) & support for base in group)
            core["bases"] = group
            receipt["cores"].append(core)
            commit()
            print("verified common core", len(support), "of", len(parent), "types for", len(group),
                  "bases", "CPU", round(budget.used, 3), flush=True)
    except TimeoutError as failure:
        receipt["budget_capped"] = str(failure)
    coverage = {tuple(base) for core in receipt["cores"] for base in core["bases"]}
    receipt["certificate_cover"] = {"size_two": len(coverage),
        "size_three": sum(len(v["cuts"]) for base, v in bases.items() if base in coverage)}
    commit()
    print(receipt["certificate_cover"], "child peak RSS",
          resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, flush=True)


if __name__ == "__main__":
    main()
