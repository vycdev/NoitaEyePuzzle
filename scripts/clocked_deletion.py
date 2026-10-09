"""Exact clocked rank-deletion model; synthetic recovery worker only."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import sys
import time


def write_new(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as f:
        json.dump(value, f, indent=2, sort_keys=True)
        f.write("\n")


def encode(order, ranks, seed):
    out = [seed]
    for t, rank in enumerate(ranks):
        available = [card for card in order if card != out[-1]]
        out.append(available[(rank + t) % len(available)])
    return out


def decode(order, body):
    positions = {card: i for i, card in enumerate(order)}
    if any(u == v for u, v in zip(body, body[1:])):
        return None
    m = len(order) - 1
    return [(positions[v] - (positions[u] < positions[v]) - t) % m
            for t, (u, v) in enumerate(zip(body, body[1:]))]


def constraints(n, bodies):
    return sorted({(u, v, t % (n - 1)) for body in bodies
                   for t, (u, v) in enumerate(zip(body, body[1:]))})


def solve(n, k, bodies, first_seconds=60, unique_seconds=30):
    from ortools.sat.python import cp_model

    if n < 2 or not 0 <= k < n or any(not b for b in bodies):
        raise ValueError("Invalid model dimensions")
    if any(not 0 <= c < n for b in bodies for c in b):
        raise ValueError("Label outside alphabet")
    model = cp_model.CpModel()
    m = n - 1
    positions = [model.new_int_var(0, n - 1, f"x_{v}") for v in range(n)]
    model.add_all_different(positions)
    book = [model.new_bool_var(f"book_{q}") for q in range(m)]
    model.add(sum(book) == k)
    edge_rank = {}
    rows = constraints(n, bodies)
    for u, v, phase in rows:
        if (u, v) not in edge_rank:
            before = model.new_bool_var(f"before_{u}_{v}")
            model.add(positions[u] < positions[v]).only_enforce_if(before)
            model.add(positions[u] >= positions[v]).only_enforce_if(before.Not())
            if u == v:
                model.add(False)
            d = model.new_int_var(0, m - 1, f"rank_{u}_{v}")
            model.add(d == positions[v] - before)
            edge_rank[u, v] = d
        q = model.new_int_var(0, m - 1, f"q_{u}_{v}_{phase}")
        dividend = model.new_int_var(1, 2 * m - 1, f"div_{u}_{v}_{phase}")
        model.add(dividend == edge_rank[u, v] + m - phase)
        model.add_modulo_equality(q, dividend, m)
        model.add_element(q, book, 1)
    invalid = model.validate()
    if invalid:
        raise ValueError(invalid)

    def run(seconds):
        s = cp_model.CpSolver()
        s.parameters.num_search_workers = 1
        s.parameters.random_seed = 20261009
        s.parameters.max_time_in_seconds = seconds
        status = s.solve(model)
        return s, status

    s, status = run(first_seconds)
    result = {"status": s.status_name(status), "key": None,
              "uniqueness_status": "NOT_RUN", "unique": False,
              "first_wall_seconds": s.wall_time,
              "branches": s.num_branches, "conflicts": s.num_conflicts,
              "distinct_edge_phases": len(rows)}
    if status not in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        return result
    x = [s.value(v) for v in positions]
    support = [s.value(b) for b in book]
    order = sorted(range(n), key=lambda c: x[c])
    ranks = [q for q, used in enumerate(support) if used]
    for body in bodies:
        plain = decode(order, body)
        if plain is None or not set(plain) <= set(ranks):
            raise AssertionError("Decoded rank outside selected book")
        if encode(order, plain, body[0]) != body:
            raise AssertionError("Literal deletion replay failed")
    result["key"] = {"order": order, "rank_set": ranks}
    # Block the whole key, including unused book entries: those are not gauges.
    model.add_forbidden_assignments(positions + book, [x + support])
    second, other = run(unique_seconds)
    result.update(uniqueness_status=second.status_name(other),
                  unique=other == cp_model.INFEASIBLE,
                  second_wall_seconds=second.wall_time)
    if other in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        y = [second.value(v) for v in positions]
        result["second_key"] = {
            "order": sorted(range(n), key=lambda c: y[c]),
            "rank_set": [q for q, b in enumerate(book) if second.value(b)]}
    return result


def oracle(n, k, bodies):
    keys = []
    for order in itertools.permutations(range(n)):
        plains = [decode(order, body) for body in bodies]
        if any(p is None for p in plains):
            continue
        used = set(q for p in plains for q in p)
        for ranks in itertools.combinations(range(n - 1), k):
            if used <= set(ranks):
                keys.append({"order": list(order), "rank_set": list(ranks)})
    return keys


def controls():
    start = time.monotonic()
    cases = []
    for n, length in ((3, 4), (4, 3)):
        for tail in itertools.product(range(n), repeat=length):
            body = [0, *tail]
            if any(u == v for u, v in zip(body, body[1:])):
                continue
            for k in range(n):
                cases.append((n, k, [body]))
    # Long deterministic case exercises whole-key uniqueness when available.
    cases.append((4, 1, [encode(list(range(4)), [0] * 10, 0)]))
    cases.append((4, 2, [[0, 0]]))
    counts = {"unique": 0, "multiple": 0, "infeasible": 0}
    for n, k, bodies in cases:
        exact = oracle(n, k, bodies)
        got = solve(n, k, bodies, 1, 1)
        if not exact:
            assert got["status"] == "INFEASIBLE", (n, k, bodies, got)
            counts["infeasible"] += 1
        else:
            assert got["key"] in exact, (n, k, bodies, got)
            assert got["unique"] == (len(exact) == 1), (n, k, bodies, got)
            counts["unique" if len(exact) == 1 else "multiple"] += 1
            if len(exact) > 1:
                assert got["second_key"] in exact and got["second_key"] != got["key"]
        if time.monotonic() - start > 60:
            raise RuntimeError("CONTROL_TIME_CAP: prohibit preparation")
    # Separate materialized list and algebraic inverse, all tiny orders/words.
    roundtrips = 0
    for order in itertools.permutations(range(4)):
        for seed in range(4):
            for ranks in itertools.product(range(3), repeat=4):
                assert decode(order, encode(order, ranks, seed)) == list(ranks)
                roundtrips += 1
    assert len(cases) == 158 and roundtrips == 7776
    assert counts["unique"] > 0 and counts["multiple"] > 0 and counts["infeasible"] > 0
    if time.monotonic() - start > 60:
        raise RuntimeError("CONTROL_TIME_CAP: prohibit preparation")
    return {"status": "PASS_EXACT_TINY_CONTROLS", "cases": len(cases),
            "classification": counts, "literal_roundtrips": roundtrips,
            "elapsed_seconds": time.monotonic() - start,
            "eye_or_private_inputs_read": 0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["controls", "solve"])
    parser.add_argument("--deps", required=True)
    parser.add_argument("--input")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if Path(args.output).exists():
        raise RuntimeError("Refusing to overwrite a selected output")
    sys.path.insert(0, args.deps)
    if args.mode == "controls":
        result = controls()
    else:
        raw = Path(args.input).read_bytes()
        packet = json.loads(raw)
        if packet["schema"] != "synthetic-clocked-deletion-v1":
            raise ValueError("Only frozen synthetic packets accepted")
        result = solve(packet["n"], packet["k"], packet["bodies"])
        result.update(case=packet["case"], input_sha256=hashlib.sha256(raw).hexdigest())
    write_new(args.output, result)
    print(json.dumps({k: v for k, v in result.items() if k not in ("key", "second_key")}))


if __name__ == "__main__":
    main()
