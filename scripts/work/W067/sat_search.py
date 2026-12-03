"""Independent Boolean encoding of W067 triplet-chain constraints."""

import itertools
import json
import math
import resource
import sys
from time import process_time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Cadical195


class Capped(Exception):
    pass


def triplet_clauses(incoming, cells, outgoing):
    clauses = []
    for c in range(3):
        labels = [cell[c] for cell in cells]
        clauses.append([-x for x in labels])
        for u, v in itertools.combinations(labels, 2):
            clauses.extend(([-u, -v, incoming[c]], [-u, -v, -outgoing[c]]))
        clauses.extend([-outgoing[c], incoming[c], x * -1] for x in labels)
    return clauses


def model(sizes, bodies, phase):
    pool, clauses = IDPool(), []

    def class_row():
        row = tuple(pool.id() for _ in range(3))
        clauses.append(list(row))
        clauses.extend([-a, -b] for a, b in itertools.combinations(row, 2))
        return row

    labels = [class_row() for _ in range(sum(sizes))]
    for body in bodies:
        incoming = class_row()
        for cell in range(phase, len(body) - 2, 3):
            outgoing = class_row()
            clauses.extend(triplet_clauses(
                incoming, [labels[label] for label in body[cell:cell + 3]], outgoing
            ))
            incoming = outgoing

    for cls, size in enumerate(sizes):
        cardinality = CardEnc.equals(
            lits=[row[cls] for row in labels], bound=size, vpool=pool, encoding=EncType.seqcounter
        )
        clauses.extend(cardinality.clauses)
    if sizes[0] == sizes[1]:
        for label, row in enumerate(labels):
            clauses.append([-row[1], *(earlier[0] for earlier in labels[:label])])
    return labels, clauses, pool.top


def ask(solver, assumptions, budget):
    while True:
        if process_time() >= budget:
            raise Capped
        solver.conf_budget(500)
        answer = solver.solve_limited(assumptions=assumptions)
        if process_time() >= budget:
            raise Capped
        if answer is not None:
            return answer


def find_chart(solver, labels, budget):
    if not ask(solver, [], budget):
        return None
    witness = set(solver.get_model())
    prefix, chosen = [], []
    for row in labels:
        witnessed_cls = next(c for c, var in enumerate(row) if var in witness)
        cls = witnessed_cls
        for c in range(witnessed_cls):
            if ask(solver, prefix + [row[c]], budget):
                witness = set(solver.get_model())
                cls = c
                break
        chosen.append(cls)
        prefix.append(row[cls])
    return chosen


def solve_phase(sizes, bodies, phase, budget):
    started = process_time()
    labels, clauses, variables = model(sizes, bodies, phase)
    with Cadical195(bootstrap_with=clauses) as solver:
        solver.configure({"seed": 67067})
        try:
            chart = find_chart(solver, labels, budget)
            status = "unsat" if chart is None else "sat"
        except Capped:
            chart, status = None, "unknown"
        out = {
            "phase": phase, "status": status, "variables": variables, "clauses": len(clauses),
            "cpu_seconds": process_time() - started, **solver.accum_stats(),
        }
        if chart is not None:
            out["chart"] = chart
        return out


def truth_table_check():
    rows = [tuple(range(a, a + 3)) for a in range(1, 16, 3)]
    clauses = triplet_clauses(rows[0], rows[1:4], rows[4])
    legal = 0
    for values in itertools.product(range(3), repeat=5):
        true = {row[value] for row, value in zip(rows, values)}
        cnf = all(any((var in true) if var > 0 else (-var not in true) for var in clause)
                  for clause in clauses)
        incoming, a, b, c, outgoing = values
        observed = {a, b, c}
        if len(observed) == 3:
            expected = incoming == outgoing
        elif len(observed) == 2:
            doubled = min((a, b, c), key=lambda x: -(a, b, c).count(x))
            expected = doubled == incoming and outgoing not in observed
        else:
            expected = False
        assert cnf == expected, values
        legal += cnf
    assert legal == 36
    return {"fully_assigned_transitions": 243, "legal_transitions": legal}


def worker():
    budget = float(sys.argv[1])
    resource.setrlimit(resource.RLIMIT_CPU, (math.ceil(budget), math.ceil(budget) + 1))
    data = json.load(sys.stdin)
    for phase in range(3):
        row = solve_phase(data["sizes"], data["bodies"], phase, budget)
        print(json.dumps(row), flush=True)
        if row["status"] != "unsat":
            break
    print(json.dumps({"cpu_seconds": process_time()}), flush=True)


if __name__ == "__main__":
    worker()
