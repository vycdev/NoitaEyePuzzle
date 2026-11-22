"""Exhaust the step 1580 toy cases independently of each SAT remedy."""
from itertools import permutations
from pathlib import Path
from random import Random
import sys

from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase, load_case
from fm1577_common import awake, encrypt, replay, write
from fm1577_encoding import assumptions, build, opening_root, witness
from fm1577_worker import limit_reads
from lf1458_family import family
from sc1409_sat import FixedValues
import wl1585_coordinates as coordinates
from wl1585_facts import add_facts
from wl1585_runtime import setup
from wr1580_toys import SEED, brute


def exact(case, variant):
    observed = set()
    facts = {}
    with CheckedCadical() as solver:
        if variant == "R1":
            pool, mapping = coordinates.build(solver, case)
        else:
            root = opening_root(case, "W4")
            pool, mapping = build(solver, case, "W4", root), None
            if solver.propagate()[0] and pool.names is not None:
                facts, _ = add_facts(solver, pool, root, awake()+35)
                assert facts["refuter_status"] != "CAPPED"
        values = ProjectedModel(FixedValues(solver))
        while solver.solve():
            key, _ = witness(pool, values)
            if mapping is not None:
                key = coordinates.in_original(key, mapping)
                selected = coordinates.assumptions(pool, key, mapping)
            else:
                selected = assumptions(pool, key["q"], key["T"])
            packet = case.packet() | dict(sites=case.readers, moves=case.moves.items(), names=case.names.items())
            assert replay(packet, key, "W4") == len(case.ciphertext)
            signature = tuple(key["q"]), tuple(map(tuple, key["T"]))
            assert signature not in observed and -1 not in selected
            observed.add(signature)
            pool.formula.add(*(-lit for lit in selected))
    return observed, facts


def exhaustive(variant):
    rng = Random(SEED)
    cases = []
    for n in (5, 6, 7):
        universe = [row for row in permutations(range(n)) if sum(i != old for i, old in enumerate(row)) <= 4]
        moves = [(row, tuple((src+1) % n for src in row)) for row in universe]
        all_sites = {item["readers"] for item in family(n, 2)}
        layouts = [sites for sites in ((0, 1), (0, 2), (0, n-1)) if sites in all_sites]
        assert len(layouts) == 3
        q = rng.sample(range(n), n)
        rows = [list(range(n)) for _ in range(2)] if n <= 6 else [rng.choice(universe) for _ in range(2)]
        text = [[rng.randrange(2) for _ in range(2*n+2)] for _ in range(4)]
        cipher = encrypt(text, q, rows, layouts[0])
        trials = [("plant", cipher)]
        if n == 7:
            conflict = [line[:] for line in cipher]
            conflict[0][0] = (conflict[0][0]+1) % n
            trials.append(("changed_first_glyph", conflict))
        for label, ciphertext in trials:
            oracles = brute(n, layouts, text, ciphertext, moves)
            checks = []
            for sites, expected in zip(layouts, oracles, strict=True):
                case = LayoutCase(n, 2, {}, {}, ciphertext, text, "-", "-", list(sites))
                found, facts = exact(case, variant)
                assert found == expected, (variant, n, sites, len(found), len(expected))
                checks.append(dict(sites=sites, keys=len(found), facts=facts))
            cases.append(dict(cards=n, kind=label, row_pairs=len(layouts)*len(moves)**2, layouts=checks))
            if label == "plant":
                # The original planted layout makes this restricted subset nonempty.
                sites, expected = layouts[0], oracles[0]
                fixed = {(reset, rows_) for reset, rows_ in expected
                         if reset[1] == q[1] and rows_[0] == tuple(rows[0])}
                case = LayoutCase(n, 2, {1: q[1]}, {0: list(rows[0])}, cipher, text, "-", "-", list(sites))
                found, facts = exact(case, variant)
                assert found == fixed and fixed
                cases.append(dict(cards=n, kind="fixed_name_and_move", row_pairs=0,
                                  layouts=[dict(sites=sites, keys=len(found), facts=facts)]))
    return cases


if __name__ == "__main__":
    setup()
    variant, packet, output, _, _ = sys.argv[1:]
    packet, output = Path(packet), Path(output)
    limit_reads([packet, output, output.with_suffix(".json.tmp")])
    cases = exhaustive(variant)
    order = coordinates.audit_order(load_case(packet)) if variant == "R1" else None
    write(output, dict(status="PASS", variant=variant, cases=cases, ordering_audit=order,
                       base_trials=sum(len(row["layouts"]) for row in cases if row["row_pairs"]),
                       base_keys=sum(item["keys"] for row in cases if row["row_pairs"] for item in row["layouts"]),
                       row_pairs=sum(row["row_pairs"] for row in cases)))
