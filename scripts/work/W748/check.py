"""Independent certificate checker and physical encoder for W748.

Uses physical forward lists only: L = B minus previous glyph, then for each history bit oldest first
gather new[i] = old[row[i]] or scatter new[row[i]] = old[i] with the RAW shuffled rows; the rank of an
emitted glyph g is L.index(g). No inverse tables from the solver are used.
"""
import sys
from functools import lru_cache


class Phys:
    def __init__(self, B, raw_rows, direction, start, m=3, previous0=None):
        self.B = list(B)
        self.raw = [list(r) for r in raw_rows]
        self.direction = direction
        self.start = start
        self.m = m
        self.prev0 = previous0 if previous0 is not None else (self.B[0] if start == 1 else 5)
        self._cache = {}

    def lst(self, prev, hist):
        key = (prev, hist)
        v = self._cache.get(key)
        if v is None:
            L = [c for c in self.B if c != prev]
            for b in hist:
                row = self.raw[b]
                if self.direction == 'g':
                    L = [L[row[i]] for i in range(len(L))]
                else:
                    new = [None] * len(L)
                    for i in range(len(L)):
                        new[row[i]] = L[i]
                    L = new
            v = (L, {g: i for i, g in enumerate(L)})
            self._cache[key] = v
        return v

    def rank(self, prev, hist, glyph):
        return self.lst(prev, hist)[1][glyph]

    def encode(self, ranks_bits):
        """ranks_bits: list of (rank, bit). Returns payload glyphs."""
        prev, hist, out = self.prev0, (), []
        for r, b in ranks_bits:
            g = self.lst(prev, hist)[0][r]
            out.append(g)
            prev = g
            hist = (hist + (b,))[-self.m:]
        return out


def max_matching(edges):
    edges = sorted(set(tuple(sorted(e)) for e in edges))
    best = 0

    def go(i, used, cur):
        nonlocal best
        if cur + len(edges) - i <= best:
            return
        if i == len(edges):
            best = max(best, cur)
            return
        a, b = edges[i]
        if a not in used and b not in used:
            go(i + 1, used | {a, b}, cur + 1)
        go(i + 1, used, cur)
    go(0, frozenset(), 0)
    return best


class Checker:
    """panels: list of payload glyph lists (already truncated per arm); copies: list of (pa, pb, t)."""

    def __init__(self, phys, panels, copies, cap):
        self.ph, self.panels, self.cap = phys, panels, cap
        self.copy = {}
        for c, (a, b, t) in enumerate(copies):
            self.copy[(a, t)] = (c, 0)
            self.copy[(b, t)] = (c, 1)
        self.stats = dict(nodes=0, cap_leaves=0, copy_leaves=0, witnesses=0)

    def prev_at(self, p, t):
        return self.ph.prev0 if t == 0 else self.panels[p][t - 1]

    def propagate(self, bits, fronts, cr):
        """fronts: list of [t, hist]; mutates. Returns False on copy conflict."""
        for p, w in enumerate(self.panels):
            t, hist = fronts[p]
            while t < len(w):
                r = self.ph.rank(self.prev_at(p, t), hist, w[t])
                key = self.copy.get((p, t))
                if key is not None:
                    c, side = key
                    cr[c][side] = r
                    other = cr[c][1 - side]
                    if other is not None and other != r:
                        fronts[p] = [t, hist]
                        return False
                if r not in bits:
                    break
                hist = (hist + (bits[r],))[-self.ph.m:]
                t += 1
            fronts[p] = [t, hist]
        return True

    def pending(self, fronts):
        out = []
        for p, w in enumerate(self.panels):
            t, hist = fronts[p]
            if t < len(w):
                out.append(self.ph.rank(self.prev_at(p, t), hist, w[t]))
        return out

    K = 4

    def _rank_at(self, p, t, hist):
        w = self.panels[p]
        return self.ph.rank(self.prev_at(p, t), hist, w[t])

    def bound(self, bits, fronts, strong=True):
        m = self.ph.m
        P = set()
        for p, w in enumerate(self.panels):
            t, hist = fronts[p]
            if t < len(w):
                P.add(self._rank_at(p, t, hist))
        forced, edges = set(), []
        for p, w in enumerate(self.panels):
            t, hist = fronts[p]
            if t >= len(w):
                continue
            q = self._rank_at(p, t, hist)
            z = []
            for b in (0, 1):
                tt, h, zb = t + 1, (hist + (b,))[-m:], None
                while tt < len(w):
                    r = self._rank_at(p, tt, h)
                    bb = b if r == q else bits.get(r)
                    if bb is None:
                        zb = r
                        break
                    h = (h + (bb,))[-m:]
                    tt += 1
                z.append(zb)
            if not all(x is not None and x not in P for x in z):
                continue
            if z[0] == z[1]:
                forced.add(z[0])
            else:
                edges.append(tuple(z))
        base = len(forced) + max_matching([e for e in edges if e[0] not in forced and e[1] not in forced])
        best = base
        if strong:
            fr = []
            for p, w in enumerate(self.panels):
                t, hist = fronts[p]
                if t >= len(w):
                    continue
                st = dict(min=10**9, terr=set())

                def go(t, h, depth, extra, counted):
                    while t < len(w):
                        r = self._rank_at(p, t, h)
                        b = bits.get(r, extra.get(r))
                        if b is None:
                            cnt = r not in P
                            dup = r in counted
                            if depth == self.K:
                                if cnt:
                                    st['terr'].add(r)
                                st['min'] = min(st['min'], len(counted) + (1 if cnt and not dup else 0))
                                return
                            add = cnt and not dup
                            if cnt:
                                st['terr'].add(r)
                            c2 = counted + [r] if add else counted
                            for bb in (0, 1):
                                e2 = dict(extra)
                                e2[r] = bb
                                go(t + 1, (h + (bb,))[-m:], depth + 1, e2, c2)
                            return
                        h = (h + (b,))[-m:]
                        t += 1
                    st['min'] = min(st['min'], len(counted))
                go(t, hist, 0, {}, [])
                if st['min'] > 0:
                    fr.append((st['min'], st['terr'], p))
            fr.sort(key=lambda x: (-x[0], len(x[1]), x[2]))
            S, total = set(), 0
            for mc, terr, p in fr:
                if terr & S:
                    continue
                S |= terr
                total += mc
            f2 = {r for r in forced if r not in S}
            res = [e for e in edges if e[0] not in S and e[1] not in S and e[0] not in f2 and e[1] not in f2]
            best = max(best, total + len(f2) + max_matching(res))
        return len(bits) + len(P) + best

    def check(self, lines):
        """Replay a preorder certificate. Returns 'EMPTY' if every leaf is a verified contradiction,
        'WITNESS' if the certificate ends in a verified witness; raises on any failure."""
        it = iter(lines)
        sys.setrecursionlimit(10000)

        def node(bits, fronts, cr):
            self.stats['nodes'] += 1
            line = next(it).split()
            ok = self.propagate(bits, fronts, cr)
            if line[0] == 'X':
                assert not ok, 'claimed copy conflict not reproduced'
                self.stats['copy_leaves'] += 1
                return False
            assert ok, 'unclaimed copy conflict'
            pend = self.pending(fronts)
            if line[0] == 'W':
                assert not pend
                assert len(bits) <= self.cap
                self.stats['witnesses'] += 1
                self.witness = dict(bits)
                return True
            if line[0] == 'C':
                lb = self.bound(bits, fronts)
                assert lb > self.cap, ('bound not reproduced', lb, line)
                self.stats['cap_leaves'] += 1
                return False
            assert line[0] == 'B'
            q = int(line[1])
            assert q in pend and q not in bits, 'branch rank not pending'
            for b in (0, 1):
                nb = dict(bits)
                nb[q] = b
                if node(nb, [list(f) for f in fronts], [list(c) for c in cr]):
                    return True
            return False

        ncopy = 1 + max([c for c, _ in self.copy.values()], default=-1)
        res = node({}, [[0, ()] for _ in self.panels], [[None, None] for _ in range(ncopy)])
        rest = next(it, None)
        assert rest is None, 'trailing certificate lines'
        return 'WITNESS' if res else 'EMPTY'


def replay_witness(phys, panels, copies, bits, cap):
    """Decode every panel with the witness bits by physical lists and re-encrypt exactly."""
    ranks_all = []
    used = set()
    for p, w in enumerate(panels):
        hist, prev, seq = (), phys.prev0, []
        for g in w:
            r = phys.rank(prev, hist, g)
            assert r in bits, 'witness misses a rank'
            seq.append((r, bits[r]))
            used.add(r)
            hist = (hist + (bits[r],))[-phys.m:]
            prev = g
        assert phys.encode(seq) == list(w), 're-encryption differs'
        ranks_all.append([r for r, _ in seq])
    for a, b, t in copies:
        assert ranks_all[a][t] == ranks_all[b][t]
    assert len(used) <= cap
    return ranks_all, len(used)
