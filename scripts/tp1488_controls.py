"""Enumerate physical keys independently and audit the move-type assumptions."""
from collections import defaultdict
from itertools import permutations, product
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from nm1399_run import encrypt, legal_row, physical
from sc1409_replay_io import Case, parse, read, write
from sc1409_replay_sat import FALSE
from tp1488_types import assumptions, move_type

from cg1426_pool import MeteredFormula, layout as baseline_layout
from tp1488_pool import layout as typed_layout

TOY_SEED = 1488_000_000
TOYS = 24


def key_id(key):
    return tuple(key["q"]), tuple(map(tuple, key["T"]))


def rows(case, x):
    return [row for row in permutations(range(case.n)) if legal_row(row, case.n, case.readers, x)]


def domain(case):
    # Broad exact card domains, with only the public move law, names and observations fixed.
    n = case.n
    masks = []
    for x in range(case.a):
        bank = rows(case, x)
        masks.extend(sum(1 << v for v in {(row[new] + 1) % n for row in bank})
                     for new in range(n))
    paths = {(): dict(case.names)}
    for cipher, crib in zip(case.ciphertext, case.crib, strict=True):
        path = ()
        known = next((i for i, letter in enumerate(crib) if letter is None), len(crib))
        for index, (letter, glyph) in enumerate(zip(crib[:known], cipher[:known], strict=True)):
            slot = case.readers[letter]
            saved = paths[path].setdefault(slot, glyph)
            assert saved == glyph
            path += (letter,)
            if index + 1 < known:
                paths.setdefault(path, {})
    for state in paths.values():
        free = set(range(n)) - set(state.values())
        masks.extend(1 << state[i] if i in state else sum(1 << g for g in free)
                     for i in range(n))
    return dict(status="ROOT_COMPLETE", root_domains=masks)


def make_toy(rng, i):
    n, a = 7, 2
    seed_case = Case(n, a, {}, {}, [], [], "-", "-")
    q = rng.sample(range(n), n)
    banks = rows(seed_case, 1)
    move = rng.choice([row for row in banks if move_type(row) == i % 3])
    text = [[0, 1, *rng.choices(range(a), k=2)], [1, 0, *rng.choices(range(a), k=2)]]
    crib = [line[:2] + [None] * 2 for line in text]
    cipher = encrypt(seed_case.packet(), q, [list(range(n)), move], text)
    return Case(n, a, {6: q[6]} if i % 2 else {}, {}, cipher, crib, "-", "-")


def brute_force(case):
    expected = defaultdict(set)
    n = case.n
    reader_at = {site: x for x, site in enumerate(case.readers)}
    fixed = case.names | {case.readers[crib[0]]: cipher[0]
                          for crib, cipher in zip(case.crib, case.ciphertext, strict=True)}
    all_rows = [rows(case, x) for x in range(case.a)]
    for q in permutations(range(n)):
        if any(q[site] != glyph for site, glyph in fixed.items()):
            continue
        for moves in product(*all_rows):
            keep = True
            for cipher, crib in zip(case.ciphertext, case.crib, strict=True):
                deck = q
                for glyph, known in zip(cipher, crib, strict=True):
                    letter = reader_at.get(deck.index(glyph))
                    if letter is None or (known is not None and letter != known):
                        keep = False
                        break
                    deck = tuple(deck[(v + 1) % n] for v in moves[letter])
                if not keep:
                    break
            if keep:
                expected[tuple(map(move_type, moves))].add((q, moves))
    return expected


def enumerate_keys(case, root, *, typed, assignment=None):
    engine_layout = typed_layout if typed else baseline_layout
    kind, arguments, _, _, _ = engine_layout("adaptive", case, root)
    already = set()
    with Cadical300() as solver:
        encoding = kind(MeteredFormula(solver), case, root, *arguments)
        encoding.prepare("A")
        given = assumptions(encoding, assignment) if assignment else []
        while solver.solve(assumptions=given):
            model = {lit for lit in solver.get_model() if lit > 0}
            key, pushes = encoding.candidate(model)
            text, failures = encoding.trace(key, pushes, model)
            assert not failures
            physical(case.packet(), key, text, case.names, case.moves)
            identity = key_id(key)
            assert identity not in already
            already.add(identity)
            encoding.block(key, pushes)
    return already


def toys():
    rng = Random(TOY_SEED)
    receipts = []
    for i in range(TOYS):
        case = make_toy(rng, i)
        root = domain(case)
        expected = brute_force(case)
        union = set()
        counts = {}
        for assignment in product(range(3), repeat=case.a):
            found = enumerate_keys(case, root, typed=True, assignment=dict(enumerate(assignment)))
            assert found == expected.get(assignment, set()), (i, assignment, len(found))
            union.update(found)
            counts["".join(map(str, assignment))] = len(found)
        assert union and union == enumerate_keys(case, root, typed=False)
        receipts.append(dict(toy=i, legal_keys=len(union), keys_by_type=counts))
    return dict(status="PASS", seed=TOY_SEED, toys=receipts,
                assignments_tested=TOYS * 9, keys=sum(row["legal_keys"] for row in receipts))


def key_literals(encoding, key):
    q, moves = key_id(key)
    return ([encoding.names.forward[i].get(g, FALSE) for i, g in enumerate(q)]
            + [encoded.inverse[new].get((old + 1) % encoding.n, FALSE)
               for encoded, move in zip(encoding.moves, moves, strict=True)
               for new, old in enumerate(move)])


def wrong_row(case, encoding, key):
    # Seek a legal move that passes independent root masks but contradicts the crib.
    from itertools import combinations

    n = case.n
    for x, original in enumerate(key["T"][1:], 1):
        allowed = encoding.moves[x].inverse
        def fits(candidate):
            return candidate != original and all(
                (old + 1) % n in allowed[new] for new, old in enumerate(candidate)
            ) and legal_row(candidate, n, case.readers, x)

        for sites in combinations(range(n), 3):
            for shift in (1, 2):
                row = list(range(n))
                for i, site in enumerate(sites):
                    row[site] = sites[(i + shift) % 3]
                if not fits(row):
                    continue
                alternative = dict(q=key["q"], T=list(key["T"]))
                alternative["T"][x] = row
                observed = encrypt(case.packet(), alternative["q"], alternative["T"], key["plaintext"])
                if any(a != b for actual, cipher, crib in zip(
                        observed, case.ciphertext, case.crib, strict=True)
                       for a, b, known in zip(actual, cipher, crib, strict=True) if known is not None):
                    return alternative, x
    raise ValueError("No legal in-domain wrong row contradicted a supplied prefix")


def supplied(case, root, key):
    physical(case.packet(), key, key["plaintext"], case.names, case.moves)
    kind, arguments, options, _, _ = typed_layout("adaptive", case, root)
    with Cadical300() as solver:
        solver.configure({"seed": 1409, **options})
        encoding = kind(MeteredFormula(solver), case, root, *arguments)
        encoding.prepare("B")
        given = key_literals(encoding, key) + assumptions(
            encoding, {i: move_type(row) for i, row in enumerate(key["T"])})
        assert FALSE not in given and solver.solve(assumptions=given) is True
        wrong, letter = wrong_row(case, encoding, key)
        rejected = key_literals(encoding, wrong) + assumptions(
            encoding, {i: move_type(row) for i, row in enumerate(wrong["T"])})
        assert FALSE not in rejected and solver.solve(assumptions=rejected) is False
        return dict(status="PASS", supplied="SAT", legal_wrong_row="UNSAT",
                    wrong_letter=letter, wrong_row_passed_arc_domains=True,
                    reencrypted=9, stats=solver.accum_stats())


if __name__ == "__main__":
    mode, output, *inputs = sys.argv[1:]
    if mode == "toys":
        write(Path(output), toys())
    else:
        assert mode == "supplied"
        packet, root, key = inputs
        write(Path(output), supplied(parse(packet), read(root), read(key)))
