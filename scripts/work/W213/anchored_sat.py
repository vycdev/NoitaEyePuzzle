"""Different exact model: anchor each class at its first label in a fixed order."""
from argparse import ArgumentParser
from itertools import combinations
import json
from threading import Timer
import time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Glucose42

import audit


def decide(levels, classes, ceiling, size_cap, seconds, max_full=None):
    start = time.process_time()
    n = len(levels)
    # Strict-compatible pairs are rated only to order variables; the clauses
    # cover every possible class for this total order.
    order = sorted(range(n), key=lambda a: (sum(levels[a][b] <= 1 for b in range(n)), a))
    pool = IDPool()
    flags, used = [], []
    incoming = [[] for _ in range(n)]
    choices = {}
    with Glucose42() as sat:
        def card(xs, how, bound):
            if how == "atmost" and len(xs) <= bound:
                return
            formula = getattr(CardEnc, how)(xs, bound=bound, vpool=pool, encoding=EncType.seqcounter)
            sat.append_formula(formula.clauses)

        at_cap = []
        for j, a in enumerate(order):
            center = pool.id(("anchor", a))
            relaxed = pool.id(("relaxed", a))
            used.append(center)
            flags.append(relaxed)
            incoming[a].append(center)
            sat.add_clause([-relaxed, center])
            available = {}
            for b in order[j + 1:]:
                score = levels[a][b]
                if score > 2:
                    continue
                take = pool.id(("attach", a, b))
                available[b] = take
                incoming[b].append(take)
                sat.add_clause([-take, center])
                if score == 2:
                    sat.add_clause([-take, relaxed])
            for b, c in combinations(available, 2):
                score = levels[b][c]
                if score > 1:
                    clause = [-available[b], -available[c]]
                    if score == 2:
                        clause.append(relaxed)
                    sat.add_clause(clause)
            card(list(available.values()), "atmost", size_cap - 1)
            if max_full is not None and len(available) >= size_cap - 1:
                full = pool.id(("full", a))
                at_cap.append(full)
                if size_cap == 1:
                    sat.add_clause([-center, full])
                else:
                    formula = CardEnc.atmost(list(available.values()), bound=size_cap - 2,
                                             vpool=pool, encoding=EncType.seqcounter)
                    for clause in formula.clauses:
                        sat.add_clause([full, *clause])
            choices[a] = (center, available)
        for incident in incoming:
            card(incident, "equals", 1)
        card(used, "equals", classes)
        card(flags, "atmost", ceiling)
        if max_full is not None:
            card(at_cap, "atmost", max_full)

        remaining = seconds - (time.process_time() - start)
        if remaining <= 0:
            status = None
        else:
            watchdog = Timer(remaining, sat.interrupt)
            watchdog.daemon = True
            watchdog.start()
            try:
                status = sat.solve_limited(expect_interrupt=True)
            finally:
                watchdog.cancel()
                watchdog.join()
        partition = []
        if status:
            positive = {x for x in sat.get_model() if x > 0}
            partition = sorted(sorted([a] + [b for b, lit in available.items() if lit in positive])
                               for a, (center, available) in choices.items() if center in positive)
            assert len(partition) == classes and sorted(sum(partition, [])) == list(range(n))
        return {"solver_status": {True: "SAT", False: "UNSAT", None: "UNKNOWN"}[status],
                "partition": partition, "variables": pool.top, "clauses": sat.nof_clauses(),
                "stats": sat.accum_stats(), "cpu_seconds": time.process_time() - start}


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    parser.add_argument("--ceiling", type=int, choices=(3, 4), required=True)
    args = parser.parse_args()
    eye = json.loads((audit.OUT / "packet_eye.json").read_text())
    first = eye["decisions"][str(args.ceiling)]
    assert first["solver_status"] == "INFEASIBLE" and not first["bound_refutes"]
    bodies = audit.csv_bodies()
    grades, levels = audit.verify_packet(bodies, eye)
    assert grades[str(args.ceiling)] == "UNKNOWN"
    row = decide(levels, 27, args.ceiling, 5, 90)
    if row["partition"]:
        maxima = audit.replay_partition(bodies, row["partition"], 83, 27, 5)
        assert max(maxima) <= 2 and maxima.count(2) <= args.ceiling
    row.update({"utc": args.utc, "ceiling": args.ceiling})
    with (audit.OUT / f"anchored_eye_e{args.ceiling}.json").open("x", encoding="utf-8") as handle:
        json.dump(row, handle, sort_keys=True, indent=2)
        handle.write("\n")
    print(row["solver_status"], row["variables"], row["clauses"], row["cpu_seconds"], flush=True)


if __name__ == "__main__":
    main()
