"""Shared-start plants and independent-start controls for the Noita pilot."""

from collections import Counter
from random import Random

from pysat.examples.rc2 import RC2
from pysat.formula import WCNF

from cd1917_intake import encode as independent_encrypt
from el1774_model import universal_no_double
from fm1577_common import encrypt
from fs1883_geometry import forks
from nj1775_model import bank
from ra1941_model import derangement
from ro2114_run import KEY_TRIES, N, SHUFFLE_TRIES, SPACE, nosame
from wl2011_cases import draw_source, validate_sheet
from wj1969_windows import equalities


def key(run, seed, label):
    readers = bank("no-adjacent", seed(label, "bank"))
    rng = Random(seed(label, "move"))
    identity = list(range(N))
    for attempt in range(1, KEY_TRIES + 1):
        run.check()
        move = derangement(rng, rng.sample(range(N), 16))
        if universal_no_double(move, SPACE, readers):
            break
    else:
        raise RuntimeError(f"Zero-double space-move draw capped for {label}")
    moves = [identity] * SPACE + [move]
    assert sorted(move) == identity and sum(x != y for x, y in enumerate(move)) == 16
    assert all(universal_no_double(row, a, readers) for a, row in enumerate(moves))
    return dict(moves=moves, readers=readers, space_move_attempts=attempt)


def plant(layout, parts, corpus, label, seed, version, common_key):
    plain, source = draw_source(layout, corpus, f"{version}/{seed(label, 'source')}", parts)
    reset = Random(seed(label, "reset")).sample(range(N), N)
    moves, readers = (common_key[field] for field in ("moves", "readers"))
    cipher = encrypt(plain, reset, moves, readers)
    assert independent_encrypt(readers, reset, moves, plain) == cipher
    validate_sheet(layout, cipher, plain, (reset, moves, readers))
    return dict(common_key, plaintext=plain, ciphertext=cipher, source=source, reset=reset)


def independent_source(layout, parts, corpus, source_seed):
    """Use independent book offsets and keep the same copy and word constraints."""
    rng = Random(source_seed)
    offsets = [rng.randrange(len(corpus) - size + 1) for size in layout["lengths"]]
    prose = [corpus[off:off + size] for off, size in zip(offsets, layout["lengths"], strict=True)]
    groups, clauses = parts
    formula = WCNF()
    for clause in clauses:
        formula.append(list(clause))
    for group, cells in enumerate(groups, 1):
        spaces = sum(prose[body][clock] == SPACE for body, clock in cells)
        letters = len(cells) - spaces
        if spaces:
            formula.append([group], weight=spaces)
        if letters:
            formula.append([-group], weight=letters)
    with RC2(formula, solver="cadical195") as solver:
        model = solver.compute()
        assert model is not None
        edits = solver.cost
    is_space = {lit for lit in model if 0 < lit <= len(groups)}
    plain = [[None] * size for size in layout["lengths"]]
    for group, cells in enumerate(groups, 1):
        if group in is_space:
            letter = SPACE
        else:
            letter = next((prose[b][t] for b, t in cells if prose[b][t] != SPACE), None)
            if letter is None:
                letter = rng.randrange(SPACE)
        for body, clock in cells:
            plain[body][clock] = letter
    return plain, dict(source_seed=source_seed, source_offsets=offsets, adjusted_space_cells=edits)


def independent_null(layout, parts, corpus, label, seed, common_key, audit=False):
    plain, source = independent_source(layout, parts, corpus, seed(label, "independent_source"))
    rng = Random(seed(label, "independent_reset"))
    resets = [rng.sample(range(N), N) for _ in plain]
    moves, readers = (common_key[field] for field in ("moves", "readers"))
    cipher = [encrypt([line], reset, moves, readers)[0]
              for line, reset in zip(plain, resets, strict=True)]
    assert all(map(nosame, cipher))
    if audit:
        assert [independent_encrypt(readers, reset, moves, [line])[0]
                for line, reset in zip(plain, resets, strict=True)] == cipher
        assert all(plain[i][s] == plain[j][t] for (i, s), (j, t) in equalities(layout["windows"]))
        # Validate all window patterns without imposing any observed fork depth.
        validate_sheet(dict(layout, opening_pairs=forks(cipher)), cipher)
    return dict(common_key, plaintext=plain, ciphertext=cipher, source=source, resets=resets)


def shuffle(run, bodies, label, seed):
    """Sample full-body permutations, conditional on no doubles in this clock."""
    rng = Random(seed(label, "null"))
    assert all(map(nosame, bodies))
    out = []
    for body in bodies:
        pool = list(body)
        run.check()
        for _ in range(SHUFFLE_TRIES):
            rng.shuffle(pool)
            if nosame(pool):
                break
        else:
            raise RuntimeError(f"Zero-double shuffle capped for {label}")
        assert Counter(pool) == Counter(body)
        out.append(pool)
    return out
