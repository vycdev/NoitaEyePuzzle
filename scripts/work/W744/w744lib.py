"""W744: one stationary history table under fresh per-position masks, forks/rejoins plus scarce repeats.

Family G_d (W735): z_t = T_h(x_t), h = (x_{t-d}..x_{t-1}) (sentinel-padded), T_h an independent uniform injection
alphabet -> 0..81 per history; y_t = M_t(z_t) with the mask common to all panels at clock t; glyph = SD(B, prev)[y_t].
At an aligned clock: SD ranks equal <=> z equal (any common mask).

Edited-pair source law: Kalevala packets with W1 c1..c49 := E1, E5 c1..c31 := E4, E2 c1..c24 := E1, W4 c1..c20 := E4;
single law: W1 c25, c33, E5 c21, c28 changed; run law: W1 c25..c28, c33..c36, E5 c21..c24 changed, c28 single.
Cost: union inputs at equal ranks, forbid at unequal; bound (83 - A)^(C - V), zero on rejection.
"""
import os
import random
import sys
from collections import defaultdict, deque
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for cand in (HERE / "w735" / "in", HERE / "in"):
    if cand.exists():
        os.environ.setdefault("W720_IN", str(cand))
        break
sys.path.insert(0, str(HERE.parent / "W735"))   # repository layout scripts/work/W735
sys.path.insert(0, str(HERE.parent / "W720"))
sys.path.insert(0, str(HERE / "w735"))          # local copies
sys.path.insert(0, str(HERE / "W720"))
import w735lib as W  # noqa: E402
L = W.L

DEPTHS = (4, 5, 6, 7)
LAWS = ("single", "run")
PANELS = W.PANELS
E1, W1, E2, E4, W4, E5 = 0, 1, 2, 6, 7, 8
COPIES = [(E1, W1, 49), (E4, E5, 31), (E1, E2, 24), (E4, W4, 20)]  # src, dst, last wire position copied
SITES = {"single": [(W1, [25]), (W1, [33]), (E5, [21]), (E5, [28])],
         "run": [(W1, [25, 26, 27, 28]), (W1, [33, 34, 35, 36]), (E5, [21, 22, 23, 24]), (E5, [28])]}
# compared (panel, panel, first wire pos, last wire pos)
COMPARE = [(E1, W1, 1, 24), (E1, E2, 1, 24), (W1, E2, 1, 24), (E1, W1, 25, 49),
           (E4, W4, 1, 20), (E4, E5, 1, 20), (W4, E5, 1, 20), (E4, E5, 21, 31)]
KEEP = {E1: 49, W1: 49, E2: 24, E4: 31, E5: 31, W4: 20}  # spans kept in the shuffled-glyph null (wire c1..cN)


def comparisons(start):
    """List of (p, q, clock) for the compared clocks in payload coordinates."""
    out = []
    for p, q, a, b in COMPARE:
        for c in range(max(a, start), b + 1):
            out.append((p, q, c - start))
    return out


# ------------------------------------------------------------------ packets
def make_packets(rng, codes, A, lengths, start, npk):
    """Offsets then single-law then run-law replacement letters, in that order. Returns dict law -> 9 arrays."""
    offs = W.sample_offsets(rng, len(codes), lengths, npk)
    base = [codes[offs[:, p][:, None] + np.arange(lengths[p])[None, :]] for p in range(9)]
    for src, dst, last in COPIES:
        m = last - start + 1
        base[dst][:, :m] = base[src][:, :m]
    out = {}
    for law in LAWS:
        pan = [b.copy() for b in base]
        for k in range(npk):
            for p, cs in SITES[law]:
                for c in cs:
                    t = c - start
                    orig = int(pan[p][k, t])
                    r = rng.randrange(A - 1)
                    pan[p][k, t] = r if r < orig else r + 1
        out[law] = pan
    return offs, out


def input_codes(panel, d, A):
    """code[t] = sum x_{t-d+i} (A+1)^(d-i), sentinel A before clock 0. panel (npk, L)."""
    npk, n = panel.shape
    pad = np.concatenate([np.full((npk, d), A, np.int64), panel.astype(np.int64)], 1)
    code = np.zeros((npk, n), np.int64)
    for i in range(d + 1):
        code = code * (A + 1) + pad[:, i:i + n]
    return code


def comp_codes(panels, d, A, comps):
    codes = {}
    for p in {c[0] for c in comps} | {c[1] for c in comps}:
        codes[p] = input_codes(panels[p], d, A)
    a = np.stack([codes[p][:, t] for p, q, t in comps], 1)
    b = np.stack([codes[q][:, t] for p, q, t in comps], 1)
    return a, b


# ------------------------------------------------------------------ fork constraint evaluation
def eval_packet(av, bv, eq, A):
    """Union-find. Returns (reject_reason or None, merges = V - C)."""
    parent = {}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    merges = 0
    forb = []
    for a, b, e in zip(av, bv, eq):
        if a == b:
            if not e:
                return "equal-input-unequal-rank", 0
            continue
        if e:
            parent.setdefault(a, a)
            parent.setdefault(b, b)
            ra, rb = find(a), find(b)
            if ra != rb:
                parent[ra] = rb
                merges += 1
        else:
            forb.append((a, b))
    for a, b in forb:
        if a in parent and b in parent and find(a) == find(b):
            return "forbidden-merge", merges
    seen = {}
    for x in parent:
        key = (find(x), x // (A + 1))
        if key in seen:
            return "same-row", merges
        seen[key] = x
    return None, merges


def eval_packet_bfs(av, bv, eq, A):
    """Independent: explicit vertex set, adjacency, BFS components; V - C from counts."""
    verts = set(av) | set(bv)
    adj = defaultdict(set)
    for a, b, e in zip(av, bv, eq):
        if e and a != b:
            adj[a].add(b)
            adj[b].add(a)
    comp = {}
    nc = 0
    for v in sorted(verts):
        if v in comp:
            continue
        nc += 1
        dq = deque([v])
        comp[v] = nc
        while dq:
            u = dq.popleft()
            for w in adj[u]:
                if w not in comp:
                    comp[w] = nc
                    dq.append(w)
    rej = None
    for a, b, e in zip(av, bv, eq):
        if not e and comp[a] == comp[b]:
            rej = "equal-input-unequal-rank" if a == b else "forbidden-merge"
            break
    if rej is None:
        rows = defaultdict(set)
        for v in verts:
            rows[(comp[v], v // (A + 1))].add(v)
        if any(len(s) > 1 for s in rows.values()):
            rej = "same-row"
    return rej, len(verts) - nc


def fork_costs(a, b, eq, A):
    """Per packet merges (V - C) or -1 on rejection. a, b (npk, m); eq (m,) bool."""
    eq = np.asarray(eq, bool)
    same = a == b
    rej0 = (same & ~eq[None, :]).any(1)
    out = np.full(a.shape[0], -1, np.int64)
    idx = np.nonzero(~same)[0], np.nonzero(~same)[1]
    for k in range(a.shape[0]):
        if rej0[k]:
            continue
        cols = np.nonzero(~same[k])[0]
        r, m = eval_packet(a[k, cols].tolist(), b[k, cols].tolist(), eq[cols].tolist(), A)
        out[k] = -1 if r else m
    return out


def bound(merges, A):
    m = np.asarray(merges)
    return np.where(m < 0, 0.0, (83.0 - A) ** (-m.astype(float)))


# ------------------------------------------------------------------ ranks / repeat statistic on glyph wires
def sd_ranks(B, wires, start):
    fp = W.first_prev(B, start)
    return [W.sd_trace(B, w[start:], fp) for w in wires]


def eq_pattern(B, wires, start):
    ys = sd_ranks(B, wires, start)
    return tuple(ys[p][t] == ys[q][t] for p, q, t in comparisons(start))


def frame_E(B, start, wires, MP):
    ys = sd_ranks(B, wires, start)
    out = {}
    for name, (F, Fi) in MP.items():
        zs = [W.unmask(y, Fi) for y in ys]
        out[name] = int(W.pair_counts([z[None, :] for z in zs], 3, 82)[0])
    return out


def repeat_count_sorted(seqs, k):
    """Independent R: sort (window, clock) tuples, count equal-window pairs minus equal-window equal-clock pairs."""
    items = []
    for s in seqs:
        for t in range(len(s) - k + 1):
            items.append((tuple(s[t:t + k]), t))
    items.sort()
    tot = same = 0
    i = 0
    while i < len(items):
        j = i
        while j < len(items) and items[j][0] == items[i][0]:
            j += 1
        n = j - i
        tot += n * (n - 1) // 2
        u = i
        while u < j:
            v = u
            while v < j and items[v][1] == items[u][1]:
                v += 1
            same += (v - u) * (v - u - 1) // 2
            u = v
        i = j
    return tot - same


# ------------------------------------------------------------------ forward encryption (plants)
class Table:
    def __init__(self, rng, A):
        self.rng, self.A, self.rows = rng, A, {}

    def row(self, h):
        if h not in self.rows:
            self.rows[h] = self.rng.sample(range(82), self.A)
        return self.rows[h]

    def z(self, h, x):
        return self.row(h)[x]


def encrypt_packet(panels_k, d, A, table, F, B, start):
    """panels_k: list of 9 letter lists. Returns wires (with the verbatim prefix) and z lists."""
    wires, zs = [], []
    real = L.load_wires()
    fp = W.first_prev(B, start)
    for p, xs in enumerate(panels_k):
        z = []
        for t in range(len(xs)):
            h = tuple(A if t - d + i < 0 else xs[t - d + i] for i in range(d))
            z.append(table.z(h, xs[t]))
        ys = [int(F[t][v]) for t, v in enumerate(z)]
        g = W.sd_encode(B, ys, fp)
        wires.append(list(real[p][:start]) + g)
        zs.append(z)
    return wires, zs


def pair_counts_rowwise(panels, k, base):
    """Like W735's pair_counts but sorts each packet's windows separately (no packet factor in the key, so no
    int64 overflow for windows up to 10 letters of a 30-letter alphabet)."""
    codes, clocks = [], []
    for a in panels:
        a = np.asarray(a, np.int64)
        m = a.shape[1] - k + 1
        if m <= 0:
            continue
        c = np.zeros((a.shape[0], m), np.int64)
        for i in range(k):
            c = c * base + a[:, i:i + m]
        codes.append(c)
        clocks.append(np.broadcast_to(np.arange(m, dtype=np.int64), c.shape))
    Cc = np.concatenate(codes, 1)
    Tt = np.concatenate(clocks, 1)
    assert base ** k * 256 < 2 ** 62

    def pairs(keys):
        S = np.sort(keys, 1)
        M = S.shape[1]
        new = np.ones_like(S, bool)
        new[:, 1:] = S[:, 1:] != S[:, :-1]
        ar = np.arange(M, dtype=np.int64)[None, :]
        start = np.maximum.accumulate(np.where(new, ar, 0), axis=1)
        return (ar - start).sum(1)
    return pairs(Cc) - pairs(Cc * 256 + Tt)
