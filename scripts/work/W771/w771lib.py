"""W771 library: lag profile of glyph coincidences between unrelated panels, structure-matched nulls.

Structure: slots = union-find classes of (panel, c) nodes (opening tree + equal positions inside declared windows).
Cells at lag L: distinct slot pairs (p at t, q at t+L), eligible, not contained in one panel. Event = equal glyphs.
N1: penalised swap chain inside units (slots with the same member set); its law restricted to arrangements meeting
all must-differ constraints is uniform; only chains that are valid at the recording time are kept.
N3: Gibbs sampler, uniform labels on the same structure.
"""
import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
_REPO = HERE.parents[2] if len(HERE.parents) > 2 else HERE
if HERE.name == 'W771' and HERE.parent.name == 'work' and (_REPO / 'data/derived/messages.json').exists():
    IN = {'messages.json': _REPO / 'data/derived/messages.json', 'trigrams.csv': _REPO / 'data/derived/trigrams.csv',
          'deck.json': _REPO / 'results/work/W671/deck.json',
          'ATLAS.json': _REPO / 'results/eye_passage_context_atlas_20261029/ATLAS.json'}
    OUT = _REPO / 'results/work/W771'
else:
    IN = {k: HERE / 'in' / k for k in ('messages.json', 'trigrams.csv', 'deck.json', 'ATLAS.json')}
    OUT = HERE / 'out'
OUT.mkdir(parents=True, exist_ok=True)

P = 2147483647
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
SHORT = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
G1, G2 = {0, 1, 2}, {6, 7, 8}
WINDOWS = {(0, 1): (25, 55), (6, 8): (21, 42), (6, 7): (21, 42), (7, 8): (21, 42)}
MAXLAG = 30
FIXED_UPTO = 2  # c0, c1, c2 fixed
BETA = 3.0


def start_of(p, q):
    if p in G1 and q in G1:
        return 55
    if p in G2 and q in G2:
        return 42
    return 2


# ------------------------------------------------------------------ data
def load_eyes():
    d = json.loads(IN['messages.json'].read_bytes())["messages"]
    msgs = [list(d[n]["values"]) for n in NAMES]
    rec = {n: {} for n in NAMES}
    with open(IN['trigrams.csv'], newline="") as f:
        for row in csv.DictReader(f):
            dg = row["digits_base5"]
            v = int(dg[0]) * 25 + int(dg[1]) * 5 + int(dg[2])
            assert v == int(row["value"])
            rec[row["message"]][int(row["index"])] = v
    for n, m in zip(NAMES, msgs):
        assert [rec[n][i] for i in range(len(rec[n]))] == m, n
    for m in msgs:
        assert all(0 <= v <= 82 for v in m) and all(m[i] != m[i + 1] for i in range(len(m) - 1))
        assert m[1] == 66 and m[2] == 5
    return msgs


def deck():
    d = json.loads(IN['deck.json'].read_bytes())
    D = d["deck"]
    assert D[74:] == [50, 80, 36, 76, 63, 34, 27, 77, 33]
    return D


def atlas_set():
    """Set of aligned (p, t, q, t2) panel cells (raw clocks) for all 18 passages, both orientations."""
    a = json.loads(IN['ATLAS.json'].read_bytes())
    out, rows = set(), []
    for r in a['rows']:
        X, Y = SHORT.index(r['bodies'][0]), SHORT.index(r['bodies'][1])
        (a1, b1), (a2, b2) = r['coordinates']
        assert b1 - a1 == b2 - a2
        rows.append((r['id'], SHORT[X], SHORT[Y], a1 + 1, a2 + 1, b1 - a1))
        for i in range(b1 - a1):
            tX, tY = a1 + i + 1, a2 + i + 1
            out.add((X, tX, Y, tY))
            out.add((Y, tY, X, tX))
    return out, rows


# ------------------------------------------------------------------ structure
class Structure:
    def __init__(self, rows, windows=WINDOWS, start=start_of, fixed_upto=FIXED_UPTO, atlas=None, maxlag=MAXLAG):
        self.rows = rows
        n = len(rows)
        self.n = n
        lens = [len(r) for r in rows]
        self.lens = lens
        nid = {}
        for p in range(n):
            for c in range(lens[p]):
                nid[(p, c)] = len(nid)
        par = list(range(len(nid)))

        def find(x):
            while par[x] != x:
                par[x] = par[par[x]]
                x = par[x]
            return x

        def union(x, y):
            x, y = find(x), find(y)
            if x != y:
                par[max(x, y)] = min(x, y)

        self.first_diff = {}
        must = set()
        for p in range(n):
            for q in range(p + 1, n):
                m = min(lens[p], lens[q])
                f = next((c for c in range(1, m) if rows[p][c] != rows[q][c]), None)
                self.first_diff[(p, q)] = f
                top = m if f is None else f
                for c in range(1, top):
                    union(nid[(p, c)], nid[(q, c)])
                w = windows.get((p, q))
                if w:
                    for c in range(w[0], min(w[1], m - 1) + 1):
                        if rows[p][c] == rows[q][c]:
                            union(nid[(p, c)], nid[(q, c)])
        roots = {}
        self.slot = [[0] * lens[p] for p in range(n)]
        sval, sclock, smem = [], [], []
        for p in range(n):
            for c in range(lens[p]):
                r = find(nid[(p, c)])
                if r not in roots:
                    roots[r] = len(roots)
                    sval.append(rows[p][c])
                    sclock.append(c)
                    smem.append(set())
                s = roots[r]
                assert sval[s] == rows[p][c] and sclock[s] == c
                smem[s].add(p)
                self.slot[p][c] = s
        self.ns = len(sval)
        self.val = np.array(sval, dtype=np.int16)
        self.clock = np.array(sclock)
        self.mem = [frozenset(m) for m in smem]
        for p in range(n):
            for c in range(lens[p] - 1):
                must.add((self.slot[p][c], self.slot[p][c + 1]))
        for (p, q), f in self.first_diff.items():
            if f is not None:
                must.add((self.slot[p][f], self.slot[q][f]))
            w = windows.get((p, q))
            if w:
                for c in range(w[0], min(w[1], min(lens[p], lens[q]) - 1) + 1):
                    if rows[p][c] != rows[q][c]:
                        must.add((self.slot[p][c], self.slot[q][c]))
        must = {(a, b) for a, b in must if max(sclock[a], sclock[b]) > fixed_upto}  # fixed-fixed pairs never move
        nb = [set() for _ in range(self.ns)]
        for a, b in must:
            assert a != b and self.val[a] != self.val[b]
            nb[a].add(b)
            nb[b].add(a)
        self.maxdeg = max(len(x) for x in nb)
        NB = np.full((self.ns + 1, self.maxdeg), self.ns, dtype=np.int64)  # pad -> dummy slot ns (value -1)
        for s, x in enumerate(nb):
            NB[s, :len(x)] = sorted(x)
        self.NB = NB
        self.nmust = len({(min(a, b), max(a, b)) for a, b in must})
        free = [s for s in range(self.ns) if sclock[s] > fixed_upto]
        self.free = np.array(free, dtype=np.int64)
        units = {}
        for s in free:
            units.setdefault(self.mem[s], []).append(s)
        ulist = [sorted(v) for k, v in sorted(units.items(), key=lambda kv: min(kv[1])) if len(v) >= 2]
        self.units = ulist
        self.unit_members = [sorted(SHORT[p] if n == 9 else str(p) for p in self.mem[u[0]]) for u in ulist]
        flat, ustart, usize = [], [], []
        unit_of = np.full(self.ns, -1, dtype=np.int64)
        pos_in = np.zeros(self.ns, dtype=np.int64)
        for u, sl in enumerate(ulist):
            ustart.append(len(flat))
            usize.append(len(sl))
            for k, s in enumerate(sl):
                unit_of[s] = u
                pos_in[s] = k
            flat.extend(sl)
        self.uflat = np.array(flat, dtype=np.int64)
        self.ustart = np.array(ustart, dtype=np.int64)
        self.usize = np.array(usize, dtype=np.int64)
        self.unit_of = unit_of
        self.pos_in = pos_in
        self.perm = np.array([s for s in free if unit_of[s] >= 0], dtype=np.int64)
        self.cells = self._cells(start, atlas, maxlag)

    def _cells(self, start, atlas, maxlag):
        n, lens, slot, mem = self.n, self.lens, self.slot, self.mem
        res = {}
        for L in range(maxlag + 1):
            prim, atl, raw, rawat = {}, {}, [], []
            for p in range(n):
                for q in range(n):
                    if p == q:
                        continue
                    st = start(min(p, q), max(p, q))
                    for t in range(max(3, st + 1), lens[p]):
                        t2 = t + L
                        if t2 >= lens[q]:
                            break
                        a, b = slot[p][t], slot[q][t2]
                        if mem[a] & mem[b]:
                            continue
                        key = (min(a, b), max(a, b)) if L == 0 else (a, b)
                        isat = False
                        if atlas is not None and L > 0:
                            isat = any((pp, t, qq, t2) in atlas for pp in mem[a] for qq in mem[b])
                        if isat:
                            atl[key] = True
                        else:
                            prim[key] = True
                        if L > 0 or p < q:
                            (rawat if isat else raw).append(key)
            for k in atl:
                prim.pop(k, None)
            raw = [k for k in raw if k not in atl]
            res[L] = dict(prim=np.array(sorted(prim), dtype=np.int64).reshape(-1, 2),
                          atl=np.array(sorted(atl), dtype=np.int64).reshape(-1, 2),
                          raw=np.array(raw, dtype=np.int64).reshape(-1, 2))
        return res

    def index_arrays(self, kind='prim'):
        """Concatenated (a, b) arrays and per-lag offsets for vectorised counting."""
        A, B, off = [], [], [0]
        for L in range(len(self.cells)):
            if kind == 'all':
                x = np.vstack([self.cells[L]['prim'], self.cells[L]['atl']])
            else:
                x = self.cells[L][kind]
            A.append(x[:, 0])
            B.append(x[:, 1])
            off.append(off[-1] + len(x))
        return np.concatenate(A), np.concatenate(B), np.array(off)


# ------------------------------------------------------------------ statistics
def lag_counts(V, idx, chunk=500):
    """V: (m, ns+1) values; returns (events (m, nL), cells (nL,))."""
    A, B, off = idx
    outs = []
    for k in range(0, V.shape[0], chunk):
        eq = (V[k:k + chunk, A] == V[k:k + chunk, B])
        cs = np.cumsum(eq, axis=1, dtype=np.int32)
        cs = np.concatenate([np.zeros((cs.shape[0], 1), dtype=np.int32), cs], axis=1)
        outs.append(cs[:, off[1:]] - cs[:, off[:-1]])
    return np.concatenate(outs), np.diff(off)


def summarize(E):
    """E: (m, 31) rates for L = 0..30. Returns dict of arrays: E0, Z0, rank0, S3."""
    E0 = E[:, 0]
    far = E[:, 4:31]
    far2 = np.concatenate([far, far], axis=1)  # the 54 signed lags
    mu = far2.mean(axis=1)
    sd = far2.std(axis=1, ddof=1)
    Z0 = (E0 - mu) / np.where(sd > 0, sd, np.nan)
    rank0 = 1 + 2 * (E[:, 1:] >= E0[:, None]).sum(axis=1)  # ties count against lag 0
    S3 = 2 * E[:, 1:4].sum(axis=1)
    return dict(E0=E0, Z0=Z0, rank0=rank0, S3=S3, S3E0=S3 + E0)


def rates(V, idx):
    ev, nc = lag_counts(V, idx)
    return ev / nc, ev, nc


def with_dummy(vals, m):
    V = np.empty((m, len(vals) + 1), dtype=np.int16)
    V[:, :-1] = vals
    V[:, -1] = -1
    return V


# ------------------------------------------------------------------ samplers
def swap_sweeps(S, V, sweeps, rng, beta=BETA):
    """N1 penalised swap chain on V (m, ns+1), in place. Proposal: transposition of two slots of one unit
    (symmetric); accept with prob min(1, exp(-beta * delta)), delta = change in the number of violated
    must-differ pairs. Stationary law proportional to exp(-beta * violations), uniform on valid arrangements."""
    m = V.shape[0]
    if len(S.perm) == 0:
        return V
    ar = np.arange(m)
    nsteps = int(sweeps * len(S.perm))
    for _ in range(nsteps):
        i = S.perm[rng.integers(0, len(S.perm), size=m)]
        u = S.unit_of[i]
        sz = S.usize[u]
        r = (rng.random(m) * (sz - 1)).astype(np.int64)
        r = r + (r >= S.pos_in[i])
        j = S.uflat[S.ustart[u] + r]
        vi = V[ar, i]
        vj = V[ar, j]
        nbi = S.NB[i]
        x = V[ar[:, None], nbi]
        x = np.where(nbi == j[:, None], -2, x)
        nbj = S.NB[j]
        y = V[ar[:, None], nbj]
        y = np.where(nbj == i[:, None], -2, y)
        before = (x == vi[:, None]).sum(1) + (y == vj[:, None]).sum(1)
        after = (x == vj[:, None]).sum(1) + (y == vi[:, None]).sum(1)
        d = after - before
        ok = (d <= 0) | (rng.random(m) < np.exp(-beta * np.maximum(d, 0)))
        a = ar[ok]
        V[a, i[ok]] = vj[ok]
        V[a, j[ok]] = vi[ok]
    return V


def violations(S, V):
    ns = S.ns
    a = np.repeat(np.arange(ns), S.maxdeg)
    b = S.NB[:ns].ravel()
    keep = (b < ns) & (a < b)
    a, b = a[keep], b[keep]
    return (V[:, a] == V[:, b]).sum(1)


def n1_draws(S, n, sweeps, rng, beta=BETA, batch=4000, max_rounds=60):
    """Collect n valid N1 arrangements: independent chains from the observed state, recorded at the fixed time
    (sweeps) only if valid. Returns (draws (n, ns+1), valid_share)."""
    out, tried, got = [], 0, 0
    for _ in range(max_rounds):
        if tried:
            m = int(min(batch, max(64, 1.3 * (n - got) / max(got / tried, 0.05))))
        else:
            m = min(batch, int(1.6 * n) + 16)
        V = with_dummy(S.val, m)
        swap_sweeps(S, V, sweeps, rng, beta)
        ok = violations(S, V) == 0
        tried += m
        got += int(ok.sum())
        out.append(V[ok])
        if got >= n:
            break
    D = np.concatenate(out)[:n]
    return D, got / tried


def gibbs_sweeps(S, V, sweeps, rng, K=83):
    """N3 Gibbs sampler: uniform labels on the structure (free slots c >= 3)."""
    m = V.shape[0]
    ar = np.arange(m)
    nsteps = int(sweeps * len(S.free))
    for _ in range(nsteps):
        i = S.free[rng.integers(0, len(S.free), size=m)]
        x = V[ar[:, None], S.NB[i]]
        v = rng.integers(0, K, size=m).astype(np.int16)
        bad = (x == v[:, None]).any(axis=1)
        while bad.any():
            k = np.nonzero(bad)[0]
            v[k] = rng.integers(0, K, size=len(k))
            bad[k] = (x[k] == v[k, None]).any(axis=1)
        V[ar, i] = v
    return V


def valid(S, vals):
    v = np.append(vals, -1)
    for s in range(S.ns):
        if (v[S.NB[s]] == v[s]).any():
            return False
    return True


def rows_from(S, vals):
    return [[int(vals[S.slot[p][c]]) for c in range(S.lens[p])] for p in range(S.n)]


def analytic_mean(S, idx):
    """Exact expected event count per lag under independent uniform unit permutations (constraints ignored)."""
    ns = S.ns
    dist = np.zeros((ns + 1, 83))
    for u, sl in enumerate(S.units):
        vals, c = np.unique(S.val[sl], return_counts=True)
        dist[np.array(sl)[:, None], vals[None, :]] = c / len(sl)
    for s in range(ns):
        if S.unit_of[s] < 0:
            dist[s, S.val[s]] = 1.0
    A, B, off = idx
    pr = (dist[A] * dist[B]).sum(axis=1)
    cs = np.concatenate([[0.0], np.cumsum(pr)])
    return cs[off[1:]] - cs[off[:-1]]
