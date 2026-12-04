"""Minimize the common proof with its slope relation supplied by external anchors."""

import argparse
from itertools import combinations
from time import monotonic

from compress import probe
from w233 import MENU, RESULTS, Budget, eye_menu, menu_slopes, read, save


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=float, required=True)
    args = parser.parse_args()
    budget = Budget(args.cpu)
    then = monotonic()
    packet, bases, _, _, _, _, metadata = eye_menu()
    old = read(RESULTS / "minimal_core.json")
    local = read(RESULTS / "critical_witnesses.json")
    start = set(old["verified"]["rows"])
    core = start.copy()
    protected = {row["cut"] for row in old["steps"] if "triangle_count" in row}
    witnessed = {row["type"] for row in local["checks"] if "witness" in row}
    assert len(protected) == 9 and witnessed == start - protected
    assert all(row["slopes"] == list(menu_slopes((row["slopes"][0] - 1) * 82 ** 2
                                               + (row["slopes"][2] - 1) * 82 + row["slopes"][3] - 1,
                                               83, True))
               for row in local["checks"] if "witness" in row)
    receipt = {"input": metadata, "starting_types": sorted(core), "tested": [],
               "original_nonanchor_witnesses": sorted(witnessed)}

    def write():
        receipt.update(cpu_seconds=budget.used, wall_seconds=monotonic() - then)
        save("conditional_core", receipt)

    search = Budget(max(0, budget.remaining - 20))
    try:
        for cut in sorted(protected, reverse=True):
            selected = core - {cut}
            state, data = probe(packet, selected, search, reverse=True)
            row = {"candidate_cut": cut, "status": state, "receipt": data}
            if state == "U":
                raise TimeoutError(f"conditional shrink at type {cut} reached its CPU cap")
            if state == "P":
                assert data[0] == MENU
                core = selected
            else:
                assert state == "X"
                ordinal, extra, _ = data
                checked, dimension = probe(packet, selected, search, (ordinal,), inspect=extra)
                assert checked == "I"
                row.update(dimension=dimension[0], slopes=menu_slopes(ordinal, 83, True))
            receipt["tested"].append(row)
            write()
            print("conditional shrink", cut, state, data[:3], "CPU", round(budget.used, 3), flush=True)
    except TimeoutError as e:
        receipt["search_capped"] = str(e)
    verify, stats = probe(packet, core, budget, reverse=True)
    if verify == "P":
        assert stats[0] == MENU
        bad = set().union(*map(set, metadata["bad_type_paths"]))
        legal = [t for t in metadata["composition_anchors"] if not bad.intersection(t)]
        candidates = sorted(combinations(map(tuple, legal), 3))
        chosen = min(candidates, key=lambda group: (len(set().union(core, *map(set, group))), group))
        all_rows = set().union(core, *map(set, chosen))
        assert len(set().union(*map(set, chosen))) == 9 and not all_rows & bad
        assert all(not set(base) & all_rows for base in bases)
        receipt["verified"] = {"rows": sorted(core), "anchors": chosen,
                               "raw_arrows": [packet.types[j] for j in sorted(core)],
                               "whole_proof_rows": sorted(all_rows), "replay": stats}
        receipt["size_two_covered"] = len(bases)
        receipt["size_three_covered"] = sum(len(details["cuts"]) for details in bases.values())
    else:
        assert verify == "U"
        receipt["replay_capped"] = stats[0]
    write()
    print("relative support", len(core), "of", len(start), "CPU", round(budget.used, 3), flush=True)


if __name__ == "__main__":
    main()
