"""Check the exact covering partition and full legal keys on small practice decks."""

from time import process_time

from pysat.solvers import Cadical300

from ds1484_checks import signature
from fm1577_encoding import opening_root
from ft1578_runtime import awake, write
from hr1677_activity import telemetry
from hr1677_common import BRIDGE, POLICY, frequency, planted_literals
from hr1677_diagnostic import slice_solve
from hr1677_split import RowPartition, order_rows
from pc1675_checks import fixtures, impossible_shuffle
from sp1665_checks import literal, packet
from sp1665_search import Piece, extract, model_values, prefix_case, stock


def check(full, guard, rooted):
    crop = prefix_case(full)
    root = opening_root(crop, "L1249")
    expected, checked = literal(full, crop)
    actual, applied = {}, []
    exact_full = {key: text for key, text in expected.items() if text is not None}
    with Cadical300() as solver:
        pool, types = stock(solver, crop, root)
        values = model_values(solver)
        split = RowPartition(solver, pool, types, POLICY, guard)
        if rooted:
            split.partition()
        else:
            parent = Piece((0,), (), status="terminal")
            split.roots, split.pieces[parent.path] = [parent.path], parent
            split.queue.append(parent.path)
        for piece in split.frontier():
            parent = split.pieces[tuple(piece["path"])]
            if parent.status not in {"open", "terminal"}:
                continue
            okay, trail = split.propagate(parent.literals)
            if not okay:
                # A previous probe can strengthen the shared tiny formula.
                parent.status = "propagation"
                split.proofs["propagation"] += 1
                continue
            fixed = {abs(lit) for lit in (*parent.literals, *trail)}
            with telemetry(solver, BRIDGE, pool, types, fixed, learn=True) as (arm, _, counts):
                arm(guard())
                # A miniature activity sample retains the same score and tie rule.
                verdict = slice_solve(solver, pool, parent.literals)
                score = counts()["unforced_literals_by_row"]
            if verdict is False:
                split.close(parent)
                continue
            result = split.split_row(parent, order_rows(types, frequency(crop), score))
            if result["row"] is not None:
                applied.append(result)

        # Independent coverage check BEFORE any blocking clauses can hide overlap.
        live = split.frontier()
        for q, rows in expected:
            truth = dict(q=q, T=rows)
            lits = planted_literals(pool, types, truth)
            matches = [piece for piece in live if set(piece["literals"]) <= lits]
            assert len(matches) == 1, "row re-split lost or duplicated a legal prefix key"
            path = tuple(matches[0]["path"])
            plan = split.plans.get(path[:-1])
            if isinstance(plan, dict):
                first = [i for i, old in enumerate(rows[plan["letter"]]) if i != old]
                arm = plan["arms"][path[-1]]
                assert (arm["width"], arm["first"]) == (len(first), min(first, default=None))

        def accept(_):
            key, pushes, text = extract(pool, packet(full), values)
            sig = signature(key["q"], key["T"])
            assert sig not in actual
            actual[sig] = tuple(map(tuple, text)) if text is not None else None
            pool.block(key, pushes)
            return False

        with telemetry(solver, BRIDGE, pool, types) as (arm, stopped, _):
            arm(guard())
            while split.queue:
                guard()
                assert not split.visit(accept, lambda: bool(stopped()))
        stats = split.snapshot()
        assert stats["root_open"] == stats["leaf_open"] == 0
    assert actual == expected, "split and literal prefix enumeration differ"
    assert {key: text for key, text in actual.items() if text is not None} == exact_full
    return dict(cards=full.n, supplied=sum(map(len, crop.crib)), literal_candidates=checked,
                prefix_keys=len(expected), legal_full_keys=len(exact_full), rooted=rooted,
                distinct_texts=len(set(exact_full.values())), row_resplits=len(applied),
                row_children=sum(r["arms"] for r in applied),
                row_propagation_closed=sum(r["propagation_closed"] for r in applied),
                split=stats, row_choices=applied)


def main(output, end):
    began, cpu = awake(), process_time()

    def guard():
        if awake() >= end:
            raise TimeoutError("Tiny practice exactness timeout")
        return end

    cases = []
    impossible = 0
    for i, full in enumerate(fixtures()):
        for rooted in (False, True):
            cases.append(dict(index=i, kind="plant", **check(full, guard, rooted)))
        if impossible < 2:
            changed, swap = impossible_shuffle(full, prefix_case(full), guard)
            if changed is not None:
                for rooted in (False, True):
                    row = check(changed, guard, rooted)
                    assert row["prefix_keys"] > 0 and row["legal_full_keys"] == 0
                    cases.append(dict(index=i, kind="impossible_shuffle", swap=swap, **row))
                impossible += 1
    assert impossible == 2
    unique = [row for row in cases if not row["rooted"]]
    totals = {k: sum(row[k] for row in unique) for k in
              ("literal_candidates", "prefix_keys", "legal_full_keys", "distinct_texts")}
    across = {k: sum(row[k] for row in cases) for k in ("row_resplits", "row_children", "row_propagation_closed")}
    assert across["row_resplits"] and across["row_propagation_closed"]
    write(output, dict(status="PASS", plants=8, impossible_shuffles=2, schedule_checks=len(cases),
                       totals=totals, partition_totals=across, cases=cases, seconds=awake()-began,
                       cpu_seconds=process_time()-cpu))


if __name__ == "__main__":
    import sys
    main(sys.argv[1], float(sys.argv[2]))
