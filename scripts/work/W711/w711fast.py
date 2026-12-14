"""W711 primary exact search: branch on each event's pause/draw status, prune with an interval DP.

An event (card slot x, previous-glyph slot y) in pool [a,b] has n = |[a,b]| - [y in [a,b]] choices and index
idx = x - a - [a <= y < x].  Law 'pause': n == 1 -> no advance (idx is 0 automatically); n >= 2 -> advance, need
idx == R(n, s).  Law 'always': advance every event, need idx == R(n, s) (R(1, s) = 0).
For 'pause' the draw count of later events depends on earlier pause/draw outcomes, so the search branches on the
outcome of each event whose outcome is not forced by the intervals still alive.  Every partition is counted in
exactly one leaf (outcomes are a function of the partition), so leaf DP counts add up to the exact total.
"""
import numpy as np
from w711lib import R, states

N = 83


class Intervals:
    def __init__(self, nslots=N):
        self.N = nslots
        A, B = np.triu_indices(nslots)
        self.a = A.astype(np.int64)
        self.b = B.astype(np.int64)
        self.M = len(A)
        self.id = -np.ones((nslots, nslots), dtype=np.int64)
        self.id[A, B] = np.arange(self.M)
        self.cont = [np.nonzero((self.a <= x) & (x <= self.b))[0] for x in range(nslots)]
        self.cache = {}

    def nidx(self, x, y):
        key = (x, y)
        r = self.cache.get(key)
        if r is None:
            ids = self.cont[x]
            a, b = self.a[ids], self.b[ids]
            iny = ((a <= y) & (y <= b)).astype(np.int64)
            n = b - a + 1 - iny
            idx = x - a - ((a <= y) & (y < x)).astype(np.int64)
            r = (ids, n, idx)
            self.cache[key] = r
        return r


def rtable(st, nslots=N):
    """rt[d][n] = R(n, st[d]) for n in 0..nslots (n=0 unused)."""
    return np.array([[0] + [R(n, s) for n in range(1, nslots + 1)] for s in st], dtype=np.int64)


def dp_reach(alive, I):
    """Bitset of achievable pool counts for a full partition using alive intervals."""
    nslots = I.N
    reach = [0] * (nslots + 1)
    reach[0] = 1
    amat = np.zeros((nslots, nslots), dtype=bool)
    amat[I.a, I.b] = alive
    for b in range(nslots):
        r = 0
        for a in np.flatnonzero(amat[:b + 1, b]):
            r |= reach[a]
        reach[b + 1] = r << 1
    return reach[nslots]


def dp_count(alive, I, A):
    nslots = I.N
    amat = np.zeros((nslots, nslots), dtype=bool)
    amat[I.a, I.b] = alive
    f = [None] * (nslots + 1)
    f[0] = {0: 1}
    for b in range(nslots):
        acc = {}
        for a in np.flatnonzero(amat[:b + 1, b]):
            for k, c in f[a].items():
                if k + 1 <= A:
                    acc[k + 1] = acc.get(k + 1, 0) + c
        f[b + 1] = acc
    return f[nslots].get(A, 0)


def dp_partitions(alive, I, A, limit=50):
    """Enumerate up to `limit` partitions (lists of (a,b)) into exactly A alive intervals."""
    nslots = I.N
    amat = np.zeros((nslots, nslots), dtype=bool)
    amat[I.a, I.b] = alive
    # backward reach: can suffix starting at e be cut into k pools
    suf = [0] * (nslots + 1)
    suf[nslots] = 1
    for e in range(nslots - 1, -1, -1):
        r = 0
        for b in np.flatnonzero(amat[e, e:]) + e:
            r |= suf[b + 1]
        suf[e] = r << 1
    out = []

    def rec(e, k, cur):
        if len(out) >= limit:
            return
        if e == nslots:
            if k == 0:
                out.append(list(cur))
            return
        for b in np.flatnonzero(amat[e, e:]) + e:
            if k >= 1 and (suf[b + 1] >> (k - 1)) & 1:
                cur.append((int(e), int(b)))
                rec(b + 1, k - 1, cur)
                cur.pop()

    rec(0, A, [])
    return out


class Exact:
    def __init__(self, evp, st, law, A, I=None, cap=2_000_000, check_every=6, keep=20):
        self.evp, self.law, self.A = evp, law, A
        self.I = I or Intervals()
        self.rt = rtable(st[:max(len(e) for e in evp) + 2], self.I.N)
        self.cap, self.check_every, self.keep = cap, check_every, keep
        # lockstep schedule: (panel, event index)
        L = max(len(e) for e in evp)
        self.sched = [(m, k) for k in range(L) for m in range(len(evp)) if k < len(evp[m])]
        self.nodes = 0
        self.capped = False
        self.total = 0
        self.leaves = 0
        self.survivor_alive = []
        self.deaths = {}  # schedule position of death -> count
        self.maxpos = 0

    def feasible(self, alive):
        return (dp_reach(alive, self.I) >> self.A) & 1

    def run(self):
        alive = np.ones(self.I.M, dtype=bool)
        drw = [0] * len(self.evp)
        if self.feasible(alive):
            self.go(alive, drw, 0)
        return self

    def go(self, alive, drw, pos):
        self.nodes += 1
        if self.nodes > self.cap:
            self.capped = True
            return
        pause_law = self.law == "pause"
        rt, I = self.rt, self.I
        since = 0
        while pos < len(self.sched):
            m, k = self.sched[pos]
            x, y = self.evp[m][k]
            ids, n, idx = I.nidx(x, y)
            al = alive[ids]
            d = drw[m]
            okd = (idx == rt[d + 1][n])
            if pause_law:
                okd &= n >= 2
                okp = n == 1
                cp = bool(np.any(al & okp))
                cd = bool(np.any(al & okd))
                if cp and cd:
                    self.maxpos = max(self.maxpos, pos)
                    for choice in (0, 1):
                        a2 = alive.copy()
                        d2 = list(drw)
                        if choice == 0:
                            a2[ids] = al & okp
                        else:
                            a2[ids] = al & okd
                            d2[m] = d + 1
                        if self.feasible(a2):
                            self.go(a2, d2, pos + 1)
                        else:
                            self.deaths[pos] = self.deaths.get(pos, 0) + 1
                        if self.capped:
                            return
                    return
                if cp:
                    new = al & okp
                elif cd:
                    new = al & okd
                    drw = list(drw)
                    drw[m] = d + 1
                else:
                    self.deaths[pos] = self.deaths.get(pos, 0) + 1
                    self.maxpos = max(self.maxpos, pos)
                    return
            else:
                new = al & okd
                drw = list(drw)
                drw[m] = d + 1
                if not new.any():
                    self.deaths[pos] = self.deaths.get(pos, 0) + 1
                    self.maxpos = max(self.maxpos, pos)
                    return
            if not np.array_equal(new, al):
                alive = alive.copy()
                alive[ids] = new
                since += 1
                if since >= self.check_every:
                    since = 0
                    if not self.feasible(alive):
                        self.deaths[pos] = self.deaths.get(pos, 0) + 1
                        self.maxpos = max(self.maxpos, pos)
                        return
            pos += 1
        self.maxpos = max(self.maxpos, pos)
        self.leaves += 1
        c = dp_count(alive, I, self.A)
        if c:
            self.total += c
            if len(self.survivor_alive) < self.keep:
                self.survivor_alive.append(alive.copy())
        else:
            self.deaths[pos] = self.deaths.get(pos, 0) + 1
