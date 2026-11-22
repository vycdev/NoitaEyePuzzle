"""Compare deferred and eager practice-key sets to independent enumeration."""
from itertools import permutations
from random import Random

from cg1426_pool import ProjectedModel
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import awake, decrypt, encrypt, legal, read, replay, utc, write
from fm1577_encoding import build, witness
from fm1577_toys import key_signature, packet
from pysat.solvers import Cadical300
from sc1409_sat import FixedValues
from wd1579_lazy import LazyMovePool
from wd1579_pins import OUT

SEED = 1579007


def oracle(case, candidates):
    result = set()
    for q, rows in candidates:
        text = decrypt(case.ciphertext, q, rows, case.readers)
        if text is not None and all(known is None or known == x
                                    for body, crib in zip(text, case.crib, strict=True)
                                    for x, known in zip(body, crib, strict=True)):
            result.add(key_signature(dict(q=q, T=rows, plaintext=text)))
    return result


def projected(case, law, lazy):
    constructor = Cadical300 if lazy else CheckedCadical
    with constructor() as solver:
        pool = LazyMovePool(solver, case, law) if lazy else build(solver, case, law)
        values = ProjectedModel(FixedValues(solver))
        initial, candidates, actual = pool.formula.clauses, 0, set()
        while solver.solve():
            candidates += 1
            key = pool.check(values) if lazy else witness(pool, values)[0]
            if key is None:
                continue
            assert replay(packet(case), key, law) == len(case.ciphertext)
            signature = key_signature(key)
            assert signature not in actual
            actual.add(signature)
            pushes = [[None] * case.n for _ in key["T"]]
            for push, row in zip(pushes, key["T"], strict=True):
                for new, old in enumerate(row):
                    push[(old + 1) % case.n] = new
            pool.block(key, pushes)
        stats = dict(initial=initial, keys=len(actual), candidates=candidates)
        if lazy:
            stats.update(rounds=len(pool.rounds), eager=pool.eager_counts,
                         copies=sum(row["copies"] for row in pool.rounds),
                         clauses_added=sum(row["clauses"] for row in pool.rounds),
                         used_sparse_suffix=pool.port_rows is not None)
        return actual, stats


def trials(n, law, rng):
    readers = [n * x // 3 for x in range(3)]
    universe = list(permutations(range(n)))
    banks = [[list(row) for row in universe if legal(row, letter, readers, law, n)]
             for letter in range(3)]
    rows = [rng.choice(bank) for bank in banks]
    q = rng.sample(range(n), n)
    holes = sorted(rng.sample(range(n), 3))
    names = {j: value for j, value in enumerate(q) if j not in holes}
    moves = {0: rows[0], 2: rows[2]}
    choices = []
    for allowed in permutations(q[j] for j in holes):
        reset = q[:]
        for j, value in zip(holes, allowed, strict=True):
            reset[j] = value
        choices.extend((reset, [rows[0], row, rows[2]]) for row in banks[1])

    text = [[0, 2, 1, 0, 1, 2, 1, 1, 0, 1, 2],
            [0, 2, 0, 2, 1, 0, 1, 2, 1, 0],
            [1, 0, 1, 2, 0, 2, 0, 1, 1, 0]]
    cipher = encrypt(text, q, rows, readers)
    checks = []
    for mask in ("full", "partial"):
        crib = text if mask == "full" else [body[:6] + [None] * (len(body)-6) for body in text]
        pristine = LayoutCase(n, 3, names, moves, cipher, crib, "-", "-", readers)
        expected = oracle(pristine, choices)
        assert key_signature(dict(q=q, T=rows, plaintext=text)) in expected
        # Preserve the openings while finding a zero-solution end perturbation.
        negative = None
        for line, body in enumerate(cipher):
            for glyph in range(n):
                if glyph != body[-1]:
                    changed = [part[:] for part in cipher]
                    changed[line][-1] = glyph
                    bad = LayoutCase(n, 3, names, moves, changed, crib, "-", "-", readers)
                    if not oracle(bad, choices):
                        negative = bad
                        break
            if negative is not None:
                break
        assert negative is not None
        for label, case, expected_keys in (("plant", pristine, expected), ("mutation", negative, set())):
            eager, eager_stats = projected(case, law, False)
            deferred, deferred_stats = projected(case, law, True)
            assert eager == deferred == expected_keys, (n, law, mask, label)
            checks.append(dict(cards=n, law=law, mask=mask, case=label,
                               brute_force_trials=len(choices), oracle_keys=len(expected_keys),
                               eager=eager_stats, deferred=deferred_stats))
    return checks


def main():
    started = awake()
    start = read(OUT / "START.json")
    assert started-start["start_awake"] < start["hard_awake_seconds"]
    rng = Random(SEED)
    cases = [case for n in (5, 6, 7) for law in ("W4", "free") for case in trials(n, law, rng)]
    assert any(case["deferred"]["used_sparse_suffix"] for case in cases)
    write(OUT / "TOYS.json", dict(status="PASS", seed=SEED, utc=utc(), cases=cases,
                                 total_keys=sum(case["oracle_keys"] for case in cases),
                                 trials=sum(case["brute_force_trials"] for case in cases),
                                 awake_seconds=awake()-started))
    print("Toy exactness passed:", len(cases), "cases.", flush=True)


if __name__ == "__main__":
    main()
