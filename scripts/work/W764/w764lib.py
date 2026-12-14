"""W764: spelling book turned by the previous printed glyph (SD arcs, a = B-slot of predecessor mod 82).

Event t of a panel (payload clock t from 0, reset per panel; predecessor g, glyph x):
  a = slotB(g) mod 82, y = index of x in B with g removed (stable), b = (a + y) mod 82, then g <- x.
Book: a partition of Z_82 into A nonempty pools (letters). Letter requested = pool of b, m = |pool|.
Copy ordinal o_t = R(m) = floor(((m-1)s + p//2)/p) or F(m) = floor(m s/p), s = state after t+1 Park-Miller steps
from the panel start state sigma (common to all panels). The emitted copy is the o-th member of the pool in cyclic
order from a (zero-based), so |P(b) ∩ [a, b)| = o_t(|P(b)|). Every arc ending at b is [b-y, b): nested.
"""
import os
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
for cand in (HERE / "w709", HERE.parent / "W709"):
    if (cand / "w709lib.py").exists():
        sys.path.insert(0, str(cand))
        break
os.environ.setdefault("W709_WORK", str(HERE))
import w709lib as W  # noqa: E402

P = 2147483647
G = 16807
N = 82
STOP9, STOP82, SINGLE = W.STOP9, W.STOP82, W.SINGLE
NAMED = (("D9", STOP9), ("D", STOP82), ("D", SINGLE))


def ordR(m, s):
    return ((m - 1) * s + P // 2) // P


def ordF(m, s):
    return (m * s) // P


ORD = {"R": ordR, "F": ordF}


def draws(sigma, T):
    out, s = [], sigma
    for _ in range(T):
        s = G * s % P
        out.append(s)
    return out


def wires():
    return W.load_wires()


def decks():
    return W.decks()


def prev0(B, frame):
    return B[0] if frame == 1 else 5


def arcs(B, frame, glyphs):
    """glyphs = payload (wire[frame:]). Returns [(t, a, y, b)]. Uses inverse positions."""
    pos = {c: i for i, c in enumerate(B)}
    g = prev0(B, frame)
    out = []
    for t, x in enumerate(glyphs):
        assert x != g
        y = pos[x] - (pos[g] < pos[x])
        a = pos[g] % N
        out.append((t, a, y, (a + y) % N))
        g = x
    return out


def arcs_physical(B, frame, glyphs):
    """Independent replay with the physical list (B minus predecessor)."""
    g = prev0(B, frame)
    out = []
    for t, x in enumerate(glyphs):
        L = [c for c in B if c != g]
        y = L.index(x)
        a = list(B).index(g) % N
        out.append((t, a, y, (a + y) % N))
        g = x
    return out


def cell_events(B, frame, ws):
    return [arcs(B, frame, w[frame:]) for w in ws]


def by_entry(events):
    """entry b -> sorted distinct (y, t)."""
    d = {}
    for ev in events:
        for t, a, y, b in ev:
            d.setdefault(b, set()).add((y, t))
    return {b: sorted(v) for b, v in d.items()}


def tmax(events):
    return max(len(ev) for ev in events)


# ------------------------------------------------------------------ quick test (both samplers, all m >= 2)
def quick_forced(cons, dr):
    """Entries with a visit drawing u > 3/4 at y_i <= y_j of a visit drawing u < 1/4 (i != j)."""
    out = []
    for e, vis in cons.items():
        hmin, lmax = None, None
        for y, t in vis:
            s = dr[t]
            if 4 * s > 3 * P:
                hmin = y if hmin is None else min(hmin, y)
            elif 4 * s < P:
                lmax = y if lmax is None else max(lmax, y)
        if hmin is not None and lmax is not None and lmax >= hmin:
            out.append(e)
    return out


# ------------------------------------------------------------------ exact single-entry test
def single_ok(vis, dr, m, sampler):
    f = ORD[sampler]
    pts = [(0, 0), (N - 1, m - 1)] + [(y, f(m, dr[t])) for y, t in vis]
    pts.sort()
    for (y0, o0), (y1, o1) in zip(pts, pts[1:]):
        d = o1 - o0
        if d < 0 or d > y1 - y0:
            return False
    return True


def single_sizes(vis, dr, mmax, sampler):
    """Feasible pool sizes 1..mmax for one entry."""
    return [1] + [m for m in range(2, mmax + 1) if single_ok(vis, dr, m, sampler)]


def single_ok_alt(e, vis, dr, m, sampler):
    """Independent check: rotate e to 0; prefix pre[j] = members among e..e+j-1 counted forward from e;
    arc [e-y, e) has m - pre[N-y] members... points pre[N-y] = m - o, pre[0] = 0, pre[1] = 1, pre[N] = m."""
    f = ORD[sampler]
    pts = {0: 0, 1: 1, N: m}
    for y, t in vis:
        o = f(m, dr[t])
        if y == 0:
            if o != 0:
                return False
            continue
        q = N - y
        v = m - o
        if pts.get(q, v) != v:
            return False
        pts[q] = v
    prev = None
    for q in sorted(pts):
        if prev is not None and not (0 <= pts[q] - prev[1] <= q - prev[0]):
            return False
        prev = (q, pts[q])
    return True


def frac_bound(sizes_by_entry, mmax):
    """Sum over all 82 entries of 1/max feasible size (unvisited: 1/mmax). Pools = sum 1/|P(e)| >= this."""
    tot = Fraction(0)
    for e in range(N):
        s = sizes_by_entry.get(e)
        tot += Fraction(1, max(s) if s else mmax)
    return tot


# ------------------------------------------------------------------ encoder / decoder for plants
def make_pools(book):
    pools = {}
    for e, L in enumerate(book):
        pools.setdefault(L, []).append(e)
    return pools


def encode(book, B, frame, sigma, sampler, letters, pools=None):
    pools = pools or make_pools(book)
    f = ORD[sampler]
    pos = {c: i for i, c in enumerate(B)}
    g = prev0(B, frame)
    s = sigma
    out = []
    for L in letters:
        s = G * s % P
        mem = pools[L]
        m = len(mem)
        o = f(m, s)
        a = pos[g] % N
        e = sorted(mem, key=lambda z: (z - a) % N)[o]
        y = (e - a) % N
        lst = [c for c in B if c != g]
        x = lst[y]
        out.append(x)
        g = x
    return out


def decode(book, B, frame, sigma, sampler, glyphs, pools=None):
    """Returns letters and index of the first ordinal failure (None if all consistent)."""
    pools = pools or make_pools(book)
    f = ORD[sampler]
    s = sigma
    out, first = [], None
    for t, a, y, b in arcs(B, frame, glyphs):
        s = G * s % P
        L = book[b]
        mem = pools[L]
        cnt = sum(1 for j in range(y) if book[(a + j) % N] == L)
        if cnt != f(len(mem), s) and first is None:
            first = t
        out.append(L)
    return out, first


# ------------------------------------------------------------------ stage 2 / 3 for one phase
def _w719():
    for cand in (HERE, HERE.parent / "W719"):
        if (cand / "w719lib.py").exists() and str(cand) not in sys.path:
            sys.path.insert(0, str(cand))
            break
    import w719lib as X
    X.fval = lambda par, m, sel: ordR(m, par) if sel == "R" else ordF(m, par)
    return X


def stage2(cons, dr, sampler, A, verify=True):
    mmax = 83 - A
    sizes = {e: single_sizes(v, dr, mmax, sampler) for e, v in cons.items()}
    if verify:
        for e, v in cons.items():
            for m in range(2, mmax + 1):
                assert single_ok_alt(e, v, dr, m, sampler) == (m in sizes[e]), ("single", e, m)
    forced = sorted(e for e, s in sizes.items() if s == [1])
    fb = frac_bound(sizes, mmax)
    return {"sizes": sizes, "forced": forced, "frac": fb, "excluded": bool(fb > A)}


def stage3(cons, dr, sampler, A, s2, verify=True, cap=2_000_000, seed=764):
    """W719 pair test, clique and colouring on the entries left by stage 2."""
    import random
    import numpy as np
    X = _w719()
    sizes, forced = s2["sizes"], s2["forced"]
    capd = {e: [((e - y) % N, dr[t]) for y, t in v] for e, v in cons.items()}
    capd = {e: sorted(set(v)) for e, v in capd.items()}
    visited = sorted(cons)
    rest = [e for e in visited if e not in set(forced)]
    insts = []
    for i in range(len(rest)):
        for j in range(i + 1, len(rest)):
            e1, e2 = rest[i], rest[j]
            for m in sorted(set(sizes[e1]) & set(sizes[e2])):
                if m >= 2:
                    insts.append((e1, e2, m))
    feas, wit = X.pair_bf(insts, capd, sampler, N, want_witness=verify)
    if verify:
        for idx, Pset in wit:
            e1, e2, m = insts[idx]
            assert X.check_witness(Pset, e1, e2, m, capd, sampler, N)
        for idx, (e1, e2, m) in enumerate(insts):
            assert bool(feas[idx]) == X.pair_chain(e1, e2, capd[e1], capd[e2], sampler, N, m), insts[idx]
    compat = {}
    for idx, (e1, e2, m) in enumerate(insts):
        if feas[idx]:
            compat.setdefault((e1, e2), []).append(m)
    adj = {e: set() for e in visited}
    for e in forced:
        for f in visited:
            if f != e:
                adj[e].add(f)
                adj[f].add(e)
    for i in range(len(rest)):
        for j in range(i + 1, len(rest)):
            if (rest[i], rest[j]) not in compat:
                adj[rest[i]].add(rest[j])
                adj[rest[j]].add(rest[i])
    rng = random.Random(seed)
    orders = [sorted(rest, key=lambda z: -len(adj[z]))]
    for _ in range(50):
        o = rest[:]
        rng.shuffle(o)
        orders.append(o)
    cl = X.greedy_clique(rest, adj, orders)
    lb = len(forced) + len(cl)
    out = {"pair_instances": len(insts), "compat_pairs": len(compat), "clique": len(cl), "lb": lb}
    if lb > A:
        out["status"] = "excluded_clique"
        return out, compat, adj
    k = A - len(forced)
    r, br = X.colorable(rest, adj, k, cap)
    if r is False:
        r2, _ = X.colorable_plain(rest, adj, k, cap)
        out["status"] = "excluded_colouring" if r2 is False else "colouring_disagree"
    elif r is None:
        out["status"] = "UNKNOWN_cap"
    else:
        out["status"] = "survives_pairwise"
    out["branches"] = br
    return out, compat, adj


def stage2_multi(cons, dr, sampler, As=(27, 30, 37), verify=True):
    """Stage 2 for several A at once (the single test for a given m does not depend on A)."""
    top = 83 - min(As)
    full = {e: single_sizes(v, dr, top, sampler) for e, v in cons.items()}
    if verify:
        for e, v in cons.items():
            for m in range(2, top + 1):
                assert single_ok_alt(e, v, dr, m, sampler) == (m in full[e]), ("single", e, m)
    out = {}
    for A in As:
        mmax = 83 - A
        sizes = {e: [m for m in s if m <= mmax] for e, s in full.items()}
        forced = sorted(e for e, s in sizes.items() if s == [1])
        fb = frac_bound(sizes, mmax)
        out[A] = {"sizes": sizes, "forced": forced, "frac": fb, "excluded": bool(fb > A)}
    return out
