"""Attribute the exception increase to intersections of the endpoint menus."""
from argparse import ArgumentParser
import itertools
import time

import numpy as np

from decision_runner import (OUT, decision, eye, fixtures, groups_at, literal_legal, model,
                             read_json, records, save, utc, witness)
from followups import catalogue, member, menu_paths, packed


def qualify():
    start = time.process_time()
    checked = []
    for case, variant, n, _, bodies, groups, label_pair in fixtures():
        if not variant or case >= 6:
            continue
        routes = {"physical": bodies, "csv": bodies}
        finer = tuple((p,) for p in range(len(bodies)))
        bags = [label_pair, *((a,) for a in range(n) if a not in label_pair)]
        for strict_law, broad_law in ((groups, finer), (finer, groups)):
            strict = {bag for bag in bags if literal_legal(bodies, strict_law, bag, 1)}
            assert all(literal_legal(bodies, broad_law, bag, 2) for bag in bags)
            found = witness(routes, broad_law, bags, strict, len(bags), 1,
                            strict_groups=strict_law)
            assert found["exceptions"] == int(strict_law == groups)
            checked.append({"case": case, "exception": found["exceptions"],
                            "prefix_states": found["literal_prefix_states_across_sources"]})
    save("mixed_tiny", {"utc": utc(), "cells": checked, "cpu_seconds": time.process_time() - start})
    print("mixed witness controls", len(checked), flush=True)


def attach(arm, broad_arm, strict_arm):
    for source, (lead, endpoint) in itertools.product(("physical", "csv"),
                                                      ((1, strict_arm), (2, broad_arm))):
        original = menu_paths(endpoint, source, lead)
        alias = menu_paths(arm, source, lead)
        if not alias.exists():
            alias.symlink_to(original.name)
        assert alias.resolve() == original.resolve()


def run(strict_width, broad_width, cpu):
    start = time.process_time()
    routes = eye()
    strict_groups = groups_at(routes["csv"], strict_width)
    broad_groups = groups_at(routes["csv"], broad_width)
    strict_arm, broad_arm = f"first{strict_width}", f"first{broad_width}"
    arm = f"strict{strict_width}_eligible{broad_width}"
    attach(arm, broad_arm, strict_arm)
    for route in routes:
        narrow = packed(catalogue(strict_arm, route, 1))
        wide = np.sort(packed(catalogue(broad_arm, route, 2)))
        assert np.all(member(narrow, wide))
    seed = read_json(OUT / "first5_main_e10.json")["replay_witness"]
    partition = [tuple(row["bag"]) for row in seed["witness"]]
    strict = set(records(menu_paths(arm, "csv", 1)))
    checked = witness(routes, broad_groups, partition, strict, 27, 10, strict_groups=strict_groups)
    cuts = read_json(OUT / f"{strict_arm}_inputs.json")["inequalities"]
    if strict_width == 5:
        cuts = cuts[:1]
    setup = model(arm, 83, 27, cuts)
    low = 8 if strict_width == 9 else 9
    high = checked["exceptions"]
    trials = []
    while low < high:
        e = (low + high) // 2
        name = f"{arm}_e{e}"
        result = decision(name, arm, 83, 27, e, cpu, cpu, routes, broad_groups,
                          setup, strict_groups=strict_groups)
        save(name, result)
        trials.append({"budget": e, "decision": result["decision"], "receipt": name})
        if result["decision"] == "YES":
            high = result["replay_witness"]["exceptions"]
        elif result["decision"] == "NO":
            low = e + 1
        else:
            break
    assert low <= high
    summary = {"utc": utc(), "arm": arm, "optimum_interval": [low, high],
               "trials": trials, "replayed_seed_cover": checked,
               "python_cpu": time.process_time() - start}
    save(f"{arm}_interval", summary)
    print(arm, [low, high], trials, flush=True)


def main():
    parser = ArgumentParser()
    parser.add_argument("case", choices=("qualify", "strict5", "strict9"))
    parser.add_argument("--cpu", type=float, default=45)
    args = parser.parse_args()
    if args.case == "qualify":
        qualify()
    else:
        strict = int(args.case[-1])
        run(strict, 14 - strict, args.cpu)


if __name__ == "__main__":
    main()
