"""Stage 2 vectorized over phases: exact nested-arc single-entry test for every visited entry and m = 2..56,
two independent formulations (A: ascending y, points (y, o); B: rotated prefix sums, points (82-y, m-o) with
sentinels 0, 1, 82). Output per phase and cap 83-A: forced count and the bound sum_e 1/max feasible size."""
import numpy as np

P = 2147483647
G = 16807
N = 82
MTOP = 56                      # 83 - 27
MS = np.arange(2, MTOP + 1, dtype=np.int64)


class Cell:
    def __init__(self, cons):
        self.entries = sorted(cons)
        T = 1 + max(t for v in cons.values() for _, t in v)
        self.T = T
        # formulation A rows: per entry [start sentinel (y=0,o=0)] + visits ascending y + [end sentinel (81, m-1)]
        ya, ta, kind_a, seg_a = [], [], [], []
        # formulation B rows: per entry sentinels q=0 (v=0), q=1 (v=1), visits by q = 82-y ascending, q=82 (v=m)
        qb, tb, kind_b, seg_b = [], [], [], []
        for e in self.entries:
            vis = cons[e]
            seg_a.append(len(ya))
            ya.append(0); ta.append(0); kind_a.append(0)
            for y, t in sorted(vis):
                ya.append(y); ta.append(t); kind_a.append(1)
            ya.append(N - 1); ta.append(0); kind_a.append(2)
            seg_b.append(len(qb))
            pts = [(0, 0, 3), (1, 0, 4)] + sorted(((N - y), t, 1) for y, t in vis) + [(N, 0, 5)]
            pts.sort(key=lambda z: z[0])
            for q, t, k in pts:
                qb.append(q); tb.append(t); kind_b.append(k)
        self.ya, self.ta, self.ka = np.array(ya), np.array(ta), np.array(kind_a)
        self.qb, self.tb, self.kb = np.array(qb), np.array(tb), np.array(kind_b)
        self.seg_a, self.seg_b = np.array(seg_a), np.array(seg_b)
        # boundary diffs (row i -> i+1 crossing entries) are ignored
        self.cross_a = np.zeros(len(ya) - 1, bool)
        self.cross_a[self.seg_a[1:] - 1] = True
        self.cross_b = np.zeros(len(qb) - 1, bool)
        self.cross_b[self.seg_b[1:] - 1] = True

    def draws(self, sigmas):
        sig = np.asarray(sigmas, dtype=np.int64)
        out = np.empty((len(sig), self.T), np.int64)
        s = sig.copy()
        for t in range(self.T):
            s = (s * G) % P
            out[:, t] = s
        return out

    def feasible_A(self, dr, sampler):
        """(phases, entries, len(MS)) bool via formulation A."""
        s = dr[:, self.ta]                                  # (ph, rows)
        m = MS[None, None, :]
        if sampler == "R":
            o = ((m - 1) * s[:, :, None] + P // 2) // P
        else:
            o = (m * s[:, :, None]) // P
        o = np.where((self.ka == 0)[None, :, None], 0, o)
        o = np.where((self.ka == 2)[None, :, None], m - 1, o)
        do = np.diff(o, axis=1)
        dy = np.diff(self.ya)[None, :, None]
        ok = ((do >= 0) & (do <= dy)) | self.cross_a[None, :, None]
        return np.logical_and.reduceat(ok, self.seg_a, axis=1)  # includes the trailing cross diff -> True; fine

    def feasible_B(self, dr, sampler):
        s = dr[:, self.tb]
        m = MS[None, None, :]
        if sampler == "R":
            o = ((m - 1) * s[:, :, None] + P // 2) // P
        else:
            o = (m * s[:, :, None]) // P
        v = m - o
        k = self.kb[None, :, None]
        v = np.where(k == 3, 0, v)
        v = np.where(k == 4, 1, v)
        v = np.where(k == 5, m, v)
        dv = np.diff(v, axis=1)
        dq = np.diff(self.qb)[None, :, None]
        ok = ((dv >= 0) & (dv <= dq)) | self.cross_b[None, :, None]
        return np.logical_and.reduceat(ok, self.seg_b, axis=1)

    def bounds(self, feas, A):
        """feas (ph, entries, ms). Returns forced count, frac bound (float) per phase for cap 83-A."""
        cap = 83 - A
        f = feas[:, :, : cap - 1]                           # m = 2..cap
        any_ok = f.any(axis=2)
        idx = np.where(any_ok, cap - 1 - np.argmax(f[:, :, ::-1], axis=2) + 1, 1)  # largest feasible m
        maxm = np.where(any_ok, idx, 1)
        forced = (~any_ok).sum(axis=1)
        frac = (1.0 / maxm).sum(axis=1) + (N - len(self.entries)) / cap
        return forced, frac, maxm


def run_cell(cons, kept, batch=96, As=(27, 30, 37)):
    """kept: list of (k, sigma, Fq). Returns per (sampler, A) arrays and a verification flag."""
    c = Cell(cons)
    res = {}
    for samp in ("R", "F"):
        for A in As:
            res[(samp, A)] = {"forced": [], "frac": [], "Fq": [], "k": [], "sigma": []}
    for i in range(0, len(kept), batch):
        chunk = kept[i:i + batch]
        dr = c.draws([s for _, s, _ in chunk])
        for samp in ("R", "F"):
            fa = c.feasible_A(dr, samp)
            fb = c.feasible_B(dr, samp)
            assert np.array_equal(fa, fb), "formulations disagree"
            for A in As:
                forced, frac, _ = c.bounds(fa, A)
                r = res[(samp, A)]
                r["forced"] += forced.tolist(); r["frac"] += frac.tolist()
                r["Fq"] += [x[2] for x in chunk]; r["k"] += [x[0] for x in chunk]; r["sigma"] += [x[1] for x in chunk]
    return res, c
