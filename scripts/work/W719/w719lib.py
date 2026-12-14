"""W719: can ANY 82-entry homophone book satisfy W709's rotating copy choices (book-index feedback)?

Necessary-condition test over all books. Each event gives |P(b) ∩ [a,b)| = f(|P(b)|) on the unknown pool P(b).
Primary pair test: integer prefix sums + batched Bellman-Ford. Verifier: fix h = pool members in the arc from the
first entry to the second, then one chain of point values checked by successive gaps.
"""
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for cand in (HERE / "w709", HERE.parent / "W709"):
    if (cand / "w709lib.py").exists():
        sys.path.insert(0, str(cand))
        break
os.environ.setdefault("W709_WORK", str(HERE))
OUT = Path(os.environ.get("W719_OUT", str(HERE / "out")))
import w709lib as W  # noqa: E402

P = 2147483647
G = 16807
NB = 82
KEYWORDS = W.KEYWORDS
STOPS = {"D9": (W.STOP9,), "D": (W.STOP82, W.SINGLE)}


# ---------------------------------------------------------------- events
def cell_events(B, kv, sel, stop, prev0, panels):
    """Events per panel: (a, b, par). par = cursor state after the step (draw) or k (key). N = len(B)-1."""
    N = len(B) - 1
    pos = {c: i for i, c in enumerate(B)}
    out = []
    for glyphs in panels:
        v, prev, s = 0, prev0, stop
        ev = []
        for t, g in enumerate(glyphs):
            assert g != prev
            i = pos[g] - (pos[prev] < pos[g])
            k = kv[t % len(kv)]
            a = (k + v) % N
            b = (a + i) % N
            if sel == "draw":
                s = G * s % P
                par = s
            else:
                par = k
            ev.append((a, b, par))
            v = b
            prev = g
        out.append(ev)
    return out


def fval(par, m, sel):
    if sel == "draw":
        return ((m - 1) * par + P // 2) // P
    return par % m


def fmat(pars, sel, N):
    """f(m) for m = 0..N as an int64 matrix (row per par); column 0 unused."""
    pars = np.asarray(pars, dtype=np.int64)
    m = np.arange(N + 1, dtype=np.int64)
    if sel == "draw":
        return ((m[None, :] - 1) * pars[:, None] + P // 2) // P
    return pars[:, None] % np.maximum(m, 1)[None, :]


def by_entry(events, N):
    """Distinct (a, par) constraints grouped by entry b (duplicates from shared openings merged)."""
    d = {}
    for ev in events:
        for a, b, par in ev:
            d.setdefault(b, set()).add((a, par))
    return {b: sorted(v) for b, v in d.items()}


# ---------------------------------------------------------------- single entries (nested arcs)
def single_feasible(e, cons, sel, N):
    """Boolean array over m = 0..N: can e's pool have size m? (m=0 False, m=1 True.) Nested-arc chain check."""
    ls = np.array([(e - a) % N for a, _ in cons], dtype=np.int64)
    F = fmat([par for _, par in cons], sel, N)            # (c, N+1)
    m = np.arange(N + 1, dtype=np.int64)
    L = np.concatenate([[0], ls, [N - 1]])
    V = np.vstack([np.zeros((1, N + 1), np.int64), F, (m - 1)[None, :]])
    o = np.argsort(L, kind="stable")
    L, V = L[o], V[o]
    dl = np.diff(L)[:, None]
    dV = np.diff(V, axis=0)
    ok = np.all((dV >= 0) & (dV <= dl), axis=0)
    ok[0] = False
    ok[1] = True
    return ok


def single_chain(e, cons, sel, N, m):
    """Independent single-entry check: rotate e to 0, prefix sums pre[0..N], points pre[a'] = m - c."""
    pts = {0: 0, 1: 1, N: m}
    for a, par in cons:
        c = fval(par, m, sel)
        ap = (a - e) % N
        if ap == 0:
            if c != 0:
                return False
            continue
        val = m - c
        if pts.get(ap, val) != val:
            return False
        pts[ap] = val
    return chain_ok(pts)


def chain_ok(pts):
    prev_p, prev_v = None, None
    for p in sorted(pts):
        v = pts[p]
        if prev_p is not None:
            if not (0 <= v - prev_v <= p - prev_p):
                return False
        prev_p, prev_v = p, v
    return True


# ---------------------------------------------------------------- pairs: verifier (fix h, chain)
def pair_chain(e1, e2, c1, c2, sel, N, m):
    """Independent pair check. Rotate e1 to 0, d = e2-e1; for h = pre[d] in 1..m-1 all constraints are point values."""
    d = (e2 - e1) % N
    base = []
    for a, par in c1:
        c = fval(par, m, sel)
        ap = (a - e1) % N
        if ap == 0:
            if c != 0:
                return False
            continue
        base.append((ap, "m", c))          # pre[a'] = m - c
    rel = []
    for a, par in c2:
        c = fval(par, m, sel)
        ap = (a - e1) % N
        if ap == d:
            if c != 0:
                return False
            continue
        rel.append((ap, ap > d, c))        # a'<d: pre = h - c ; a'>d: pre = m + h - c
    for h in range(1, m):
        pts = {0: 0, 1: 1, N: m}
        good = True
        for p, v in ((d, h), (d + 1, h + 1)):
            if pts.get(p, v) != v:
                good = False
                break
            pts[p] = v
        if not good:
            continue
        for ap, _, c in base:
            v = m - c
            if pts.get(ap, v) != v:
                good = False
                break
            pts[ap] = v
        if not good:
            continue
        for ap, wrap, c in rel:
            v = (m + h - c) if wrap else (h - c)
            if pts.get(ap, v) != v:
                good = False
                break
            pts[ap] = v
        if good and chain_ok(pts):
            return True
    return False


# ---------------------------------------------------------------- pairs: primary (prefix sums + Bellman-Ford)
def pair_bf(instances, cons_of, sel, N, want_witness=False):
    """instances: list of (e1, e2, m). Returns bool array feasible (and witnesses for feasible ones if asked)."""
    n = len(instances)
    if n == 0:
        return np.zeros(0, bool), []
    rows = []
    infeasible_now = np.zeros(n, bool)
    for idx, (e1, e2, m) in enumerate(instances):
        U, Vv, Wt = [e1 + 1, e2 + 1, 0, N], [e1, e2, N, 0], [-1, -1, m, -m]
        for e in (e1, e2):
            for a, par in cons_of[e]:
                c = fval(par, m, sel)
                if a == e:
                    if c != 0:
                        infeasible_now[idx] = True
                    continue
                w = c if a < e else c - m
                U += [a, e]
                Vv += [e, a]
                Wt += [w, -w]
        rows.append((U, Vv, Wt))
    E = max(len(r[0]) for r in rows)
    Ua = np.zeros((n, E), np.int64)
    Va = np.zeros((n, E), np.int64)
    Wa = np.zeros((n, E), np.int64)
    for idx, (U, Vv, Wt) in enumerate(rows):
        k = len(U)
        Ua[idx, :k], Va[idx, :k], Wa[idx, :k] = U, Vv, Wt
    dist = np.zeros((n, N + 1), np.int64)
    active = np.where(~infeasible_now)[0]
    feasible = np.zeros(n, bool)
    jj = np.arange(N + 1, dtype=np.int64)
    for rnd in range(N + 4):
        if active.size == 0:
            break
        d = dist[active]
        old = d.copy()
        u, v, w = Ua[active], Va[active], Wa[active]
        cand = np.take_along_axis(d, u, axis=1) + w
        flat = d.reshape(-1)
        np.minimum.at(flat, (np.arange(active.size)[:, None] * (N + 1) + v).reshape(-1), cand.reshape(-1))
        d = flat.reshape(active.size, N + 1)
        d = jj[None, :] + np.minimum.accumulate(d - jj[None, :], axis=1)      # S[j+1] <= S[j] + 1
        d = np.minimum.accumulate(d[:, ::-1], axis=1)[:, ::-1]                 # S[j] <= S[j+1]
        changed = np.any(d != old, axis=1)
        dist[active] = d
        feasible[active[~changed]] = True
        active = active[changed]
    # anything still active after N+4 full rounds has a negative cycle -> infeasible
    wit = []
    if want_witness:
        for idx in np.where(feasible)[0]:
            S = dist[idx] - dist[idx, 0]
            wit.append((idx, [j for j in range(N) if S[j + 1] - S[j] == 1]))
    return feasible, wit


def check_witness(P_set, e1, e2, m, cons_of, sel, N):
    """Direct count check of a witness pool."""
    P_set = set(P_set)
    if len(P_set) != m or e1 not in P_set or e2 not in P_set:
        return False
    for e in (e1, e2):
        for a, par in cons_of[e]:
            cnt = sum(1 for j in range((e - a) % N) if (a + j) % N in P_set)
            if cnt != fval(par, m, sel):
                return False
    return True


# ---------------------------------------------------------------- graph bounds
def greedy_clique(nodes, adj, orders):
    best = []
    for order in orders:
        cl = []
        for x in order:
            if all(y in adj[x] for y in cl):
                cl.append(x)
        if len(cl) > len(best):
            best = cl
    return best


def colorable(nodes, adj, k, cap):
    """DSATUR backtracking: returns (True/False/None for cap, branches)."""
    nodes = list(nodes)
    if k <= 0:
        return (len(nodes) == 0), 0
    color = {}
    branches = [0]

    def pick():
        best, bkey = None, None
        for x in nodes:
            if x in color:
                continue
            sat = len({color[y] for y in adj[x] if y in color})
            key = (sat, len(adj[x] & set(nodes)))
            if bkey is None or key > bkey:
                best, bkey = x, key
        return best

    def rec():
        if len(color) == len(nodes):
            return True
        branches[0] += 1
        if branches[0] > cap:
            raise TimeoutError
        x = pick()
        used = {color[y] for y in adj[x] if y in color}
        maxc = max(color.values(), default=-1)
        for c in range(min(k, maxc + 2)):
            if c in used:
                continue
            color[x] = c
            if rec():
                return True
            del color[x]
        return False

    try:
        return rec(), branches[0]
    except TimeoutError:
        return None, branches[0]


def colorable_plain(nodes, adj, k, cap):
    """Second colorer (plain order by degree, no DSATUR) for rechecking contradictions."""
    nodes = sorted(nodes, key=lambda x: -len(adj[x]))
    color = {}
    br = [0]

    def rec(i):
        if i == len(nodes):
            return True
        br[0] += 1
        if br[0] > cap:
            raise TimeoutError
        x = nodes[i]
        used = {color[y] for y in adj[x] if y in color}
        for c in range(min(k, max(color.values(), default=-1) + 2)):
            if c not in used:
                color[x] = c
                if rec(i + 1):
                    return True
                del color[x]
        return False

    try:
        return rec(0), br[0]
    except TimeoutError:
        return None, br[0]


# ---------------------------------------------------------------- whole analysis of one cell
def analyse(events, sel, N=NB, verify=True, cap=2_000_000, seed=719, mustlink=()):
    """Returns a dict with forced singletons, edges, bound and decisions; verify=True rechecks every decision."""
    import random
    cons = by_entry(events, N)
    visited = sorted(cons)
    sfe = {e: single_feasible(e, cons[e], sel, N) for e in visited}
    stats = {"visited": len(visited), "events": sum(len(ev) for ev in events),
             "distinct_constraints": sum(len(v) for v in cons.values())}
    if verify:   # independent single-entry recheck at every m
        for e in visited:
            for m in range(2, N + 1):
                assert bool(sfe[e][m]) == single_chain(e, cons[e], sel, N, m), ("single", e, m)
    forced = [e for e in visited if not sfe[e][2:].any()]
    rest = [e for e in visited if sfe[e][2:].any()]
    insts = []
    for x in range(len(rest)):
        for y in range(x + 1, len(rest)):
            e1, e2 = rest[x], rest[y]
            both = np.where(sfe[e1] & sfe[e2])[0]
            for m in both:
                if m >= 2:
                    insts.append((e1, e2, int(m)))
    feas, wit = pair_bf(insts, cons, sel, N, want_witness=verify)
    stats["pair_instances"] = len(insts)
    if verify:
        for idx, Pset in wit:
            e1, e2, m = insts[idx]
            assert check_witness(Pset, e1, e2, m, cons, sel, N), ("witness", insts[idx])
        for idx, (e1, e2, m) in enumerate(insts):
            assert bool(feas[idx]) == pair_chain(e1, e2, cons[e1], cons[e2], sel, N, m), ("pair", e1, e2, m)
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
    for x in range(len(rest)):
        for y in range(x + 1, len(rest)):
            e1, e2 = rest[x], rest[y]
            if (e1, e2) not in compat:
                adj[e1].add(e2)
                adj[e2].add(e1)
    rng = random.Random(seed)
    orders = [sorted(rest, key=lambda z: -len(adj[z]))]
    for _ in range(50):
        o = rest[:]
        rng.shuffle(o)
        orders.append(o)
    cl = greedy_clique(rest, adj, orders)
    lb = len(forced) + len(cl)
    out = dict(stats, forced=forced, rest=rest, compat=compat, clique=cl, lb_clique=lb,
               edges=sum(len(v) for v in adj.values()) // 2, adj=adj, single=sfe, cons=cons)
    # colorability of the rest at A - |forced| for A in 37, 30, 27 (only if the clique bound does not already settle)
    col = {}
    for A in (37, 30, 27):
        kk = A - len(forced)
        if lb > A:
            col[A] = ("excluded_by_clique", 0)
            continue
        r, br = colorable(rest, adj, kk, cap)
        if r is False:
            r2, _ = colorable_plain(rest, adj, kk, cap)
            col[A] = ("excluded_by_coloring" if r2 is False else "coloring_disagree", br)
        elif r is None:
            col[A] = ("UNKNOWN_cap", br)
        else:
            col[A] = ("survives_pairwise", br)
    out["colour"] = col
    # mustlink pairs (conditional rejoin premise)
    ml = []
    for (x, y) in mustlink:
        if x == y:
            ml.append((x, y, "same_entry"))
        elif x in forced or y in forced:
            ml.append((x, y, "forced_singleton"))
        elif y in adj[x]:
            ml.append((x, y, "edge"))
        else:
            ml.append((x, y, "compatible"))
    out["mustlink"] = ml
    return out
