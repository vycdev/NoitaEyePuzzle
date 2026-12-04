"""Exact minimum exception count for the three proper intermediate partitions."""
from argparse import ArgumentParser
from itertools import combinations
import time

import numpy as np

from decision_runner import (BULK, OUT, decision, eye, groups_at, model, native,
                             read_json, records, save, utc, witness)
from followups import catalogue, member, menu_paths, packed


def intermediate():
    routes = eye()
    fine = groups_at(routes["physical"], 9)
    coarse = groups_at(routes["physical"], 5)
    assert fine == ((0, 1, 2), (3,), (4, 6, 7, 8), (5,))
    assert coarse == ((0, 1, 2), (3, 4, 5, 6, 7, 8))
    # Natural order on each new merged group and on the groups themselves.
    for left, right in combinations(range(1, len(fine)), 2):
        merged = tuple(sorted(fine[left] + fine[right]))
        untouched = [group for i, group in enumerate(fine) if i not in (left, right)]
        yield f"merge{left}{right}", tuple(sorted((*untouched, merged)))


def run(arms, cell_cpu):
    routes = eye()
    old = read_json(OUT / "first9_inputs.json")
    starting = read_json(OUT / "first5_main_e10.json")["replay_witness"]
    partition = [tuple(row["bag"]) for row in starting["witness"]]
    standard = old["inequalities"]
    alphabet, slots = 83, 27
    for arm, groups in intermediate():
        if arm not in arms:
            continue
        start = time.process_time()
        replicated = {lead: native(arm, alphabet, routes, groups, lead, 50)
                      for lead in (1, 2)}
        linkage = {}
        for route in routes:
            for lead in (1, 2):
                new = packed(catalogue(arm, route, lead))
                narrow = packed(catalogue("first5", route, lead))
                wide = packed(catalogue("first9", route, lead))
                assert np.all(member(narrow, np.sort(new)))
                assert np.all(member(new, np.sort(wide)))
                linkage[f"{route}_lead{lead}"] = len(new)
        setup = model(arm, alphabet, slots, standard)
        strict = set(records(menu_paths(arm, "csv", 1)))
        checked_cover = witness(routes, groups, partition, strict, slots, 10)
        low, high = 8, checked_cover["exceptions"]
        spent = 0.0
        attempts = []
        while low < high:
            budget = (low + high) // 2
            name = f"{arm}_e{budget}"
            result = decision(name, arm, alphabet, slots, budget, cell_cpu, cell_cpu,
                              routes, groups, setup)
            save(name, result)
            attempts.append({"budget": budget, "decision": result["decision"], "receipt": name})
            spent += result["search_cpu"] + result.get("replay_cpu", 0)
            if result["decision"] == "YES":
                high = result["replay_witness"]["exceptions"]
            elif result["decision"] == "NO":
                low = budget + 1
            else:
                break
        assert low <= high
        verdict = {"utc": utc(), "arm": arm, "groups": groups, "catalogues": replicated,
                   "verified_nesting": linkage, "replayed_seed_cover": checked_cover,
                   "optimum_interval": [low, high], "tries": attempts,
                   "search_and_proof_cpu": spent, "python_cpu": time.process_time() - start}
        save(f"{arm}_interval", verdict)
        print(arm, "interval", [low, high], attempts, "decision CPU", spent, flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("--cpu", type=float, default=45)
    parser.add_argument("arms", nargs="+", choices=("merge12", "merge13", "merge23"))
    args = parser.parse_args()
    run(args.arms, args.cpu)


if __name__ == "__main__":
    main()
