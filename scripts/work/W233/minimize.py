"""Find an inclusion-minimal common forced-coincidence support."""

import argparse
from time import monotonic

from compress import independent_positive_proof, probe, sample_ordinals
from w233 import MENU, RESULTS, Budget, eye_menu, menu_slopes, read, save


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=float, required=True)
    opts = parser.parse_args()
    budget = Budget(opts.cpu)
    start = monotonic()
    packet, bases, _, _, _, _, data = eye_menu()
    parent, = read(RESULTS / "common_core.json")["cores"]
    assert {tuple(base) for base in parent["bases"]} == set(bases)
    kept = set(parent["rows"])
    sampled = sample_ordinals() | set(range(82 * 82))
    receipt = {"input": data, "original_support": sorted(kept), "steps": []}

    def write():
        receipt.update(cpu_seconds=budget.used, wall_seconds=monotonic() - start)
        save("minimal_core", receipt)

    reserve = 25
    search = Budget(max(0, budget.remaining - reserve))
    try:
        for cut in sorted(kept, reverse=True):
            selection = kept - {cut}
            triangles = [tri for tri in data["composition_anchors"] if set(tri) <= selection]
            step = {"cut": cut, "tested_on": len(kept), "sample_size": len(sampled)}
            if len(triangles) < 3:
                step["triangle_count"] = len(triangles)
            else:
                state, finding = probe(packet, selection, search, tuple(sorted(sampled)))
                if state == "P":
                    state, finding = probe(packet, selection, search, reverse=True)
                if state == "U":
                    raise TimeoutError(f"shrink {cut} stopped after {finding[0]} profiles")
                if state == "P":
                    assert finding[0] == MENU
                    kept = selection
                    step["replay"] = finding
                else:
                    assert state == "X"
                    ordinal, extra, _ = finding
                    outcome, dim = probe(packet, selection, search, (ordinal,), inspect=extra)
                    assert outcome == "I"
                    sampled.add(ordinal)
                    step.update(ordinal=ordinal, slopes=menu_slopes(ordinal, 83, True),
                                extra_type=extra, independent_dimension=dim[0])
            receipt["steps"].append(step)
            write()
    except TimeoutError as e:
        receipt["search_capped"] = str(e)
    receipt["single_shrink_minimal"] = len(receipt["steps"]) == len(parent["rows"])
    state, counts = probe(packet, kept, budget, reverse=True)
    if state == "P":
        assert counts[0] == MENU
        independent = independent_positive_proof(packet, kept, budget)
        receipt["verified"] = {"rows": sorted(kept), "raw_arrows": [packet.types[j] for j in sorted(kept)],
                               "anchors": [tri for tri in data["composition_anchors"] if set(tri) <= kept],
                               "full_replay": counts, "direct_slope_cells": independent,
                               "rank_only_checks": (len(kept) + 1) * MENU}
    else:
        assert state == "U"
        receipt["final_replay_capped"] = counts[0]
    write()
    print("common core size", len(kept), "minimal", receipt["single_shrink_minimal"],
          "verified", state, "CPU", round(budget.used, 3), flush=True)


if __name__ == "__main__":
    main()
