"""Generate known-key space-only practice sheets from the step 2034 source law."""

from hashlib import sha256
from random import Random

import tz2034_model as base
from bg2036_profile import pairs
from nj1775_model import separated

from bs2037_score import DIFFERENCES, N, SPACINGS


K, SPACE = 27, 26
IDENTITY = list(range(N))
PILOT_SPACINGS = (2, 3, 4, 5, 7, 10, 13, 20, 27, 41)
MOVE_SIZES = (6, 11, 16, 24, 32)
LANGUAGES = ("en", "fi")


def seed(label):
    return int.from_bytes(sha256(f"bs2037-v1/{label}".encode()).digest()[:16], "big")


def spacing_geometry():
    cases = {}
    for s in SPACINGS:
        sites = [s * j % N for j in range(K)]
        inverse = pow(s, -1, N)
        distance = min(inverse, N - inverse)
        adjacent = [[r, (r + 1) % N] for r in sites if (r + 1) % N in sites]
        assert separated(sites, N) == (distance > K - 1) == (not adjacent)
        assert len(DIFFERENCES[s]) == 53
        assert DIFFERENCES[s] == {(a - b) % N for a in sites for b in sites}
        cases[s] = dict(index_distance_to_adjacency=distance,
                        separated=not adjacent, adjacent_sites_at_origin_zero=adjacent[:1])
    return cases


class Practice:
    def __init__(self, check):
        self.parent = base.Generator("fresh", base.book_specs())
        self.layout = self.parent.layout
        self.check = check

    def sheet(self, label, language, move_size, spacing=None):
        self.check()
        plain, provenance = base.draw_source(self.layout, self.parent.corpora[language],
                                             f"bs2037-v1/{label}", self.parent.parts)
        bank_seed = seed(f"{label}/bank")
        if spacing is None:
            readers = list(base.bank("no-adjacent", bank_seed, n=N, k=K))
        else:
            rng = Random(bank_seed)
            offset = rng.randrange(N)
            readers = [(offset + spacing * j) % N for j in range(K)]
            rng.shuffle(readers)
        assert separated(readers, N)
        reset = Random(seed(f"{label}/reset")).sample(range(N), N)
        rng = Random(seed(f"{label}/space"))
        for rejected in range(20_000):
            self.check()
            move = base.derangement(rng, rng.sample(range(N), move_size)) if move_size else IDENTITY
            if not base.universal_no_double(move, SPACE, readers):
                continue
            moves = [IDENTITY] * SPACE + [move]
            glyphs = base.encrypt(plain, reset, moves, readers)
            if move_size == 0 or len({g for row in glyphs for g in row}) == N:
                break
        else:
            raise RuntimeError(f"No-double/full-alphabet rejection limit for {label}")
        assert sum(i != s for i, s in enumerate(move)) == move_size
        assert base.decrypt(glyphs, reset, moves, readers) == plain
        assert base.independent_encrypt(readers, reset, moves, plain) == glyphs
        assert len(base.validate_sheet(self.layout, glyphs)) == 18
        return dict(label=label, language=language, ciphertext=glyphs, plaintext=plain,
                    source=provenance, key_rejections=rejected,
                    known_key=dict(q=reset, moves=moves, readers=readers, shared_advance=1))


def track(sheet, leaders, spacing, advance=1):
    """Replay by pushing individual glyphs and count space moves along each path."""
    key = sheet["known_key"]
    readers, reset, move = key["readers"], key["q"], key["moves"][SPACE]
    assert key["shared_advance"] == advance
    assert all(row == IDENTITY for row in key["moves"][:SPACE])
    assert {(a - b) % N for a in readers for b in readers} == DIFFERENCES[spacing]
    push = [move.index(p) for p in IDENTITY]
    histories = []
    rows = sheet["ciphertext"]
    for letters, glyphs in zip(sheet["plaintext"], rows, strict=True):
        position = [reset.index(g) for g in IDENTITY]
        seen = [[0] * N]
        for letter, glyph in zip(letters, glyphs, strict=True):
            assert position[glyph] == readers[letter]
            rotated = [(p - advance) % N for p in position]
            position = [push[p] for p in rotated] if letter == SPACE else rotated
            seen.append([count + (p != r) for count, p, r in zip(seen[-1], position, rotated)])
        histories.append(seen)

    forbidden_gaps, all_gaps = [], []
    for i, t, u in pairs(rows, leaders):
        gap = u - t
        if not 2 <= gap <= 82:
            continue
        all_gaps.append(gap)
        if advance * gap % N not in DIFFERENCES[spacing]:
            assert histories[i][u][rows[i][t]] > histories[i][t][rows[i][t]]
            forbidden_gaps.append(gap)
    return dict(returns=len(all_gaps), forbidden_with_displacement=len(forbidden_gaps),
                forbidden_gaps=forbidden_gaps)


def scale_coordinates(sheet, advance):
    key = sheet["known_key"]
    reset, moves = [None] * N, [[None] * N for _ in range(K)]
    for site in IDENTITY:
        scaled = advance * site % N
        reset[scaled] = key["q"][site]
        for row, old in zip(moves, key["moves"], strict=True):
            row[scaled] = advance * old[site] % N
    return sheet | {"known_key": dict(q=reset, moves=moves, shared_advance=advance,
                                      readers=[advance * s % N for s in key["readers"]])}
