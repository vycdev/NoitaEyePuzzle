"""Verify shorter prefix arms and fixed-reset one-row neighborhoods literally."""

from dataclasses import replace
from random import Random

from pysat.solvers import Cadical300

from cl1466_engine import LayoutCase
from ds1484_checks import banks, signature
from fm1577_common import encrypt
from fm1577_encoding import opening_root
from sp1665_checks import literal, packet
from sp1665_search import prefix_case
from ss1686_checks import enumerate_arm

SEED = 1698001


def small_cases():
    rng = Random(SEED)
    for i in range(6):
        n, a = (6, 2) if i % 2 == 0 else (7, 3)
        sites = [n * x // a for x in range(a)]
        menu = banks(n, tuple(sites))
        perms = [list(rng.choice(choices)) for choices in menu]
        q = rng.sample(range(n), n)
        for _ in range(1500):
            cuts = [rng.randrange(2, 5) for _ in range(3)]
            text = [[rng.randrange(a) for _ in range(cut + 3)] for cut in cuts]
            cipher = encrypt(text, q, perms, sites)
            covered = {g for body, cut in zip(cipher, cuts, strict=True) for g in body[:cut]}
            if len(covered) == n:
                break
        else:
            raise AssertionError("Tiny prefix never observed all glyphs")
        crib = [body[:cut] + [None] * 3 for body, cut in zip(text, cuts, strict=True)]
        fixed = {site: q[site] for site in rng.sample(range(n), n - 3)}
        case = LayoutCase(n, a, fixed, {0: perms[0]}, cipher, crib, "", "", sites)
        if i % 4 == 2:
            altered = [body[:] for body in cipher]
            altered[0][-1] = (altered[0][-1] + 1) % n
            case = replace(case, ciphertext=altered)
        rankings = []
        for choices, planted in zip(menu, perms, strict=True):
            rows = [list(move) for move in rng.sample(choices, len(choices))]
            rows.remove(planted)
            rows.insert(min(i % 4 * 3, len(rows)), planted)
            rankings.append(rows)
        yield case, rankings, cuts, q, perms


def check(pack_path):
    rows = []
    specimens = []
    for index, (case, rankings, cuts, q, perms) in enumerate(small_cases()):
        crop = prefix_case(case)
        root = opening_root(crop, "L1249")
        oracle, tested = literal(case, crop)
        assert oracle
        legal = {sig: text for sig, text in oracle.items() if text is not None}
        guesses = [rows[0] for rows in rankings]
        for radius in (0, 1, 6):
            expected = {sig: text for sig, text in oracle.items() if sum(
                list(row) != guess for row, guess in zip(sig[1], guesses, strict=True)) <= radius}
            assert enumerate_arm(case, crop, root, guesses, radius, True)[0] == expected
            assert enumerate_arm(case, crop, root, guesses, radius)[0] == {
                sig: text for sig, text in expected.items() if text is not None}
        pinned = tuple(x for x in range(1, case.a))[:8]
        expected = {sig: value for sig, value in legal.items()
                    if all(list(sig[1][r]) == guesses[r] for r in pinned)}
        assert enumerate_arm(case, crop, root, guesses, pinned)[0] == expected
        planted = signature(q, perms)
        if planted in legal:
            neighborhood = {text for (reset, moves), text in legal.items()
                            if reset == tuple(q) and sum(x != y for x, y in zip(moves, planted[1])) <= 1}
            specimens.append(dict(case=index, packet=packet(case),
                                  key=dict(q=q, T=perms, plaintext=legal[planted]),
                                  readings=sorted(neighborhood)))
        rows.append(dict(case=index, cards=case.n, cuts=cuts, literal_keys=tested,
                         prefix_keys=len(oracle), full_keys=len(legal), p8_keys=len(expected)))
    assert specimens and any(len(row["readings"]) > 1 for row in specimens)
    from ft1578_runtime import write
    write(pack_path, specimens)
    return dict(status="PASS", seed=SEED, literal_keys=sum(row["literal_keys"] for row in rows), cases=rows)
