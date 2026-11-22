"""Enumerate open and partially pinned toy keys for every restart variant."""
from itertools import permutations
from pathlib import Path
from random import Random
import sys

from cl1466_engine import LayoutCase
from fm1577_common import encrypt, legal, replay, write
from fm1577_toys import key_signature, packet
from wd1579_toys import oracle
from wt1586_worker import VARIANTS, engine, inspect, prepare

TOY_SEED = 1586007


def projected(case, variant):
    with engine(variant) as solver:
        pool, values, _ = prepare(solver, case, variant)
        actual, candidates = set(), 0
        while solver.solve():
            candidates += 1
            key = inspect(pool, values, variant == "lazy")
            if key is None:
                continue
            assert replay(packet(case), key, "W4") == len(case.ciphertext)
            signature = key_signature(key)
            assert signature not in actual
            actual.add(signature)
            pushes = [[None] * case.n for _ in key["T"]]
            for push, row in zip(pushes, key["T"], strict=True):
                for new, old in enumerate(row):
                    push[(old + 1) % case.n] = new
            pool.block(key, pushes)
        return actual, dict(candidates=candidates, projected_keys=len(actual),
                            refines=len(pool.rounds) if variant == "lazy" else None,
                            sparse_suffix=variant == "lazy" and pool.port_rows is not None)


def open_case(n, bank, rng):
    # A complete orbit fixes q given T. Enumerate every legal T and construct
    # the only q that can follow its orbit, checking the observed cycle.
    reset = rng.sample(range(n), n)
    text = [[0] * (2 * n + 1)]
    cipher = encrypt(text, reset, [list(range(n))], [0])
    actual = set()
    for row in bank:
        deck = [None] * n
        slot = 0
        for glyph in cipher[0][:n]:
            if deck[slot] is not None:
                break
            deck[slot] = glyph
            slot = (row[slot] + 1) % n
        else:
            assert slot == 0
            key = dict(q=deck, T=[row], plaintext=text)
            assert replay(packet(LayoutCase(n, 1, {}, {}, cipher, text, "-", "-", [0])), key, "W4") == 1
            actual.add(key_signature(key))
    case = LayoutCase(n, 1, {}, {}, cipher, text, "-", "-", [0])
    return ("open", case, actual, len(bank))


def trials(n, rng):
    readers = [n * x // 3 for x in range(3)]
    universe = list(permutations(range(n)))
    bank = [list(row) for row in universe if legal(row, 0, readers, "W4", n)]
    yield open_case(n, bank, rng)
    rows = rng.choices(bank, k=3)
    reset = rng.sample(range(n), n)
    holes = sorted(rng.sample(range(n), 3))
    names = {j: value for j, value in enumerate(reset) if j not in holes}
    moves = {0: rows[0], 2: rows[2]}
    choices = []
    for allowed in permutations(reset[j] for j in holes):
        q = reset[:]
        for j, value in zip(holes, allowed, strict=True):
            q[j] = value
        choices.extend((q, [rows[0], row, rows[2]]) for row in bank)
    text = [[0, 2, 1, 0, 1, 2, 1, 1, 0, 1, 2],
            [0, 2, 0, 2, 1, 0, 1, 2, 1, 0],
            [1, 0, 1, 2, 0, 2, 0, 1, 1, 0]]
    cipher = encrypt(text, reset, rows, readers)
    for mode in ("full", "partial"):
        crib = text if mode == "full" else [line[:6] + [None] * (len(line) - 6) for line in text]
        case = LayoutCase(n, 3, names, moves, cipher, crib, "-", "-", readers)
        expected = oracle(case, choices)
        assert key_signature(dict(q=reset, T=rows, plaintext=text)) in expected
        yield (mode, case, expected, len(choices))
        for glyph in range(n):
            changed = [line[:] for line in cipher]
            if glyph == changed[0][-1]:
                continue
            changed[0][-1] = glyph
            mutant = LayoutCase(n, 3, names, moves, changed, crib, "-", "-", readers)
            if not oracle(mutant, choices):
                yield (f"{mode}-mutation", mutant, set(), len(choices))
                break
        else:
            raise AssertionError("No unsatisfiable one-position toy mutation")


def main(output):
    rng = Random(TOY_SEED)
    results = []
    for n in (5, 6, 7):
        for label, case, expected, count in trials(n, rng):
            stats = {}
            for variant in VARIANTS:
                found, stats[variant] = projected(case, variant)
                assert found == expected, (n, label, variant, len(found), len(expected))
            results.append(dict(cards=n, case=label, oracle_trials=count, oracle_keys=len(expected),
                                variants=stats))
    assert any(row["variants"]["lazy"]["sparse_suffix"] for row in results)
    write(output, dict(status="PASS", seed=TOY_SEED, cases=results, comparisons=len(results) * len(VARIANTS)))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
