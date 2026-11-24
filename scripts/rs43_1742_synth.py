"""Score legal moves by exact replay with one row changed and the reset fixed."""
from collections import Counter
import ctypes
from itertools import chain
from math import comb
from pathlib import Path
from time import process_time

import numpy as np

from c57_1732_menu import top
from fm1577_common import legal
from ft1578_runtime import pin, read, write
from rs43_1742_runtime import SYNTH

SCORE_BASE = 1028
SUSPECT_CAP = 12
CLEAR_MARGIN = 3


def legal_count(n, readers, letter):
    if letter == 0:
        return 1
    pred = (readers[letter] - 1) % n
    nonreaders = n - len(readers)
    per_preimage = n - 2 + comb(n - 2, 2)
    if pred in readers:
        return nonreaders * per_preimage
    # When moved, the predecessor itself cannot be its own preimage.
    return ((nonreaders - 1) * per_preimage + 1
            + 2 * comb(n - 1, 3) + 3 * comb(n - 1, 4))


def physical_score(data, proposal, letter=None, row=None):
    """Independent list-deck implementation and supplied contradiction attribution."""
    n, readers = data["n"], data["sites"]
    lookup = {site: x for x, site in enumerate(readers)}
    pulls = [[(i + 1) % n for i in move] for move in proposal["T"]]
    if letter is not None:
        pulls[letter] = [(i + 1) % n for i in row]
    known_hits, hidden_hits = 0, 0
    controlled, faulted = Counter(), Counter()
    for crib, cipher in zip(data["crib"], data["ciphertext"], strict=True):
        cut = crib.index(None) if None in crib else len(crib)
        controlled.update(crib[:cut-1])
        deck = list(proposal["q"])
        prior = set()
        for x, glyph in zip(crib, cipher, strict=True):
            if x is None:
                x = lookup.get(deck.index(glyph))
                if x is None:
                    break
                hidden_hits += 1
            elif deck[readers[x]] == glyph:
                known_hits += 1
            else:
                faulted.update(prior)
            prior.add(x)
            deck = [deck[i] for i in pulls[x]]
    return (known_hits, hidden_hits), controlled, faulted


def suspects(data, proposal):
    score, controlled, faulted = physical_score(data, proposal)
    fixed = set(dict(data["moves"]))
    hidden = sorted(set(range(data["a"])) - controlled.keys() - fixed)
    conflicting = sorted(faulted.keys() - set(hidden) - fixed, key=lambda x: (-faulted[x], x))
    return (hidden + conflicting)[:SUSPECT_CAP], score, controlled, faulted


class Exhaustive:
    def __init__(self, data, root, proposal):
        self.n, self.a = n, a = data["n"], data["a"]
        self.readers = data["sites"]
        self.proposal = proposal
        assert 4 <= n <= 83 and a <= 27 and 0 < len(data["crib"]) <= 9
        assert len(root["root_domains"]) >= a * n
        assert sorted(proposal["q"]) == list(range(n))
        assert all(legal(row, x, self.readers, "L1249", n) for x, row in enumerate(proposal["T"]))
        assert all(proposal["T"][x] == row for x, row in data["moves"])

        self.call = ctypes.CDLL(str(SYNTH)).rs43_rows
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        u64 = np.ctypeslib.ndpointer(np.uint64, flags="C_CONTIGUOUS")
        u8 = np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS")
        i = ctypes.c_int
        self.call.argtypes = (i, i, i, ints, ints, ints, ints, ints, ints, i, u64, u64, i,
                              u8, ints, ctypes.POINTER(i))
        self.call.restype = i
        self.args = (n, a, len(data["crib"]), *[np.asarray(row, dtype=np.intc) for row in (
            self.readers, [-1 if x is None else x for x in chain.from_iterable(data["crib"])],
            list(chain.from_iterable(data["ciphertext"])), list(map(len, data["crib"])),
            proposal["q"], proposal["T"],
        )])
        raw = root["root_domains"][:a*n]
        self.domains = [(mask >> 1) | ((mask & 1) << (n-1)) for mask in raw]

    def score(self, x):
        n = self.n
        domains = self.domains[x*n:(x+1)*n]
        low = np.asarray([mask & ((1 << 64) - 1) for mask in domains], dtype=np.uint64)
        high = np.asarray([mask >> 64 for mask in domains], dtype=np.uint64)
        legal_n = legal_count(n, self.readers, x)
        coords = np.empty((legal_n, 8), dtype=np.uint8)
        scores = np.empty(legal_n, dtype=np.intc)
        count = ctypes.c_int()
        size = self.call(*self.args, x, low, high, legal_n, coords, scores, ctypes.byref(count))
        assert count.value == legal_n and 0 < size <= count.value, (x, count.value, legal_n, size)
        return coords[:size], scores[:size]


def coordinates(row):
    n = len(row)
    changes = [(i, j) for i, j in enumerate(row) if i != j]
    return np.asarray(changes + [(n, n)] * (4 - len(changes)), dtype=np.uint8).T.flatten()


def row_of(n, coords):
    row = list(range(n))
    for i, j in zip(coords[:4], coords[4:], strict=True):
        if i < n:
            row[i] = int(j)
    return row


def index_of(coords, row):
    found = np.flatnonzero((coords == coordinates(row)).all(axis=1))
    assert len(found) <= 1
    return int(found[0]) if len(found) else None


def score_pair(value):
    return divmod(int(value), SCORE_BASE)


def margin(first, second):
    a, b = score_pair(first)
    c, d = score_pair(second)
    return a - c >= CLEAR_MARGIN or (a == c and b - d >= CLEAR_MARGIN)


def run(packet_path, root_path, proposal_path, destination, mode):
    data, root, proposal = map(read, (packet_path, root_path, proposal_path))
    selected, baseline, observed, bad = suspects(data, proposal)
    assert mode.name in ("audit", "selected")
    use = sorted(set(range(data["a"])) - dict(data["moves"]).keys()) if mode.name == "audit" else selected
    checker = Exhaustive(data, root, proposal)
    samples = 0
    results = {}
    started = process_time()
    for x in use:
        coords, scores = checker.score(x)
        order = top(scores, 8)
        incumbent = index_of(coords, proposal["T"][x])
        if incumbent is not None:
            assert score_pair(scores[incumbent]) == baseline
        for i in {int(order[0]), int(order[-1]), len(scores)//2, len(scores)-1}:
            row = row_of(checker.n, coords[i])
            replayed, _, _ = physical_score(data, proposal, x, row)
            assert legal(row, x, checker.readers, "L1249", checker.n) and replayed == score_pair(scores[i])
            samples += 1
        path = destination.with_name(f"{destination.stem}.row-{x:02d}.npz")
        if mode.name == "audit":
            np.savez(path, coords=coords, scores=scores)
        results[x] = dict(legal_rows=legal_count(checker.n, checker.readers, x),
                          root_legal_rows=len(scores), incumbent_root_legal=incumbent is not None,
                          best_tied=int(np.count_nonzero(scores == scores[order[0]])),
                          separated=len(order) > 1 and margin(scores[order[0]], scores[order[1]]),
                          top=[dict(row=row_of(checker.n, coords[i]), score=score_pair(scores[i]))
                               for i in order],
                          scores=pin(path) if mode.name == "audit" else None)
    write(destination, dict(suspects=selected, suspect_cap=SUSPECT_CAP, baseline_score=baseline,
                            contradictions=bad, supplied_transitions=observed, rows=results,
                            fixed_rows={
                                x: legal_count(checker.n, checker.readers, x) for x, _ in data["moves"]
                            }, independent_score_checks=samples, cpu_s=round(process_time()-started, 6)))
