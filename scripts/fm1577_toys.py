"""Finite formula checks over every permutation on 5, 6 and 7 cards."""
from itertools import permutations
from random import Random

from cg1426_pool import MeteredFormula, ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import LAWS, OUT, TOY_SEED, decrypt, encrypt, legal, replay, write
from fm1577_encoding import assumptions, build, keys, opening_root, witness
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE
from sc1409_sat import FixedValues


def packet(case):
    return dict(case.packet(), sites=case.readers, names=list(case.names.items()),
                moves=list(case.moves.items()))


def key_signature(key):
    return (tuple(key["q"]), tuple(map(tuple, key["T"])),
            tuple(map(tuple, key["plaintext"])))


def check_rows(n, readers, universe, law):
    case = LayoutCase(n, len(readers), {}, {}, [], [], "-", "-", readers)
    root = opening_root(case, law)["root_domains"]
    with Cadical300() as solver:
        _, moves = keys(MeteredFormula(solver), case, root, law)
        actual = []
        for letter, move in enumerate(moves):
            accepted = 0
            for row in universe:
                selected = [move.inverse[new].get((old + 1) % n, FALSE)
                            for new, old in enumerate(row)]
                expected = legal(row, letter, readers, law, n)
                assert solver.solve(assumptions=selected) == expected, (n, law, letter, row)
                accepted += expected
            actual.append(accepted)
    return actual


def check_transport(n, readers, universe, law, rng):
    a = len(readers)
    free = 1
    permitted = [[row for row in universe if legal(row, x, readers, law, n)] for x in range(a)]
    q = rng.sample(range(n), n)
    rows = [list(rng.choice(bank)) for bank in permitted]
    # Exercise transport both before and beyond the known prefix.
    bodies = [[1, 2, 1, 0, 1, 2, 0], [2, 1, 0, 2, 1, 0], [1, 0, 1, 2, 0, 1]]
    cipher = encrypt(bodies, q, rows, readers)
    q_open = sorted(rng.sample(range(n), 3))
    names = {slot: value for slot, value in enumerate(q) if slot not in q_open}
    pinned = {x: row for x, row in enumerate(rows) if x != free}

    # Find a legal replacement of one complete row that changes a known
    # emission. A literal one-cell change cannot preserve a permutation.
    bad = None
    for x, bank in enumerate(permitted):
        for alt in bank:
            if list(alt) == rows[x]:
                continue
            test = rows[:]
            test[x] = list(alt)
            if encrypt(bodies, q, test, readers) != cipher:
                bad = test
                break
        if bad is not None:
            break
    assert bad is not None
    changed = [(x, new) for x, (r, s) in enumerate(zip(rows, bad, strict=True))
               for new, (old, alt) in enumerate(zip(r, s, strict=True)) if old != alt]
    x, new = changed[0]
    one_cell = [row[:] for row in rows]
    one_cell[x][new] = bad[x][new]
    assert encrypt(bodies, q, one_cell, readers) != cipher or len(changed) > 1
    # Use a different, single changed coordinate if the first changed card
    # is not on an emitted path.
    if encrypt(bodies, q, one_cell, readers) == cipher:
        for x, new in changed:
            one_cell = [row[:] for row in rows]
            one_cell[x][new] = bad[x][new]
            if encrypt(bodies, q, one_cell, readers) != cipher:
                break
        else:
            raise AssertionError("No individually visible mutated cell")

    receipts = []
    for mode in ("full", "partial"):
        crib = bodies if mode == "full" else [body[:2] + [None] * (len(body) - 2) for body in bodies]
        case = LayoutCase(n, a, names, pinned, cipher, crib, "-", "-", readers)
        actual, oracle = set(), set()
        for placements in permutations(q[slot] for slot in q_open):
            guess = q[:]
            for slot, value in zip(q_open, placements, strict=True):
                guess[slot] = value
            for candidate in permitted[free]:
                trial = rows[:]
                trial[free] = list(candidate)
                text = decrypt(cipher, guess, trial, readers)
                if text is not None and all(
                        known is None or known == y
                        for body, given in zip(text, crib, strict=True)
                        for y, known in zip(body, given, strict=True)):
                    oracle.add(key_signature(dict(q=guess, T=trial, plaintext=text)))

        with CheckedCadical() as solver:
            pool = build(solver, case, law)
            values = ProjectedModel(FixedValues(solver))
            assert solver.solve(assumptions=assumptions(pool, q, rows))
            plant, _ = witness(pool, values)
            assert plant == dict(q=q, T=rows, plaintext=bodies)
            if mode == "full":
                # Release row pins so an alternate legal row is excluded by
                # emissions, not by the externally supplied row values.
                unpinned = LayoutCase(n, a, {}, {}, cipher, bodies, "-", "-", readers)
                with CheckedCadical() as controls:
                    full = build(controls, unpinned, law)
                    assert controls.solve(assumptions=assumptions(full, q, rows))
                    assert not controls.solve(assumptions=assumptions(full, q, bad))
                    assert not controls.solve(assumptions=assumptions(full, q, one_cell))
            while solver.solve():
                key, pushes = witness(pool, values)
                assert replay(packet(case), key, law) == len(bodies)
                signature = key_signature(key)
                assert signature not in actual
                actual.add(signature)
                pool.block(key, pushes)
            assert actual == oracle, (n, law, mode, len(actual), len(oracle))
        receipts.append(dict(mode=mode, keys=len(actual),
                             distinct_texts=len({key[2] for key in actual}),
                             brute_force_trials=6 * len(permitted[free])))
    return dict(cases=receipts, supplied_plants_sat=3, legal_changed_row_unsat=True,
                visible_single_cell_unsat=True, legal_replacement_cells=len(changed))


def main():
    rng = Random(TOY_SEED)
    results = []
    for n in (5, 6, 7):
        readers = [n * x // 3 for x in range(3)]
        universe = list(permutations(range(n)))
        for law in LAWS:
            rows = check_rows(n, readers, universe, law)
            transport = check_transport(n, readers, universe, law, rng)
            results.append(dict(cards=n, law=law, legal_rows=rows,
                                row_assignments_compared=len(universe) * len(readers), **transport))
    write(OUT / "TOYS.json", dict(status="PASS", seed=TOY_SEED, results=results))
    print("Passed 5-, 6- and 7-card row and transport checks.", flush=True)


if __name__ == "__main__":
    main()
