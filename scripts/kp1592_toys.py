"""Compare complete projected key sets to exhaustive physical W4 toys."""
from itertools import permutations, product
from random import Random

from cl1466_engine import LayoutCase
from fm1577_common import encrypt, replay
from fm1577_toys import key_signature, packet
from kp1592_arms import ARMS, TOY_SEED, add_arm, canonicalize, clues, supplied_letters
from pysat.solvers import Cadical300
from sl1588_encoding import SlotEncoding
from sl1588_toys import row_bank


def brute(case, bank):
    open_slots = sorted(set(range(case.n)) - case.names.keys())
    free_glyphs = sorted(set(range(case.n)) - set(case.names.values()))
    reset = [case.names.get(p, -1) for p in range(case.n)]
    rows = [([tuple(case.moves[x])] if x in case.moves else bank) for x in range(case.a)]
    found, trials = set(), 0
    for placement in permutations(free_glyphs):
        for p, glyph in zip(open_slots, placement, strict=True):
            reset[p] = glyph
        for candidate in product(*rows):
            trials += 1
            if encrypt(case.crib, reset, candidate, case.readers) == case.ciphertext:
                found.add(key_signature(dict(q=reset, T=candidate, plaintext=case.crib)))
    return found, trials


def enumerate_models(case, arm, hint):
    keys = set()
    material = packet(case)
    with Cadical300() as solver:
        pool = SlotEncoding(solver, case, "route")
        if arm is not None:
            add_arm(pool, arm, hint)
        while solver.solve():
            key = pool.witness(set(solver.get_model()))
            assert replay(material, key, "W4") == len(case.crib)
            sig = key_signature(key)
            assert sig not in keys
            keys.add(sig)
            pool.formula.add(*(-lit for lit in pool.assumptions(key["q"], key["T"])))
    return keys


def expected_arm(case, arm, hint, keys):
    """Independent projections over physically enumerated keys."""
    fixed = {g for body in case.ciphertext for g in body} | set(case.names.values())
    unused = [x for x in range(case.a)
              if x not in case.moves and all(x not in body[:-1] for body in case.crib)]
    classes, chosen = set(), set()
    for sig in keys:
        reset, rows, _ = sig
        if arm == "S":
            group = (tuple(g if g in fixed else -1 for g in reset),
                     tuple(row for x, row in enumerate(rows) if x not in unused))
            classes.add(group)
            unseen = [g for g in reset if g not in fixed]
            canonical = all(a < b for a, b in zip(unseen, unseen[1:]))
            if canonical and all(rows[x] == tuple(range(case.n)) for x in unused):
                chosen.add(sig)
                q, r = canonicalize(case, list(reset), [list(row) for row in rows])
                assert q == list(reset) and list(map(tuple, r)) == list(rows)
        if arm == "K1" and all(set(positions) == {p for p in range(case.n) if p != row[p]}
                               for row, positions in zip(rows, hint, strict=True)):
            chosen.add(sig)
        if arm == "K2" and reset == tuple(hint):
            chosen.add(sig)
        if arm == "K3" and all(rows[x] == tuple(row) for x, row in hint):
            chosen.add(sig)
    if arm == "S":
        assert len(chosen) == len(classes)
        for reset, rows, text in keys:
            q, r = canonicalize(case, list(reset), [list(row) for row in rows])
            assert (tuple(q), tuple(map(tuple, r)), text) in chosen
    return chosen


def check_case(case, label, bank, reset, rows, expected_sat):
    keys, trials = brute(case, bank)
    assert bool(keys) == expected_sat, (case.n, label, len(keys))
    assert enumerate_models(case, None, None) == keys
    counts = {}
    for arm in ARMS:
        hint = clues(arm, reset, rows)
        actual = enumerate_models(case, arm, hint)
        expected = expected_arm(case, arm, hint, keys)
        assert actual == expected, (case.n, label, arm, len(actual), len(expected))
        counts[arm] = len(actual)
    return dict(label=label, base_keys=len(keys), brute_trials=trials, arm_keys=counts)


def run():
    rng = Random(TOY_SEED)
    sizes = []
    for n in (5, 6, 7):
        bank = row_bank(n)
        readers = [0, n - 1]
        q = rng.sample(range(n), n)
        rows = [list(rng.choice(bank)), list(rng.choice(bank[1:]))]
        text = [[0, 0, 1], [0, 0], [0]]
        cipher = encrypt(text, q, rows, readers)
        unseen = sorted(set(range(n)) - {g for body in cipher for g in body})
        names = {p: g for p, g in enumerate(q) if g not in unseen[:3]}
        case = LayoutCase(n, 2, names, {0: rows[0]}, cipher, text, "-", "-", readers)
        cases = [check_case(case, "unused glyphs and terminal-only row", bank, q, rows, True)]
        assert len(unseen) >= 2 and cases[0]["base_keys"] > cases[0]["arm_keys"]["S"] == 1

        text = [[0, 1, 0, 1, 1, 0], [1, 1, 0, 0, 1], [0, 0, 1, 0]]
        open_slots = set(rng.sample(range(n), 3))
        names = {p: g for p, g in enumerate(q) if p not in open_slots}
        selected, = supplied_letters(2)
        for width in (0, 2, 3, 4):
            free = selected if width in (0, 4) else 1 - selected
            candidate = list(rng.choice([r for r in bank if sum(p != g for p, g in enumerate(r)) == width]))
            rows[free] = candidate
            cipher = encrypt(text, q, rows, readers)
            case = LayoutCase(n, 2, names, {1 - free: rows[1 - free]}, cipher, text, "-", "-", readers)
            cases.append(check_case(case, f"active row with {width} moved positions", bank, q, rows, True))

        ground_rows = dict(enumerate(rows))
        wrong = [body[:] for body in cipher]
        wrong[0][-1] = (wrong[0][-1] + 1) % n
        case = LayoutCase(n, 2, dict(enumerate(q)), ground_rows, wrong, text, "-", "-", readers)
        cases.append(check_case(case, "impossible tail with a fixed key", bank, q, rows, False))
        wrong = [body[:] for body in cipher]
        wrong[2][0] = (wrong[2][0] + 1) % n
        case = LayoutCase(n, 2, names, ground_rows, wrong, text, "-", "-", readers)
        cases.append(check_case(case, "contradictory reset emission", bank, q, rows, False))
        sizes.append(dict(cards=n, legal_rows=len(bank), cases=cases))
    return sizes
