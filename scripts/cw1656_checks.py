"""Audit the scheduler on the step 1655 literal practice suite."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import sys

from pysat.solvers import Cadical300

from cf1583_worker import transfer
from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from cu1651_checks import PlainGlucose
from cw1655_worker import condition, coordinates, lookahead, partition, prepare
from cw1656_worker import configure_worker, leaf_order, schedule, split_flags, timed_solver
from fm1577_common import awake, read, replay, write
from fm1577_encoding import witness
from fm1577_toys import key_signature, packet
from sc1409_sat import FixedValues, SEED
from we1647_checks import fixtures, literal_candidates
from wf1635_checks import oracle, physical_decode, physical_encode
from wf1635_search import move_width


def timeout_check(bridge):
    pigeons, holes = 11, 10
    gate = pigeons * holes + 1
    clauses = [[-gate, *range(i * holes + 1, (i + 1) * holes + 1)] for i in range(pigeons)]
    clauses.extend([-gate, -(i * holes + h), -(j * holes + h)]
                   for i, j in combinations(range(pigeons), 2) for h in range(1, holes + 1))
    with Cadical300(bootstrap_with=clauses) as solver, timed_solver(solver, bridge) as (limit, hit):
        started = awake()
        limit(started + .02)
        solver.conf_budget(1_000_000)
        assert solver.solve_limited(assumptions=[gate]) is None and hit()
        seconds = awake() - started
        limit(awake() + 5)
        assert solver.solve(assumptions=[-gate]) is True and not hit()
    return dict(deadline=.02, observed_seconds=seconds, resumed=True)


def check_case(case, freeze, deadline, bridge, fixed=None, all_leaves=False):
    data = packet(case)
    candidates = literal_candidates(case)
    expected = oracle(case, candidates)
    with CheckedCadical() as solver:
        solver.configure({"seed": SEED})
        pool, opening = prepare(solver, case)
        frequency = Counter(x for body in case.crib for x in body)
        letters = sorted(frequency, key=lambda x: (-frequency[x], x))[:3]
        plan = fixed
        if plan is None:
            plan = (lookahead(solver, pool, letters, freeze["split_settings"])[0]
                    if pool.names is not None and solver.propagate()[0] else [])
        flags, remaining, _, _, _ = partition(solver, pool, opening, letters, plan)
        leaves = list(product((0, 1), repeat=len(flags)))
        # Include an unfiltered subset in the supplemental case so the
        # scheduler itself must learn and close genuine empty leaves.
        selected = leaf_order(plan, leaves if all_leaves else remaining or leaves)[::2]
        selected_set = set(selected)
        values = ProjectedModel(FixedValues(solver))
        recovered = {bits: {} for bits in selected}
        record = {}

        def accept(bits):
            key = witness(pool, values)[0]
            signature = key_signature(key)
            assert signature not in recovered[bits]
            assert replay(data, key, "W5") == len(case.ciphertext)
            assert physical_encode(key["plaintext"], key["q"], key["T"], case.readers) == case.ciphertext
            assert physical_decode(case, key["q"], key["T"]) == key["plaintext"]
            recovered[bits][signature] = key
            pool.formula.add(*(-lit for lit in transfer(pool, key)))
            return False

        status = schedule(solver, pool, flags, selected, freeze["allowances"],
                          freeze["split_settings"]["conflict_ladder"], bridge, deadline,
                          accept, record.update)
        assert status == "UNSAT" and not record["open_leaves"]

    literal = {bits: set() for bits in selected}
    for key in expected:
        bits = tuple(int(key[1][x][site] != site) for x, site in coordinates(plan))
        if bits in selected_set:
            literal[bits].add(key)
    assert all(set(recovered[bits]) == literal[bits] for bits in selected)
    closed = {bits for proof in record["proofs"] for bits in proof["leaves"]}
    assert closed == selected_set
    for bits in selected:
        assert awake() < deadline
        # Each leaf gets a new Glucose instance with the original formula.
        # For a leaf that returned models also check exhaustion after blocking
        # just those literal keys. Empty leaves have no extra clauses.
        with PlainGlucose() as independent:
            pool, _ = prepare(independent, case)
            for key in recovered[bits].values():
                pool.formula.add(*(-lit for lit in transfer(pool, key)))
            assumptions = condition(split_flags(pool, plan), bits)
            assert independent.solve(assumptions=assumptions) is False

    count = sum(map(len, literal.values()))
    return dict(plan=plan, selected_leaves=len(selected), literal_candidates=len(candidates),
                projected_keys=count, omitted_keys=len(expected)-count,
                independent_empty_leaves=sum(not models for models in literal.values()),
                independent_exhausted_after_models=sum(bool(models) for models in literal.values()),
                scheduler_rounds=record["rounds"])


def run(output, deadline, frozen, bridge):
    configure_worker([frozen, bridge, output, output.with_suffix(".json.tmp")])
    freeze = read(frozen)
    timer = timeout_check(bridge)
    results = {}
    with move_width(5):
        for tag, case in fixtures():
            assert awake() < deadline
            fixed = results["five-cycle"]["plan"] if tag == "shuffle" else None
            results[tag] = check_case(case, freeze, deadline, bridge, fixed)
        n = 6
        case = LayoutCase(n, 1, dict(enumerate(range(n))), {}, [[0]], [[0]], "-", "-", [0])
        fixed = [dict(letter=0, site=site, propagated=[0, 0]) for site in range(n)]
        results["six-flag-row"] = check_case(case, freeze, deadline, bridge, fixed, all_leaves=True)
    assert sum(row["omitted_keys"] for row in results.values()) > 0
    assert sum(row["independent_empty_leaves"] for row in results.values()) > 0
    write(output, dict(status="PASS", timeout=timer, cases=results))


if __name__ == "__main__":
    out, stop, frozen, bridge = sys.argv[1:]
    run(Path(out), float(stop), Path(frozen), Path(bridge))
