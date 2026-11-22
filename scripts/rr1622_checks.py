"""Exhaustively check the projected W4 keys, then count both production formulas."""
import ctypes
from pathlib import Path
import sys

from cf1617_toys import fingerprint, oracle, packet
from cg1426_pool import MeteredFormula, ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase, load_case
from fm1577_common import replay, write
from fm1577_encoding import MovePool, assumptions, build as stock_build, opening_root, witness
from lg1603_worker import restrict
from pysat.solvers import Cadical300
from rr1622_prefix import RowCadical, RowPool, build, row_plan
from sc1409_replay_sat import TRUE
from sc1409_sat import CountOnly, FixedValues, SEED


def as_case(source):
    return LayoutCase(**(source | dict(names=dict(source["names"]), moves=dict(source["moves"]))))


def keys(source, refined):
    case = as_case(source)
    constructor, builder = (RowCadical, build) if refined else (CheckedCadical, stock_build)
    found = set()
    with constructor() as solver:
        solver.configure({"seed": SEED})
        pool = builder(solver, case, "W4")
        solver.set_phases(pool.formula.phases)
        values = ProjectedModel(FixedValues(solver))
        while solver.solve():
            key, _ = witness(pool, values)
            assert replay(source, key, "W4") == len(case.crib)
            projected = fingerprint(key)
            assert projected not in found
            found.add(projected)
            keep = assumptions(pool, key["q"], key["T"])
            pool.formula.add(*(-lit for lit in keep if lit != TRUE))
        return found, getattr(pool, "restored", [])


def deck_pins(deck, arrangement):
    return [bit if glyph >> i & 1 else -bit
            for slot, glyph in enumerate(arrangement) for i, bit in enumerate(deck.bits(slot))]


def force_false_history(source, q, rows):
    case = as_case(source)
    with RowCadical() as solver:
        solver.configure({"seed": SEED})
        pool = build(solver, case, "W4")
        assert pool.plan["selected_rows"] == [1] and pool.plan["dormant_edges"] == 2
        fork = tuple(source["ciphertext"][1][:-1])
        departed = [child for _, child, row in pool.edges if row == 1]
        assert departed[0] == fork and sum(path[-2] == fork for path in pool.paths) == 2
        edge = next(i for i, (_, child, _) in enumerate(pool.edges) if child == fork)
        target = pool.decks[fork]
        fixed_key = assumptions(pool, q, rows)
        good = q.copy()
        for letter in case.crib[1][:-1]:
            rotated = good[1:] + good[:1]
            good = [rotated[old] for old in rows[letter]]
        wrong = good.copy()
        wrong[1], wrong[3] = wrong[3], wrong[1]  # reader sites 0 and 2 stay fixed
        repeated = good.copy()
        repeated[1] = repeated[3]  # both are outside the supplied observations
        assert not Cadical300.solve(solver, assumptions=fixed_key + deck_pins(target, repeated))
        assert Cadical300.solve(solver, assumptions=fixed_key + deck_pins(target, wrong))
        assert not solver.check() and pool.restored[0]["first_violated_edge"] == edge
        assert not solver.solve(assumptions=fixed_key + deck_pins(target, wrong))
        assert solver.solve(assumptions=fixed_key + deck_pins(target, good))
        key, _ = witness(pool, ProjectedModel(FixedValues(solver)))
        assert replay(source, key, "W4") == len(case.crib)
        return dict(restoration=pool.restored[0], candidates=solver.proposals, fork_observations=2,
                    duplicate_glyph="UNSAT before restoration",
                    false_deck=dict(sites_before=wrong, relaxed="SAT", restored="UNSAT"),
                    planted=dict(sites=good, restored="SAT", replayed_messages=len(case.crib)))


def finite_checks():
    q, q5 = [2, 0, 3, 1], [0, 2, 4, 1, 3]
    hold, cycle = [3, 0, 1, 2], [1, 2, 3, 0]
    fork = packet(q, [hold, cycle], [0, 2],
                  [[0]*25, [0]*5 + [1, 0], [0]*5 + [1, 1], [0]*7 + [1, 0]])
    multiple = packet(q, [cycle, hold], [0, 2], [[0], [1]])
    root_bad = packet(q, [cycle], [0], [[0, 0], [0]])
    root_bad["ciphertext"][1][0] = (root_bad["ciphertext"][1][0] + 1) % 4
    interior_bad = packet(q, [hold], [0], [[0, 0, 0, 0]])
    interior_bad["ciphertext"] = [[0, 1, 0, 2]]
    five = packet(q5, [list(range(5))], [0], [[0, 0, 0, 0], [0, 0]])
    cases = {"rare-four-cycle-fork": fork, "many-keys": multiple,
             "root-contradiction": root_bad, "interior-contradiction": interior_bad, "five-cards": five}
    results = {}
    for name, source in cases.items():
        count, expected = oracle(source)
        stock, _ = keys(source, False)
        refined, restores = keys(source, True)
        assert stock == expected == refined, name
        results[name] = dict(checked_keys=count, legal_keys=len(expected), restored_rows=restores)
        if "contradiction" in name:
            assert not expected
    assert opening_root(as_case(interior_bad), "W4")["status"] == "ROOT_COMPLETE"
    assert row_plan([(None, None, r) for r in [0]*9 + [1]*8 + [4, 3, 2]])["selected_rows"] == [2, 3]
    evidence = force_false_history(fork, q, [hold, cycle])
    return dict(cases=results, forced_refinement=evidence, tied_counts_order=[2, 3])


def census(path):
    case = load_case(path)
    root = opening_root(case, "W4")
    original = MovePool(MeteredFormula(CountOnly()), case, root, "W4")
    refined = RowPool(MeteredFormula(CountOnly()), case, root)
    assert original.names is not None and refined.names is not None
    baseline = original.formula.counts()
    initial = refined.formula.counts()
    transport = "prefix_transport"
    omitted = (original.formula.by_family[transport]["clauses"]
               - refined.formula.by_family[transport]["clauses"])
    assert omitted > 0 and initial["clauses"] < baseline["clauses"]
    plan = refined.plan
    assert 0 < plan["dormant_edges"] <= plan["selected_edges"] <= plan["cap"]
    assert original.topology["prefix_links"] - refined.topology["compact_direct_links"] == plan["dormant_edges"]
    cut_deck_clauses = refined.formula.by_family["cut_state_bijections"]["clauses"]
    return dict(stock=baseline, refine=initial, plan=plan, omitted_family_clauses=omitted,
                cut_state_bijection_clauses=cut_deck_clauses)


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, _deadline, fi, en = sys.argv[1:]
    output, fi, en = map(Path, (out, fi, en))
    restrict([output, output.with_suffix(".json.tmp"), fi, en])
    toys = finite_checks()
    write(output, dict(status="TOYS_PASS", toys=toys))
    write(output, dict(status="PASS", toys=toys, production={path.stem: census(path) for path in (fi, en)}))
