"""Draw fresh Separator practice sheets and score only legal spacings."""

from hashlib import sha256
from random import Random

import numpy as np

import tz2034_model as base
from bs2037_model import IDENTITY, K, N, SPACE, spacing_geometry
from bs2037_score import FORBIDDEN, WEIGHTS, weighted_contrast
from nj1775_model import separated

VERSION = "bc2038-v1"
LEGAL = tuple(s for s, case in spacing_geometry().items() if case["separated"])
INDICES = [s - 1 for s in LEGAL]
MASK = FORBIDDEN[INDICES]
# Keep the 2037 array shape so the floating-point reduction is bit-for-bit
# reproducible. Only legal rows have a contrast, and only those are ranked.
PADDED_MASK = np.zeros_like(FORBIDDEN)
PADDED_MASK[INDICES] = MASK
STATS = ("survival", "unit")


def seed(label):
    return int.from_bytes(sha256(f"{VERSION}/{label}".encode()).digest()[:16], "big")


def progression(spacing, offset):
    return [(offset + spacing * j) % N for j in range(K)]


def verify_geometry(prior):
    archived = tuple(int(s) for s, case in prior["geometry"]["by_spacing"].items()
                     if case["separated"])
    assert LEGAL == archived and len(LEGAL) == 15
    for spacing in LEGAL:
        for offset in range(N):
            sites = progression(spacing, offset)
            assert len(sites) == K and separated(sites, N)
            assert all(base.universal_no_double(IDENTITY, a, sites) for a in range(K))
    return len(LEGAL) * N


def peak(vector):
    top = int(np.argmax(vector))
    return dict(z=vector.tolist(), maxT=float(vector[top]), argmax=LEGAL[top],
                unique_top=bool(np.count_nonzero(vector == vector[top]) == 1))


def statistic(counts, opportunities, name):
    if name == "survival":
        short = len(WEIGHTS)
        depletion, variance = weighted_contrast(
            counts[:short], opportunities[:short], PADDED_MASK[:, :short], WEIGHTS
        )
        depletion, variance = depletion[INDICES], variance[INDICES]
    else:
        assert name == "unit"
        # Retain 1323's unit-weight operation order with the smaller mask.
        m, r = int(opportunities.sum()), int(counts.sum())
        share = (MASK @ opportunities) / m
        depletion = r * share - MASK @ counts
        variance = r * share * (1 - share) * (m - r) / (m - 1)
    sd = np.sqrt(variance)
    return peak(np.divide(depletion, sd, out=np.zeros(len(LEGAL)), where=sd > 0))


class Practice:
    def __init__(self, check):
        self.parent = base.Generator("fresh", base.book_specs())
        self.layout = self.parent.layout
        self.check = check

    def sheet(self, label, language, move_size, spacing):
        self.check()
        bank_seed = seed(f"{label}/bank")
        if spacing is None:
            readers = list(base.bank("no-adjacent", bank_seed, n=N, k=K))
        else:
            assert spacing in LEGAL
            rng = Random(bank_seed)
            readers = progression(spacing, rng.randrange(N))
            rng.shuffle(readers)
        assert len(readers) == K and separated(readers, N)
        assert all(base.universal_no_double(IDENTITY, a, readers) for a in range(SPACE))

        plain, source = base.draw_source(self.layout, self.parent.corpora[language],
                                         f"{VERSION}/{label}", self.parent.parts)
        reset = Random(seed(f"{label}/reset")).sample(range(N), N)
        rng = Random(seed(f"{label}/space"))
        for rejected in range(20_000):
            self.check()
            move = base.derangement(rng, rng.sample(range(N), move_size)) if move_size else IDENTITY
            if not base.universal_no_double(move, SPACE, readers):
                continue
            moves = [IDENTITY] * SPACE + [move]
            rows = base.encrypt(plain, reset, moves, readers)
            if not move_size or len({glyph for row in rows for glyph in row}) == N:
                break
        else:
            raise RuntimeError(f"No-double/full-alphabet rejection limit for {label}")
        assert sorted(move) == IDENTITY and sum(i != p for i, p in enumerate(move)) == move_size
        assert base.decrypt(rows, reset, moves, readers) == plain
        assert base.independent_encrypt(readers, reset, moves, plain) == rows
        assert len(base.validate_sheet(self.layout, rows)) == 18
        return dict(label=label, plaintext=plain, ciphertext=rows, source=source,
                    key_rejections=rejected,
                    known_key=dict(q=reset, moves=moves, readers=readers, shared_advance=1))
