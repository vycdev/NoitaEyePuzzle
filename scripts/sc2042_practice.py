"""Copy-constrained synthetic Noita sheets and matched control generation."""

from collections import Counter, defaultdict
from itertools import pairwise
from random import Random

from cz1759_model import prefix_lengths
from el1774_model import proposal
from nj1775_model import bank
from ra1941_model import derangement
from tz2034_model import books as read_books
from wl2011_cases import draw_source, source_parts, validate_sheet

from sc2042_runtime import N, digest, seed, tick

LANGS = ("en", "fi")
PLANTS = ("SEP6", "SEP16", "SEP32")
CONTROLS = ("FREE16", "L1249", "SHUFFLE")
SPACE = 26
PRACTICE_PHASE = {"oracle": "intake", "development": "pilot", "pilot": "fresh"}
DRAW_LIMIT = 4096
COVERAGE_ATTEMPTS = 64


def compile_moves(arm, label):
    readers = bank("no-adjacent", seed(f"{label}/bank"))
    reset = Random(seed(f"{label}/reset")).sample(range(N), N)
    sparse_rows, advances, pulls, rejects = [], [], [], []
    separator = arm in PLANTS
    size = int(arm[3:]) if separator else 16
    identity = list(range(N))
    for token, reader in enumerate(readers):
        rng = Random(seed(f"{label}/{arm}/move/{token}"))
        for retry in range(DRAW_LIMIT):
            if separator:
                step = 1
                row = derangement(rng, rng.sample(range(N), size)) if token == SPACE else identity
            else:
                step = rng.randrange(1, N)
                row = (derangement(rng, rng.sample(range(N), size)) if arm == "FREE16"
                       else proposal("L1249", token, rng))
            pull = [(site + step) % N for site in row]
            if all(pull[dst] != reader for dst in readers):
                break
        else:
            raise RuntimeError(f"No universally no-double step/move for {label}, {arm}, {token}")
        assert sorted(row) == identity
        moved = sum(site != origin for site, origin in enumerate(row))
        if separator or arm == "FREE16":
            assert moved == (size if token == SPACE or arm == "FREE16" else 0)
        else:
            assert moved in (0, 3, 4)
            assert token or not moved
            if moved == 4:
                assert all(row[row[site]] == site for site in identity)
        sparse_rows.append(row)
        advances.append(step)
        pulls.append(pull)
        rejects.append(retry)
    assert (len(set(advances)) == 1) == separator
    return reset, list(readers), sparse_rows, advances, pulls, rejects


def encode_and_replay(plain, reset, readers, moves, advances, pulls):
    cipher = []
    for source in plain:
        deck = reset[:]
        line = []
        for token in source:
            line.append(deck[readers[token]])
            deck = [deck[origin] for origin in pulls[token]]
        cipher.append(line)
    # Replay with inverse sparse moves and independent glyph-position tracking.
    sites = {site: token for token, site in enumerate(readers)}
    initial = [reset.index(g) for g in range(N)]
    inverted = [[row.index(site) for site in range(N)] for row in moves]
    for source, line in zip(plain, cipher, strict=True):
        positions = initial[:]
        decoded = []
        for glyph in line:
            token = sites[positions[glyph]]
            decoded.append(token)
            positions = [inverted[token][(site - advances[token]) % N] for site in positions]
        assert decoded == source
    return cipher


def matched_shuffle(parent, layout, label):
    rng = Random(seed(f"{label}/shuffle"))
    opening = [set() for _ in parent]
    copies = [set() for _ in parent]
    for i, j, depth in layout["opening_pairs"]:
        for b in (i, j):
            opening[b].update(range(depth + 1))
    for i, s, j, t, width in layout["windows"]:
        copies[i].update(range(s, s + width))
        copies[j].update(range(t, t + width))

    bodies = []
    for row, prefix, windows in zip(parent, opening, copies, strict=True):
        protected = prefix | windows
        target = Counter(row)
        need = Counter(row[k] for k in protected)
        fixed = {row[k] for k in prefix}
        rename = {g: g for g in fixed}
        available = set(target) - fixed
        classes = sorted(set(need) - fixed)
        rng.shuffle(classes)
        classes.sort(key=need.__getitem__, reverse=True)
        for g in classes:
            eligible = sorted(h for h in available if target[h] >= need[g])
            chosen = rng.choice(eligible)
            available.remove(chosen)
            rename[g] = chosen
        result = [rename[g] if k in protected else None for k, g in enumerate(row)]
        remaining = target - Counter(result[k] for k in protected)
        pool = sorted(remaining.elements())
        fillers = sorted(set(range(len(row))) - protected)
        assert len(pool) == len(fillers)
        for attempt in range(DRAW_LIMIT):
            if attempt % 128 == 0:
                tick(reserve=90)
            rng.shuffle(pool)
            for k, glyph in zip(fillers, pool, strict=True):
                result[k] = glyph
            if all(a != b for a, b in pairwise(result)):
                break
        else:
            raise RuntimeError(f"Count-preserving shuffle ran out of tries for {label}")
        assert Counter(result) == target
        bodies.append(result)
    assert bodies != parent
    assert validate_sheet(layout, bodies) == validate_sheet(layout, parent)
    changed_copy_cells = sum(parent[i][k] != bodies[i][k] for i, cells in enumerate(copies) for k in cells)
    assert changed_copy_cells > 0
    return bodies, changed_copy_cells


class Practice:
    def __init__(self, layout, specs, phase):
        self.layout = layout
        self.parts = source_parts(layout)
        self.corpora = read_books(specs, PRACTICE_PHASE[phase])
        self.phase = phase
        self.sources = {}

    def source(self, lang, index):
        case = (lang, index)
        label = f"{self.phase}/{lang}/{index:02}"
        if case not in self.sources:
            self.sources[case] = draw_source(self.layout, self.corpora[lang],
                                            f"SHAREDCYCLE2042/v1/{label}", self.parts)
        return label, self.sources[case]

    def sheet(self, arm, lang, index):
        assert arm in (*PLANTS, *CONTROLS)
        label, (plain, info) = self.source(lang, index)
        key_arm = "SEP16" if arm == "SHUFFLE" else arm
        for attempt in range(COVERAGE_ATTEMPTS):
            key_label = f"{label}/coverage/{attempt}" if attempt else label
            reset, readers, sparse_rows, advances, pulls, rejects = compile_moves(key_arm, key_label)
            cipher = encode_and_replay(plain, reset, readers, sparse_rows, advances, pulls)
            if len({g for line in cipher for g in line}) == N:
                break
        else:
            raise RuntimeError(f"All-label coverage failed for {label}/{arm}")
        info = info | dict(source_sha256=digest(plain), row_rejections=sum(rejects),
                           coverage_retry=attempt)
        if arm == "SHUFFLE":
            cipher, changes = matched_shuffle(cipher, self.layout, label)
            info["changed_copy_cells"] = changes
            reset = None
        assert len({g for line in cipher for g in line}) == N
        patterns = validate_sheet(self.layout, cipher)
        assert len(patterns) == 18
        assert prefix_lengths(plain) == list(map(tuple, self.layout["opening_pairs"]))
        for i, s, j, t, width in self.layout["windows"]:
            assert plain[i][s:s + width] == plain[j][t:t + width]
        info.update(cipher_sha256=digest(cipher), glyphs=N, lengths=list(map(len, cipher)),
                    copy_windows=len(patterns), doubles=0, keyed_roundtrip=arm != "SHUFFLE")
        return cipher, reset if arm in PLANTS else None, info
