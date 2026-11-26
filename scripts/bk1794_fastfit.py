"""Single-worker acceleration for replaying the exact 1789 ranked payloads."""
import ctypes
from collections import Counter
from itertools import accumulate, combinations

import numpy as np

from jl1778_signal import shared_depth
from js1789_fit import Objective, pointer
from sp1788_paths import HORIZON, observations


class FastObjective(Objective):
    def __init__(self, packet, library, *, n=83, residual):
        self.n = n
        counts = Counter(x for body in packet["crib"] for x in body)
        self.used = tuple(sorted(counts))
        self.a = len(self.used)
        self.anchor = self.used.index(min(counts, key=lambda x: (-counts[x], x)))
        self.index = {letter: i for i, letter in enumerate(self.used)}
        self.library = lib = ctypes.CDLL(str(library))
        numeric, addr = ctypes.c_int, ctypes.c_void_p
        lib.bk1794_create.argtypes = [numeric] * 3 + [addr] * 3 + [numeric, addr]
        lib.bk1794_create.restype = addr
        lib.js1789_free.argtypes = [addr]
        lib.js1789_free.restype = None
        lib.js1789_score.argtypes = [addr, numeric, numeric, addr, addr, addr]
        lib.js1789_score.restype = None
        lib.js1789_pair.argtypes = [numeric] * 3 + [addr] * 5
        lib.js1789_pair.restype = None
        lib.js1789_moves.argtypes = [numeric] * 4 + [addr] * 3 + [numeric, addr, numeric, addr, numeric]

        self.hard = np.zeros((self.a, self.a, n), dtype=np.int32)
        self.support = np.zeros_like(self.hard, dtype=np.float64)
        opposite = -np.arange(n)
        for (x, y), (p, q) in zip(combinations(self.used, 2), combinations(range(self.a), 2), strict=True):
            hard, support = np.asarray(residual.pairs[x, y]).T
            self.hard[p, q], self.support[p, q] = hard, support
            self.hard[q, p], self.support[q, p] = hard[opposite], support[opposite]
        self.information = np.ptp(self.support, axis=2) + 20 * np.ptp(self.hard, axis=2)

        text = packet["crib"]
        depths = [[shared_depth(left, right) for right in text] for left in text]
        starts = tuple(accumulate(map(len, text), initial=0))
        hops, meta, self.paths = [], [], []
        for (m, t, a, g), (k, u, b, z) in combinations(observations(packet), 2):
            common = min(t, u, depths[m][k])
            distance = t + u - 2 * common
            if distance > HORIZON:
                continue
            up = [(text[m][i], i + 1, -1) for i in range(t - 1, common - 1, -1) if text[m][i]]
            down = [(text[k][i], i + 1, 1) for i in range(common, u) if text[k][i]]
            route = up + down
            self.paths.append((a, b, t, u, g == z, distance, route))
            meta.append((self.index[a], self.index[b], t, u, g == z, distance, len(hops),
                         len(route), starts[m] + t, starts[k] + u))
            hops.extend((self.index[row], clock, direction) for row, clock, direction in route)
        meta = np.array(meta, np.int32)
        hops = np.array(hops, np.int32)
        flat = np.array([self.index[x] for body in text for x in body], np.int32)
        lengths = np.array(list(map(len, text)), dtype=np.int32)
        self.handle = lib.bk1794_create(n, self.a, len(meta), pointer(meta), pointer(hops),
                                       pointer(flat), len(text), pointer(lengths))

    def beam(self, order, width, base=None, retained=1):
        call = self.library.bk1794_beam
        call.argtypes = [ctypes.c_int] * 2 + [ctypes.c_void_p] + [ctypes.c_int] * 2 + [ctypes.c_void_p] * 4
        call.restype = ctypes.c_int
        order = np.asarray(order, dtype=np.int32)
        output = np.empty((width, self.a), dtype=np.uint8)
        size = call(self.n, self.a, pointer(order), width, retained, base,
                    pointer(self.hard), pointer(self.support), pointer(output))
        return output[:size]
