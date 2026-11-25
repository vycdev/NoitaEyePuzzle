"""Whole-bank search using the frozen pair score and cross-fitted path score."""

import ctypes
from collections import Counter
from itertools import combinations
from random import Random

import numpy as np

from jl1778_outer import reset_contradiction
from jl1778_signal import Residual
from sp1788_rank import IndependentResidual
import sp1788_paths as paths


def pointer(array):
    return array.ctypes.data_as(ctypes.c_void_p)


def packed(rows):
    return np.ascontiguousarray([list(row) for row in rows], dtype=np.uint8)


def ranked(records, count):
    return sorted(records, key=lambda bank: (-round(records[bank], 10), bank))[:count]


class Objective:
    def __init__(self, packet, library, *, n=83, residual=None):
        self.n = n
        counts = Counter(x for body in packet["crib"] for x in body)
        self.used = tuple(sorted(counts))
        self.a = len(self.used)
        self.anchor = self.used.index(min(counts, key=lambda x: (-counts[x], x)))
        self.index = {letter: i for i, letter in enumerate(self.used)}
        self.library = lib = ctypes.CDLL(str(library))
        numeric = ctypes.c_int
        addr = ctypes.c_void_p
        lib.js1789_create.argtypes = [numeric] * 3 + [addr] * 2
        lib.js1789_create.restype = addr
        lib.js1789_free.argtypes = [addr]
        lib.js1789_free.restype = None
        lib.js1789_score.argtypes = [addr, numeric, numeric, addr, addr, addr]
        lib.js1789_score.restype = None
        lib.js1789_pair.argtypes = [numeric] * 3 + [addr] * 5
        lib.js1789_pair.restype = None
        lib.js1789_moves.argtypes = [numeric] * 4 + [addr] * 3 + [numeric, addr, numeric, addr, numeric]

        pairs = (Residual(packet) if residual is None else residual).pairs
        self.hard = np.zeros((self.a, self.a, n), dtype=np.int32)
        self.support = np.zeros_like(self.hard, dtype=np.float64)
        for (x, y), (p, q) in zip(combinations(self.used, 2), combinations(range(self.a), 2), strict=True):
            hard, support = np.asarray(pairs[x, y]).T
            self.hard[p, q], self.support[p, q] = hard, support
            self.hard[q, p], self.support[q, p] = hard[-np.arange(n)], support[-np.arange(n)]
        self.information = np.ptp(self.support, axis=2) + 20 * np.ptp(self.hard, axis=2)
        self.paths = tuple(paths.pairs(packet))
        hops, meta = [], []
        for a, b, t, u, equal, distance, route in self.paths:
            meta.append((self.index[a], self.index[b], t, u, equal, distance, len(hops), len(route)))
            # A row can act before an observation only when its letter is supplied.
            hops.extend((self.index[row], clock, direction) for row, clock, direction in route)
        self.handle = lib.js1789_create(n, self.a, len(meta),
                                        pointer(np.array(meta, np.int32)), pointer(np.array(hops, np.int32)))

    def close(self):
        self.library.js1789_free(self.handle)

    def pair(self, banks):
        hard, support = np.empty(len(banks), np.int32), np.empty(len(banks))
        self.library.js1789_pair(self.n, self.a, len(banks), pointer(banks), pointer(self.hard),
                                 pointer(self.support), pointer(hard), pointer(support))
        return hard, support

    def path(self, banks, *, by_letter=False):
        support = np.empty(len(banks))
        letters = np.empty((len(banks), self.a)) if by_letter else None
        self.library.js1789_score(self.handle, self.a, len(banks), pointer(banks),
                                  pointer(support), pointer(letters) if by_letter else None)
        return (support, letters) if by_letter else support

    def beam(self, order, width, base=None, retained=1):
        """Assign all letters, or reassign a suffix of a layout in one move."""
        grid = np.arange(self.n, dtype=np.int16)
        bank = np.array([([0] if base is None else list(base[order[i]] for i in range(retained)))],
                        dtype=np.uint8)
        cost = np.zeros(1)
        for depth, x in enumerate(order[retained:], retained):
            scores = np.broadcast_to(cost[:, None], (len(bank), self.n)).copy()
            valid = np.ones(scores.shape, dtype=bool)
            for j, y in enumerate(order[:depth]):
                offset = (grid - bank[:, [j]]) % self.n
                valid &= (offset > 1) & (offset < self.n - 1) & (self.hard[y, x, offset] == 0)
                scores += self.support[y, x, offset]
            scores[~valid] = -np.inf
            flat = scores.ravel()
            if len(flat) > width:
                chosen = np.argpartition(-flat, width - 1)[:width]
                # Resolve cutoff ties deterministically by parent/site index.
                cutoff = flat[chosen].min()
                better = np.flatnonzero(flat > cutoff)
                tied = np.flatnonzero(flat == cutoff)[:width - len(better)]
                chosen = np.concatenate((better, tied))
            else:
                chosen = np.arange(len(flat))
            chosen = chosen[np.isfinite(flat[chosen])]
            if not len(chosen):
                return np.empty((0, self.a), np.uint8)
            chosen = chosen[np.lexsort((chosen, -flat[chosen]))]
            parent, column = np.divmod(chosen, self.n)
            bank = np.column_stack((bank[parent], column.astype(np.uint8)))
            cost = flat[chosen]
        return np.ascontiguousarray(bank[:, np.argsort(order)])

    def masks(self, bank, alternatives):
        full = (1 << self.a) - 1
        masks = set()

        def add(group):
            mask = sum(1 << x for x in group)
            if mask & (1 << self.anchor):
                mask ^= full
            if 2 <= mask.bit_count() <= self.a - 2:
                masks.add(mask)

        circle = sorted(range(self.a), key=bank.__getitem__)
        for start in range(self.a):
            rotated = circle[start:] + circle[:start]
            for size in range(2, self.a):
                add(rotated[:size])
        links = np.array([[max(0., self.support[x, y, (bank[y] - bank[x]) % self.n])
                           for y in range(self.a)] for x in range(self.a)])
        for first in range(self.a):
            selected, others = [first], set(range(self.a)) - {first}
            connectivity = links[first].copy()
            while others:
                x = max(others, key=lambda y: (connectivity[y], -y))
                selected.append(x)
                others.remove(x)
                connectivity += links[x]
                add(selected)
        for alternative in alternatives:
            groups = {}
            for x, (p, q) in enumerate(zip(bank, alternative, strict=True)):
                groups.setdefault((q - p) % self.n, []).append(x)
            for group in groups.values():
                add(group)
        return np.array(sorted(masks), dtype=np.uint32)

    def neighbors(self, bank, alternatives, width, *, local=True, blocks=True):
        masks = self.masks(bank, alternatives) if blocks else np.empty(0, dtype=np.uint32)
        capacity = self.n * (len(masks) + self.a * (2 * width**2 + 1)) + self.a**2
        result = np.empty((capacity, self.a), dtype=np.uint8)
        n = self.library.js1789_moves(self.n, self.a, self.anchor, width,
                                      pointer(packed([bank])), pointer(self.hard), pointer(self.support),
                                      len(masks), pointer(masks), int(local), pointer(result), capacity)
        assert n < capacity
        return result[:n]

    def exact(self):
        # Full domain on small decks. Every bank goes through the combined score.
        order = [self.anchor, *(x for x in range(self.a) if x != self.anchor)]
        candidates = self.beam(order, self.n ** (self.a - 1))
        hard, score = self.pair(candidates)
        assert np.all(hard == 0)
        return [(float(s), bytes(row)) for s, row in zip(score + self.path(candidates), candidates, strict=True)]


def diverse(banks, count, distance=3):
    picks = []
    for bank in banks:
        if all(sum(p != q for p, q in zip(bank, previous, strict=True)) >= distance for previous in picks):
            picks.append(bank)
            if len(picks) == count:
                break
    return picks


def fit(packet, library, rule, *, independent=False, start=None):
    contradiction = reset_contradiction(packet)
    if contradiction and not independent:
        return dict(status="PROVED_KEYLESS", witness=contradiction), []
    residual = IndependentResidual(packet) if independent else Residual(packet)
    obj = Objective(packet, library, residual=residual)
    try:
        return search(obj, rule, start=start)
    finally:
        obj.close()


def search(obj, rule, start=None):
    rng = Random(rule["search_seed"])
    pool, explored = {}, set()
    work = Counter()

    def add(banks, stage):
        fresh = []
        for row in banks:
            key = bytes(row)
            if key not in explored:
                explored.add(key)
                fresh.append(key)
        if not fresh:
            return {}
        array = np.frombuffer(b"".join(fresh), np.uint8).reshape(-1, obj.a)
        hard, support = obj.pair(array)
        assert np.all(hard == 0)
        updates = {b: float(s) for b, s in zip(fresh, support, strict=True)}
        pool.update(updates)
        work[stage] += len(updates)
        return updates

    def orders():
        for i in range(rule["orders"]):
            selected, remaining = [obj.anchor], set(range(obj.a)) - {obj.anchor}
            preferences = [1. if i == 0 else rng.uniform(.55, 1.5) for _ in range(obj.a)]
            strength = obj.information[obj.anchor].copy()
            while remaining:
                x = max(remaining, key=lambda y: (preferences[y] * strength[y], -y))
                selected.append(x)
                remaining.remove(x)
                strength += obj.information[x]
            yield selected

    if start is None:
        for order in orders():
            add(obj.beam(order, rule["beam_width"]), "beam")
    else:
        add([start], "wrong_offset_start")
    if not pool:
        return dict(status="NO_LEGAL_BANK", used=obj.used, anchor=obj.used[obj.anchor]), []

    seed_picks = list(pool)
    for move in range(rule["rounds"]):
        ordered = ranked(pool, max(192, rule["seeds"] * 12))
        bases = diverse(ordered, rule["seeds"]) if start is None else ordered[:1]
        for base in bases:
            add(obj.neighbors(base, ordered[:48], rule["repair_width"]), "joint_moves")
        if move == 0 and start is None:
            seed_picks = bases
        if len(pool) > 3 * rule["pair_pool"]:
            pool = {bank: pool[bank] for bank in ranked(pool, 2 * rule["pair_pool"])}

    if start is None:
        ordered = ranked(pool, max(192, rule["seeds"] * 12))
        for base in diverse(ordered, rule["weak_seeds"], 2):
            moves = add(obj.neighbors(base, (), 1, blocks=False), "margin_probe")
            # Estimate each reader's margin from jointly legal neighbors.
            margins = np.full(obj.a, np.inf)
            for candidate, score in sorted(moves.items(), key=lambda row: -row[1])[:2048]:
                for x, (old, new) in enumerate(zip(base, candidate, strict=True)):
                    if old != new:
                        margins[x] = min(margins[x], pool[base] - score)
            # Missing probes (previously visited neighbors) also get a chance in
            # the count-independent pair-information order.
            weak = sorted((x for x in range(obj.a) if x != obj.anchor),
                          key=lambda x: (margins[x], obj.information[x].sum(), x))
            information = sorted(weak, key=lambda x: (obj.information[x].sum(), x))
            for queue in (weak, information):
                tail = queue[:rule["weak_width"]]
                head = [x for x in range(obj.a) if x not in tail]
                add(obj.beam(head + tail, rule["weak_beam"], base, len(head)), "weak_beam")

    best_pairs = ranked(pool, rule["pair_pool"])
    if start is not None and start not in best_pairs:
        pool[start] = float(obj.pair(packed([start]))[1][0])
        best_pairs.append(start)
    scores = {}
    components = {}

    def grade(banks):
        fresh = [bank for bank in banks if bank not in scores]
        for first in range(0, len(fresh), 128):
            batch = fresh[first:first + 128]
            rows = np.frombuffer(b"".join(batch), np.uint8).reshape(-1, obj.a)
            for bank, correction in zip(batch, obj.path(rows), strict=True):
                components[bank] = float(correction)
                scores[bank] = pool[bank] + rule["path_weight"] * float(correction)

    grade(best_pairs)
    for base in diverse(ranked(scores, 256), rule["combined_seeds"], 2):
        neighborhood = obj.neighbors(base, seed_picks[:48], rule["repair_width"])
        add(neighborhood, "combined_moves")
        remaining = {key: pool[key] for row in neighborhood
                     if (key := bytes(row)) not in scores and key in pool}
        grade(ranked(remaining, rule["combined_neighbors"]))
    order = ranked(scores, rule["bank_cap"])
    return dict(status="RANKED", used=obj.used, anchor=obj.used[obj.anchor],
                candidates=len(order), work=dict(work), initial=tuple(seed_picks[:1][0]) if seed_picks else None,
                best_pair=tuple(best_pairs[0]), path_pairs=len(obj.paths)), [
        (tuple(bank), pool[bank], components[bank], scores[bank]) for bank in order]
