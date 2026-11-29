"""Ciphertext-only window extraction and matched deck/control draws."""

from collections import Counter
import ctypes as ct
from hashlib import sha256
from itertools import accumulate, chain
from random import Random

from br2061_grade import literal
from dr2012_model import LENGTHS, N, SPACE
from fs1883_geometry import forks, scan
from ft1578_runtime import ROOT, read
from wi2013_model import coordinates, law_free, trimmed_geometry

LAYOUT_PIN = ROOT / "results/windowimply_2013_20261128/FREEZE.json"


def seed(*parts):
    label = "/".join(map(str, ("step2094/tq2094-v1", *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "big")


def layout():
    root = read(LAYOUT_PIN)["layout"]
    assert root["lengths"] == LENGTHS and root["n"] == N
    return root


def window_edges(windows):
    return sorted({edge for w in windows for edge in coordinates(w)})


def detect(detector, glyphs, crosscheck=False):
    windows = detector(glyphs)
    if crosscheck:
        assert windows == scan(glyphs)
    lengths = list(map(len, glyphs))
    opening_pairs = [list(row) for row in forks(glyphs)]
    packet = dict(glyphs=glyphs, lengths=lengths, opening_pairs=opening_pairs,
                  windows=windows, n=N)
    trimmed, steps, audit = trimmed_geometry(packet)
    assert audit["injective"]
    return dict(raw_windows=windows, windows=trimmed, trim_steps=steps,
                ties=window_edges(trimmed))


def fixed_geometry(glyphs):
    geometry = layout()
    windows = geometry["windows"]
    packet = geometry | {"glyphs": glyphs}
    audit = law_free(packet, windows)
    assert all(row["width"] == row["longest_span"][1] - row["longest_span"][0]
               for row in audit["windows"])
    edges = window_edges(windows)
    assert len(edges) == 246
    return edges


def flat_pairs(glyphs, ties):
    bounds = list(accumulate(map(len, glyphs), initial=0))
    return [(bounds[a] + s, bounds[b] + t) for a, s, b, t in ties]


def precision(ties, plaintext):
    actual = sum(plaintext[a][s] == plaintext[b][t] for a, s, b, t in ties)
    cells = len({endpoint for a, s, b, t in ties for endpoint in ((a, s), (b, t))})
    return dict(pairs=len(ties), cells=cells, true_links=actual,
                precision=actual / len(ties) if ties else None)


def linked_sites(paths, ties):
    return sum(paths[a][s] != paths[b][t] for a, s, b, t in ties)


def shuffled_ties(glyphs, edges, *label):
    """Sample distinct random cell pairs, with exactly the same signed gap counts."""
    observed = set(edges)
    gap_counts = Counter(t - s for _, s, _, t in edges)
    lengths = list(map(len, glyphs))
    opening = {(a, b): fork for a, b, fork in forks(glyphs)}
    rng = Random(seed(*label, "shuffle-ties"))
    result = []
    for gap, count in sorted(gap_counts.items()):
        options = []
        for (a, b), fork in opening.items():
            lo = max(fork, fork - gap)
            hi = min(lengths[a], lengths[b] - gap)
            options.extend((a, s, b, s + gap) for s in range(lo, hi)
                           if (a, s, b, s + gap) not in observed)
        result.extend(rng.sample(options, count))
    assert Counter(t - s for _, s, _, t in result) == gap_counts
    return sorted(result)


def scramble(deck, count, *label):
    rng = Random(seed(*label, "scramble"))
    positions = rng.sample(range(len(deck)), count)
    order = positions.copy()
    while True:
        rng.shuffle(order)
        if all(a != b for a, b in zip(positions, order, strict=True)):
            break
    result = deck.copy()
    for a, b in zip(positions, order, strict=True):
        result[a] = deck[b]
    assert sum(x != y for x, y in zip(deck, result, strict=True)) == count
    return result


class Native:
    def __init__(self, library, glyphs, move, site, ties, weight=1, readers=SPACE + 1):
        self.library = library
        self.array = ct.c_uint8 * len(move)
        integers = ct.POINTER(ct.c_int)
        library.tq_create.argtypes = [ct.c_int] * 4 + [integers] * 3 + [ct.c_int] * 2 + [integers]
        library.tq_create.restype = ct.c_void_p
        library.tq_score.argtypes = [ct.c_void_p, ct.POINTER(ct.c_uint8), ct.c_int]
        library.tq_score.restype = ct.c_int
        library.tq_destroy.argtypes = [ct.c_void_p]
        library.tq_destroy.restype = None
        bounds = list(accumulate(map(len, glyphs), initial=0))
        values = lambda items: (ct.c_int * len(items))(*items)
        self.handle = library.tq_create(len(move), readers, len(glyphs), site, values(bounds),
                                       values(list(chain.from_iterable(glyphs))), values(move),
                                       weight, len(ties), values(list(chain.from_iterable(ties))))

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.library.tq_destroy(self.handle)

    def score(self, deck, mode=0):
        value = self.library.tq_score(self.handle, self.array(*deck), mode)
        assert value >= 0
        return value


def dimensions(sheet):
    key = sheet["known_key"]
    return sheet["ciphertext"], key["q"], key["moves"][SPACE], key["readers"][SPACE]


def verify_replay(sheet, edges):
    glyphs, deck, move, site = dimensions(sheet)
    value, _, paths = literal(glyphs, deck, move, site)
    assert value == 0
    assert all((paths[a][s] == paths[b][t]) == (sheet["plaintext"][a][s] == sheet["plaintext"][b][t])
               for a, s, b, t in edges)
    return paths
