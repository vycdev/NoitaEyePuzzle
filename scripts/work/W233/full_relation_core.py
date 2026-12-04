"""Use the full affine composition identity in raw row-replay certificates."""

import argparse
from itertools import combinations
import os
import subprocess
from time import monotonic

from composition_witness import witness_at
from compress import PROBE, probe
from w233 import HERE, GENERATED, MENU, RESULTS, Budget, Native, eye_menu, menu_slopes, read, save, validate_chart


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=float, required=True)
    opts = parser.parse_args()
    budget = Budget(opts.cpu)
    then = monotonic()
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                    str(HERE / "sparse.cpp"), "-o", str(PROBE)], check=True,
                   env={**os.environ, "TMPDIR": str(GENERATED)},
                   preexec_fn=Native.watchdog(30))
    packet, bases, _, _, _, _, meta = eye_menu()
    previous = read(RESULTS / "conditional_core.json")
    checked = read(RESULTS / "composition_witnesses.json")
    support = set(previous["verified"]["rows"])
    witnessed = {row["type"] for row in checked["checks"] if row["full_composition"]}
    pending = sorted(support - witnessed, reverse=True)
    assert len(pending) == 4
    receipt = {"input": meta, "preexisting_full_composition_witnesses": sorted(witnessed),
               "tested": [], "start_support": sorted(support)}

    def write():
        receipt.update(cpu_seconds=budget.used, wall_seconds=monotonic() - then)
        save("full_relation_core", receipt)

    for cut in pending:
        candidate = support - {cut}
        verdict, details = probe(packet, candidate, budget, reverse=True, composed=True)
        row = {"cut": cut, "status": verdict, "receipt": details}
        if verdict == "P":
            assert details[0] == MENU
            support = candidate
        elif verdict == "X":
            ordinal, extra, _ = details
            smaller = candidate - {extra}
            slopes = menu_slopes(ordinal, 83, True)
            attempt = witness_at([packet.types[j] for j in sorted(smaller)], slopes, True, budget)
            assert attempt["verdict"] not in ("collision", "inconsistent")
            if "witness" in attempt:
                attempt["physical_replay"] = validate_chart(packet, set(range(94)) - smaller, attempt["witness"])
                witnessed.add(cut)
            row.update(slopes=slopes, independent=attempt)
        receipt["tested"].append(row)
        write()
        print("intercept-aware shrink", cut, verdict, details[:3], "CPU", round(budget.used, 3), flush=True)
        if verdict == "U":
            break
    state, counts = probe(packet, support, budget, reverse=True, composed=True)
    if state == "U":
        receipt["replay_capped"] = counts[0]
        write()
        return
    assert state == "P" and counts[0] == MENU
    bad = set().union(*map(set, meta["bad_type_paths"]))
    permitted = [tuple(t) for t in meta["composition_anchors"] if not bad.intersection(t)]
    anchors = min(combinations(permitted, 3),
                  key=lambda group: (len(support.union(*map(set, group))), group))
    retained = support.union(*map(set, anchors))
    assert all(not retained.intersection(base) for base in bases)
    receipt["verified"] = {"rows": sorted(support), "anchors": anchors,
                           "whole_proof_rows": sorted(retained), "full_menu_counts": counts,
                           "raw_arrows": [packet.types[j] for j in sorted(support)],
                           "certified_critical_types": sorted(support & witnessed)}
    independent = 0
    try:
        for cut in (-1, *sorted(support)):
            rows = [packet.types[j] for j in sorted(support - {cut})]
            for i in range(128):
                ordinal = i * (MENU - 1) // 127
                outcome = witness_at(rows, menu_slopes(ordinal, 83, True), True, budget)
                assert outcome["verdict"] in ("collision", "inconsistent")
                independent += 1
    except TimeoutError:
        receipt["independent_sample_capped"] = True
    receipt["independent_checked"] = independent
    write()
    print(len(support), "types", len(support & witnessed), "witnessed", independent,
          "independent sample cells", "CPU", round(budget.used, 3), flush=True)


if __name__ == "__main__":
    main()
