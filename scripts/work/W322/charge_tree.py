"""Finite case-split proof for the open full-core 30-label uniform budget."""

import argparse
from collections import Counter
import json
import random
import resource
import time

from minimax import charge_certificate, oracle, row_costs
from screen import (RESULTS, SIZE, all_permutations, eyes, group, incidences, save, utc)
from stationary import complete_maps, replay_maps

SEED = 2026120432207
CAP = 45
LP_CAP = 64


def replay_charge(rows, size, need, included, omitted, cert):
    w = cert["row_weights"]
    assert len(w) == len(rows) and all(type(x) is int and x >= 0 for x in w)
    denominator = sum(w)
    assert denominator > 0
    possible = set(range(size)) - included - omitted
    required_cells = 0
    allowance = Counter()
    for r, row in enumerate(rows):
        for _, u, v in row:
            if u == v:
                continue
            if u in included or v in included:
                required_cells += w[r]
            elif u in possible or v in possible:
                x, y = sorted((u, v))
                allowance[r, x, y] += w[r]
    charge = dict.fromkeys(possible, 0)
    seen = set()
    for r, x, y, p, q in cert["allocations"]:
        key = (r, x, y)
        assert key not in seen and key in allowance and x < y
        assert type(p) is int and type(q) is int and min(p, q) >= 0 and p + q <= allowance[key]
        for label, amount in ((x, p), (y, q)):
            if label in possible:
                charge[label] += amount
            else:
                assert not amount
        seen.add(key)
    remaining = need - len(included)
    assert 0 <= remaining <= len(possible)
    numerator = required_cells + sum(sorted(charge.values())[:remaining])
    return (numerator + denominator - 1) // denominator


def search(rows, physical_rows, size, need, budget, tick, cap=LP_CAP):
    stats = {"nodes": 0, "lp_calls": 0, "leaves": Counter()}
    inventory = set(range(size))

    def branch(included, omitted):
        tick()
        stats["nodes"] += 1
        available = inventory - included - omitted
        slots = need - len(included)
        if slots < 0 or slots > len(available):
            return ["size"]
        if max(row_costs(rows, included)) > budget:
            return ["cost"]
        if slots == 0:
            return ["witness", sorted(included)]
        if slots == len(available):
            pool = included | available
            if max(row_costs(rows, pool)) > budget:
                return ["compulsory"]
            return ["witness", sorted(pool)]
        if stats["lp_calls"] >= cap:
            return ["cap"]
        stats["lp_calls"] += 1
        cert, relaxed = charge_certificate(rows, size, need, None, included=included,
                                          omitted=omitted, advise=True)
        if replay_charge(physical_rows, size, need, included, omitted, cert) > budget:
            return ["charge", cert]
        suggest = included | {x for x, f in relaxed.items() if f > 0.5}
        if len(suggest) == need and max(row_costs(rows, suggest)) <= budget:
            return ["witness", sorted(suggest)]
        pivot = min(available, key=lambda x: (abs(relaxed[x] - .5), x))
        positive = branch(included | {pivot}, omitted)
        if positive[0] == "witness":
            return positive
        negative = branch(included, omitted | {pivot})
        if negative[0] == "witness":
            return negative
        return ["split", pivot, positive, negative]

    tree = branch(set(), set())
    status = audit_tree(physical_rows, size, need, budget, tree, stats["leaves"])
    return tree, status, stats


def audit_tree(rows, size, need, budget, tree, leaves):
    inventory = set(range(size))

    def audit(node, included, omitted):
        kind = node[0]
        if kind == "split":
            _, pivot, yes, no = node
            assert pivot in inventory - included - omitted
            a = audit(yes, included | {pivot}, omitted)
            b = audit(no, included, omitted | {pivot})
            return "excluded" if a == b == "excluded" else "UNKNOWN"
        leaves[kind] += 1
        if kind == "cap":
            return "UNKNOWN"
        if kind == "witness":
            pool = set(node[1])
            assert len(pool) == need and included <= pool <= inventory - omitted
            assert max(row_costs(rows, pool)) <= budget
            return "feasible"
        if kind == "size":
            assert len(included) > need or len(inventory - omitted) < need
        elif kind == "cost":
            assert max(row_costs(rows, included)) > budget
        elif kind == "compulsory":
            assert len(inventory - omitted) == need
            assert max(row_costs(rows, inventory - omitted)) > budget
        else:
            assert kind == "charge"
            assert replay_charge(rows, size, need, included, omitted, node[1]) > budget
        return "excluded"

    return audit(tree, set(), set())


def qualify():
    rng = random.Random(SEED)
    by_size = {n: all_permutations(n) for n in range(2, 8)}
    counts = Counter()
    for case in range(48):
        size = 2 + case % 6
        need = rng.randint(1, size)
        rows = []
        for _ in range(1 + case % 5):
            n = rng.randrange(size + 1)
            mapping = zip(rng.sample(range(size), n), rng.sample(range(size), n))
            rows.append(incidences(arrow for arrow in mapping for _ in range(rng.randint(1, 3))))
        exact = oracle(rows, size, need, None, by_size[size])
        for offset, expected in ((-1, "excluded"), (0, "feasible")):
            tree, status, stats = search(rows, rows, size, need, exact + offset, lambda: None)
            assert status == expected, (case, expected, status)
            counts[status] += 1
            counts.update(stats["leaves"])
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP + 1))
    start, started = time.process_time(), utc()
    out = {"start_utc": started}

    def tick():
        if time.process_time() - start >= CAP - 1:
            raise TimeoutError("aggregate CPU cap")

    if args.phase == "qualify":
        out.update(seed=SEED, qualification=qualify())
        filename = "charge_tree_qualification.json"
    else:
        controls = json.loads((RESULTS / "charge_tree_qualification.json").read_text())
        assert controls["qualification"]["excluded"] == controls["qualification"]["feasible"] == 48
        p, arrows, physical, _ = eyes()
        rows = group(p, arrows, 0)
        replay = group(p, physical, 0)
        try:
            tree, status, stats = search(rows, replay, SIZE, 30, 9, tick)
            out.update(budget=9, need=30, tree=tree, status=status, stats=stats)
            if status == "feasible":
                mask = sum(1 << x for x in tree[1])
                maps, offsets = complete_maps(rows, SIZE, mask, [9] * len(rows))
                replay_maps(replay, SIZE, mask, [9] * len(rows), maps, offsets)
                out["permutations"], out["removed_offsets"] = maps, offsets
        except TimeoutError:
            out["status"] = "UNKNOWN"
        filename = "charge_tree_trim0.json"
    out["end_utc"] = utc()
    out["cpu_s"] = time.process_time() - start
    save(filename, out)
    print({k: v for k, v in out.items() if k != "tree"}, flush=True)


if __name__ == "__main__":
    main()
