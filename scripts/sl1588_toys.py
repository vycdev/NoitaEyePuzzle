"""Compare projected W4 keys on 5–7 cards with two independent oracles."""
from itertools import permutations, product
from random import Random

import fm1577_encoding as eager
from ck1571_transport import CheckedCadical
from cl1466_engine import LayoutCase
from fm1577_common import encrypt, replay
from fm1577_toys import key_signature, packet
from pysat.solvers import Cadical300
from sl1588_encoding import Endpoints, SlotEncoding, SlotFormula, VARIANTS


def row_bank(n):
    return [row for row in permutations(range(n)) if sum(p != q for p, q in enumerate(row)) <= 4]


def row_sets(n, bank):
    case = LayoutCase(n, 1, {}, {}, [], [], "-", "-", [0])
    with Cadical300() as solver:
        f = SlotFormula(solver)
        row = Endpoints(f, n)
        actual = set()
        while solver.solve():
            found = row.model_row(set(solver.get_model()))
            actual.add(tuple(found))
            f.add(*(-lit for lit in row.assumptions(found)))
        assert actual == set(bank), ("row bank", n, actual ^ set(bank))
    with CheckedCadical() as solver:
        pool = eager.build(solver, case, "W4")
        for row in permutations(range(n)):
            units = eager.assumptions(pool, list(range(n)), [row])
            expected = sum(p != q for p, q in enumerate(row)) <= 4
            assert solver.solve(assumptions=units) == expected, ("eager row", n, row)
    return len(bank)


def enumerate_keys(case, variant):
    solver = CheckedCadical() if variant == "eager" else Cadical300()
    keys = set()
    with solver:
        pool = eager.build(solver, case, "W4") if variant == "eager" else SlotEncoding(solver, case, variant)
        while solver.solve():
            model = set(solver.get_model())
            if variant == "eager":
                key, _ = eager.witness(pool, model)
                units = eager.assumptions(pool, key["q"], key["T"])
            else:
                key = pool.witness(model)
                units = pool.assumptions(key["q"], key["T"])
            assert replay(packet(case), key, "W4") == len(case.crib)
            signature = key_signature(key)
            assert signature not in keys
            keys.add(signature)
            pool.formula.add(*(-lit for lit in units))
    return keys


def brute(case, bank):
    keys, trials = set(), 0
    free = set(range(case.n)) - set(case.names.values())
    for fillers in permutations(sorted(free)):
        choices = iter(fillers)
        reset = [case.names[p] if p in case.names else next(choices) for p in range(case.n)]
        for rows in product(*((case.moves[x],) if x in case.moves else bank for x in range(case.a))):
            trials += 1
            if encrypt(case.crib, reset, rows, case.readers) == case.ciphertext:
                keys.add(key_signature(dict(q=reset, T=rows, plaintext=case.crib)))
    return keys, trials


def check(n, rng):
    bank = row_bank(n)
    size = row_sets(n, bank)
    readers = [0, n // 2, n - 1]
    checks = []
    for sample in range(4):
        q = rng.sample(range(n), n)
        rows = [list(rng.choice(bank)) for _ in readers]
        text = [[1, 0, 2, 1, 1, 0], [1, 0, 1, 2, 0], [2, 1, 0, 1, 1]]
        cipher = encrypt(text, q, rows, readers)
        if sample == 1:
            # Leave letter 2 unused to exercise every legal completion.
            text = [[1, 0, 1, 1, 0], [1, 0, 0, 1], [0, 1, 0]]
            cipher = encrypt(text, q, rows, readers)
        if sample == 2:
            # The two openings share a transition but disagree on its result.
            cipher[1][1] = (cipher[1][1] + 1) % n
        if sample == 3:
            for attempt in range(n - 1):
                cipher[2][-1] = (cipher[2][-1] + 1) % n
                open_slots = {0, n // 2, n - 1}
                names = {i: glyph for i, glyph in enumerate(q) if i not in open_slots}
                case = LayoutCase(n, 3, names, {i: row for i, row in enumerate(rows)},
                                  cipher, text, "-", "-", readers)
                if not brute(case, bank)[0]:
                    break

        open_slots = {0, n // 2, n - 1}
        names = {i: glyph for i, glyph in enumerate(q) if i not in open_slots}
        free_rows = {0, 2} if n == 5 and sample == 0 else {2}
        if sample == 3:
            free_rows = set()
        pinned = {x: row for x, row in enumerate(rows) if x not in free_rows}
        case = LayoutCase(n, 3, names, pinned, cipher, text, "-", "-", readers)
        expected, trials = brute(case, bank)
        assert bool(expected) == (sample < 2), ("toy expected SAT", n, sample)
        for variant in (*VARIANTS, "eager"):
            actual = enumerate_keys(case, variant)
            assert actual == expected, (variant, n, sample, sorted(actual ^ expected)[:1])
        checks.append(dict(sample=sample, keys=len(expected), trials=trials))
    return dict(cards=n, legal_rows=size, queries=checks)


def run():
    rng = Random(1588007)
    return [check(n, rng) for n in (5, 6, 7)]
