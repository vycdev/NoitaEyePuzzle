"""Exhaust W4 move rows and reset names on short known-text practice cases."""
from itertools import permutations, product
from random import Random

from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import awake, encrypt, replay
from fm1577_encoding import assumptions, build, witness
from lf1458_family import family
from sc1409_sat import FixedValues
from wr1580_pins import stamp
from wr1580_refute import refute

SEED = 1580007


def brute(n, layouts, bodies, cipher, legal_rows):
    a = len(layouts[0])
    assert a == 2
    results = []
    for sites in layouts:
        keys = set()
        for moves in product(legal_rows, repeat=a):
            names = [-1] * n
            taken = [-1] * n
            consistent = True
            for text, line in zip(bodies, cipher, strict=True):
                deck = tuple(range(n))
                for x, glyph in zip(text, line, strict=True):
                    slot = deck[sites[x]]
                    if names[slot] not in (-1, glyph) or taken[glyph] not in (-1, slot):
                        consistent = False
                        break
                    names[slot], taken[glyph] = glyph, slot
                    deck = tuple(deck[src] for src in moves[x][1])
                if not consistent:
                    break
            if consistent:
                blank = [slot for slot, glyph in enumerate(names) if glyph == -1]
                for order in permutations(glyph for glyph, slot in enumerate(taken) if slot == -1):
                    for slot, glyph in zip(blank, order, strict=True):
                        names[slot] = glyph
                    keys.add((tuple(names), tuple(row for row, _ in moves)))
        results.append(keys)
    return results


def exact(case):
    observed = set()
    with CheckedCadical() as solver:
        pool = build(solver, case, "W4")
        values = ProjectedModel(FixedValues(solver))
        while solver.solve():
            key, _ = witness(pool, values)
            packet = case.packet() | dict(sites=case.readers, moves=[], names=[])
            assert replay(packet, key, "W4") == len(case.ciphertext)
            signature = tuple(key["q"]), tuple(map(tuple, key["T"]))
            assert signature not in observed
            observed.add(signature)
            pool.formula.add(*(-lit for lit in assumptions(pool, key["q"], key["T"])))
    return observed


def main():
    stamp("STAGE1_START", status="RUNNING")
    rng = Random(SEED)
    cases = []
    for n in (5, 6, 7):
        universe = [t for t in permutations(range(n)) if sum(i != v for i, v in enumerate(t)) <= 4]
        moves = [(t, tuple((src+1) % n for src in t)) for t in universe]
        layouts = [sites for sites in ((0, 1), (0, 2), (0, n-1))
                   if sites in {item["readers"] for item in family(n, 2)}]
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
            oracle = brute(n, layouts, text, ciphertext, moves)
            rows_checked = []
            for sites, expected in zip(layouts, oracle, strict=True):
                case = LayoutCase(n, 2, {}, {}, ciphertext, text, "-", "-", list(sites))
                root = refute(case, awake()+35)
                assert root["status"] != "UNSAT" or not expected, (n, sites, root)
                assert exact(case) == expected, (n, sites, len(expected))
                rows_checked.append(dict(sites=sites, key_count=len(expected), refuter=root))
            cases.append(dict(cards=n, kind=label, legal_moves_per_row=len(universe),
                              row_pairs=len(layouts)*len(moves)**2, layouts=rows_checked))
            print(n, label, [len(keys) for keys in oracle], flush=True)
    assert sum(sum(row["key_count"] > 0 for row in case["layouts"]) >= 2 for case in cases) >= 2
    assert any(row["refuter"]["status"] == "UNSAT" for case in cases for row in case["layouts"])
    stamp("TOYS", status="PASS", seed=SEED, cases=cases)


if __name__ == "__main__":
    main()
