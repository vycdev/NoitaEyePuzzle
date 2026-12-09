"""Diagnose only capped synthetic lock schedules, with an independent CSP."""

import argparse
import json
import time
from collections import Counter, defaultdict
from itertools import product

from replay import RESULTS, independent_panels, write

LIMIT = 200000


class Cap(Exception):
    pass


def digit(value, axis):
    return int(format_base_five(value)[axis])


def format_base_five(value):
    outer, tail = divmod(value, 25)
    middle, inner = divmod(tail, 5)
    return f"{outer}{middle}{inner}"


DIGITS = tuple(format_base_five(v) for v in range(125))


def solver(panel, buckets, locks, adjacency):
    """Exhaust occurrence choices enforcing the exact multiplicity at each bucket."""
    tape = {i: panel.tape[i] for i in panel.mask}
    remaining = [Counter(panel.tape[i] for i in group) for group in buckets]
    owner = {i: n for n, group in enumerate(buckets) for i in group}
    assert set(owner).isdisjoint(tape)
    assert set(owner).union(tape) == set(range(len(panel.tape)))
    nodes = 0

    def tick():
        nonlocal nodes
        nodes += 1
        if nodes > LIMIT:
            raise Cap

    def available(i):
        forbidden = {tape.get(i - 1), tape.get(i + 1)} if adjacency else ()
        return [v for v, n in sorted(remaining[owner[i]].items()) if n and v not in forbidden]

    def assign(i, v):
        assert i not in tape and remaining[owner[i]][v] > 0
        tape[i] = v
        remaining[owner[i]][v] -= 1

    def undo(i, v):
        remaining[owner[i]][v] += 1
        del tape[i]

    def fill():
        tick()
        if len(tape) == len(panel.tape):
            return True
        options = [(i, available(i)) for i in owner if i not in tape]
        i, choices = min(options, key=lambda row: (len(row[1]), row[0]))
        for v in choices:
            assign(i, v)
            if fill():
                return True
            undo(i, v)
        return False

    def prescribe(todo):
        tick()
        if not todo:
            return fill()
        choices = []
        for j, (a, b, d, e) in enumerate(todo):
            assert owner[a] != owner[b]
            candidates = [(x, y) for x, y in product(available(a), available(b))
                          if x != y and DIGITS[x][d] == DIGITS[y][e]]
            choices.append((len(candidates), j, candidates))
        _, selected, pairs = min(choices)
        a, b, _, _ = todo[selected]
        next_locks = todo[:selected] + todo[selected + 1:]
        for x, y in pairs:
            assign(a, x)
            assign(b, y)
            if prescribe(next_locks):
                return True
            undo(b, y)
            undo(a, x)
        return False

    try:
        decision = prescribe(locks)
    except Cap:
        return {"status": "UNKNOWN", "nodes": LIMIT}
    if not decision:
        return {"status": "infeasible", "nodes": nodes}
    solution = [tape[i] for i in range(len(tape))]
    for a, b, d, e in locks:
        assert solution[a] != solution[b]
        assert digit(solution[a], d) == digit(solution[b], e)
    assert all(solution[j] == panel.tape[j] for j in panel.mask)
    assert all(sorted(solution[j] for j in ix) == sorted(panel.tape[j] for j in ix) for ix in buckets)
    assert not adjacency or all(x != y for x, y in zip(solution, solution[1:]))
    return {"status": "feasible", "nodes": nodes, "witness": solution}


def collect(lock_receipt, row_witness):
    trials = defaultdict(list)

    def visit(arm, trial, case, half):
        for panel in trial["witness"]:
            if panel["status"] != "capped":
                continue
            roles = tuple(sorted(tuple(spec[:4]) for spec in panel["locks"]))
            assert len({j for pair in roles for j in pair[:2]}) == 2 * len(roles)
            name = panel["panel"]
            edges = row_witness[name]
            for a, b, d, e in roles:
                if arm == "diagonal":
                    assert (a, b, d, e) in edges["diag"]
                elif arm.endswith("facing"):
                    assert (a, b, d, e) in edges["near"]
                elif arm.endswith("serial"):
                    assert (a, b) in edges["contact"] and d == e == case["serial_digit"]
            trials[name, half, roles].append([case["case"], arm])

    for case in lock_receipt["cases"]:
        visit("diagonal", case["diagonal"], case, True)
        for dose in case["doses"]:
            for arm in ("facing", "serial"):
                name = str(dose["locks_per_panel"]) + "_" + arm
                visit(name, dose[arm], case, False)
    return trials


def main(utc):
    started = time.perf_counter()
    eye = json.loads((RESULTS / "eye.json").read_bytes())
    original = json.loads((RESULTS / "followups.json").read_bytes())
    locks = json.loads((RESULTS / "locked.json").read_bytes())
    panels = {p.name: p for p in independent_panels(eye)[0]}
    geometry = {row["panel"]: row for row in original["geometry"]}
    track = {name: {"diag": {tuple(x[:4]) for x in geometry[name]["diagonal_contacts"]},
                    "near": {(a, b, *roles[0]) for a, b, _, roles, _, _ in p.contacts},
                    "contact": {(a, b) for a, b, *_ in p.contacts}} for name, p in panels.items()}
    distinct = collect(locks, track)
    records, summary = [], defaultdict(Counter)
    for (name, half, roles), examples in distinct.items():
        p = panels[name]
        buckets = geometry[name]["half_buckets"] if half else p.buckets
        margins = solver(p, buckets, roles, False)
        legal = solver(p, buckets, roles, True) if margins["status"] == "feasible" else None
        if margins["status"] == "infeasible":
            status = "impossible_margins"
        elif legal is not None and legal["status"] == "infeasible":
            status = "impossible_no_doubles"
        elif legal is not None and legal["status"] == "feasible":
            status = "feasible"
        else:
            status = "UNKNOWN"
        for _, arm in examples:
            summary[arm][status] += 1
        records.append({"panel": name, "half_row": half, "site_roles": roles, "prompt_cases": examples,
                        "status": status, "margin_result": margins, "full_result": legal})
    write("capacity", {"utc": utc, "node_cap": LIMIT, "distinct_schedules": len(distinct),
                       "by_source": summary, "cases": records}, started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True)
    main(parser.parse_args().utc)
