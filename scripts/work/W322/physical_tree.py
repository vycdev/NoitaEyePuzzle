"""Close the one-erasure interval with conditioned physical potentials."""

import argparse
from collections import Counter
import json
import random
import resource
import time

from physical_repair import (exact_oracle, lower_certificate, minimum_marks, physical_geometry,
                             replay_lower, replay_maps)
from screen import ANCHOR, RESULTS, SIZE, eyes, save, utc

SEED = 2026120432213
CAP = 45
LP_CAP = 56


def branch_proof(tokens, edges, size, need, anchor, budget, tick):
    full = set(range(size))
    stats = {"lp_calls": 0, "nodes": 0, "leaves": Counter()}

    def visit(included, omitted):
        tick()
        stats["nodes"] += 1
        eligible = full - {anchor} - included - omitted
        slots = need - 1 - len(included)
        selected = included | {anchor}
        if slots < 0 or slots > len(eligible):
            return ["size"]
        if len(minimum_marks(tokens, edges, selected)) > budget:
            return ["mandatory"]
        if not slots or slots == len(eligible):
            pool = selected | (eligible if slots else set())
            if len(minimum_marks(tokens, edges, pool)) > budget:
                return ["compulsory"]
            return ["witness", sorted(pool)]
        if stats["lp_calls"] >= LP_CAP:
            return ["cap"]
        stats["lp_calls"] += 1
        c, fractional = lower_certificate(tokens, edges, size, need, anchor, included=included,
                                          omitted=omitted, advise=True)
        proof = replay_lower(tokens, edges, size, need, anchor, c, included=included, omitted=omitted)
        if proof["lower"] > budget:
            return ["potential", c]
        rounded = selected | {x for x in eligible if fractional[x] > .5}
        if len(rounded) == need and len(minimum_marks(tokens, edges, rounded)) <= budget:
            return ["witness", sorted(rounded)]
        pivot = min(eligible, key=lambda x: (abs(fractional[x] - .5), x))
        positive = visit(included | {pivot}, omitted)
        if positive[0] == "witness":
            return positive
        negative = visit(included, omitted | {pivot})
        if negative[0] == "witness":
            return negative
        return ["split", pivot, positive, negative]

    tree = visit(set(), set())
    status = replay_tree(tokens, edges, size, need, anchor, budget, tree, stats["leaves"])
    return tree, status, stats


def replay_tree(tokens, edges, size, need, anchor, budget, tree, leaves):
    full = set(range(size))

    def verify(node, included, omitted):
        kind = node[0]
        if kind == "split":
            _, pivot, a, b = node
            assert pivot in full - {anchor} - included - omitted
            aa = verify(a, included | {pivot}, omitted)
            bb = verify(b, included, omitted | {pivot})
            return "excluded" if aa == bb == "excluded" else "UNKNOWN"
        leaves[kind] += 1
        required = included | {anchor}
        if kind == "cap":
            return "UNKNOWN"
        if kind == "witness":
            pool = set(node[1])
            assert len(pool) == need and required <= pool <= full - omitted
            assert len(minimum_marks(tokens, edges, pool)) <= budget
            return "feasible"
        if kind == "size":
            assert len(required) > need or len(full - omitted) < need
        elif kind == "mandatory":
            assert len(minimum_marks(tokens, edges, required)) > budget
        elif kind == "compulsory":
            pool = required if len(required) == need else full - omitted
            assert len(pool) == need and len(minimum_marks(tokens, edges, pool)) > budget
        else:
            assert kind == "potential"
            checked = replay_lower(tokens, edges, size, need, anchor, node[1],
                                   included=included, omitted=omitted)
            assert checked["lower"] > budget
        return "excluded"

    return verify(tree, set(), set())


def qualify():
    rng = random.Random(SEED)
    tally = Counter()
    for i in range(32):
        size = 2 + i % 5
        count = size + i % 3
        tokens = list(range(size)) + [rng.randrange(size) for _ in range(count - size)]
        rng.shuffle(tokens)
        edges = [(u, v) for u in range(count) for v in range(u + 1, count)
                 if tokens[u] != tokens[v] and rng.random() < .4]
        need = rng.randint(1, size)
        exact = exact_oracle(tokens, edges, size, need, 0)
        for q, expected in ((exact - 1, "excluded"), (exact, "feasible")):
            _, status, info = branch_proof(tokens, edges, size, need, 0, q, lambda: None)
            assert status == expected
            tally[status] += 1
            tally.update(info["leaves"])
    return tally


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
        name = "physical_tree_qualification.json"
    else:
        test = json.loads((RESULTS / "physical_tree_qualification.json").read_text())
        assert test["qualification"]["excluded"] == test["qualification"]["feasible"] == 32
        _, _, _, framing = eyes()
        _, tokens, rows, edges = physical_geometry(framing["incidences_by_id"])
        try:
            tree, status, stats = branch_proof(tokens, edges, SIZE, 30, ANCHOR, 56, tick)
            out.update(need=30, budget=56, anchor=ANCHOR, tree=tree, status=status, stats=stats)
            if status == "feasible":
                marks = minimum_marks(tokens, edges, tree[1])
                out["physical_indices"] = sorted(marks)
                out["row_replay"] = replay_maps(tokens, rows, SIZE, set(tree[1]), marks)
        except TimeoutError:
            out["status"] = "UNKNOWN"
        name = "physical_tree_trim0.json"
    out["end_utc"] = utc()
    out["cpu_s"] = time.process_time() - start
    save(name, out)
    print({k: v for k, v in out.items() if k != "tree"}, flush=True)


if __name__ == "__main__":
    main()
