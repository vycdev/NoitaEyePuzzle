"""W769: the previous two letters choose the spelling under the shared clock shuffle.

Family G_j (j = 1..6): letters x_t, payload clock t (reset per panel, shared by all panels). Each of 27 letters has
three spellings (tags 0,1,2) plus one spare rank (82 ranks). Tag u_t = sigma_t(H(x[t-j], x[t-j-1])), H any table on
letter pairs -> {0,1,2}, sigma_t any permutation of {0,1,2} shared by all panels at clock t.
Relaxation R_j (exact necessary condition, any book/table): T: ranks -> {0,1,2} with tag counts {28,27,27},
F: rank-pair nodes (y[t-j], y[t-j-1]) -> {0,1,2}, sigma_t, with T(y_p[t]) = sigma_t(F(node_p[t])) for t >= j+1.
Equivalent agree-iff form at one clock: T(a) = T(b) iff F(A) = F(B).
Rank traces: W736 / W721 (12 = {D9, D} x {SD c1, SD c3, M F2U0/U1, F3U0/U1}).
"""
import itertools
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
_W736 = os.path.join(HERE, "w736") if os.path.isdir(os.path.join(HERE, "w736")) else os.path.join(HERE, "..", "W736")
sys.path.insert(0, _W736)
import w736lib as w  # noqa: E402

W = w.W
NR = 82
NN = NR * NR
MAXT = 28
COUNTS = [27, 27, 28]


def setn(n):
    """Book size n = 3m + 1 (m letters, three tags each, one spare): tag counts (m, m, m+1)."""
    global NR, NN, MAXT, COUNTS
    m = (n - 1) // 3
    assert 3 * m + 1 == n
    NR, NN, MAXT, COUNTS = n, n * n, m + 1, [m, m, m + 1]
JS = (1, 2, 3, 4, 5, 6)
sys.setrecursionlimit(1_000_000)


# ------------------------------------------------------------------ events and constraints
def tmin_late(rule):
    """Payload index of raw c25 for this trace's start (late arm: earliest clock t-j-1 at c25 or later)."""
    return 25 - w.start_of(rule)


def events(ys, j, tmin=0):
    n = max(len(y) for y in ys)
    out = []
    for t in range(max(j + 1, tmin + j + 1), n):
        ev = [(p, ys[p][t], ys[p][t - j] * NR + ys[p][t - j - 1]) for p in range(len(ys)) if t < len(ys[p])]
        out.append((t, ev))
    return out


def constraints(ys, j, tmin=0):
    cons = set()
    for t, ev in events(ys, j, tmin):
        for (p, a, A), (q, b, B) in itertools.combinations(ev, 2):
            if a > b:
                a, b = b, a
            if A > B:
                A, B = B, A
            if a == b and A == B:
                continue
            cons.add((a, b, A, B))
    return sorted(cons)


class UF:
    def __init__(self, n):
        self.p = list(range(n))
        self.sz = [1] * n

    def find(self, x):
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        a, b = self.find(a), self.find(b)
        if a == b:
            return False
        if self.sz[a] < self.sz[b]:
            a, b = b, a
        self.p[b] = a
        self.sz[a] += self.sz[b]
        return True


def closure(cons, maxT=None):
    """Fixpoint of forced equalities. steps = [(side, i, j)] in order; fatal = (root, size) at the first T class
    above maxT (checked after every T union)."""
    maxT = maxT or MAXT
    uT, uF = UF(NR), UF(NN)
    steps = []
    changed = True
    while changed:
        changed = False
        for (a, b, A, B) in cons:
            te = uT.find(a) == uT.find(b)
            fe = uF.find(A) == uF.find(B)
            if te and not fe:
                uF.union(A, B)
                steps.append(("F", A, B))
                changed = True
            elif fe and not te:
                uT.union(a, b)
                steps.append(("T", a, b))
                changed = True
                r = uT.find(a)
                if uT.sz[r] > maxT:
                    return uT, uF, steps, (r, uT.sz[r])
    return uT, uF, steps, None


def check_chain(ys, j, steps, tmin=0, maxT=None):
    """Independent replay of a closure certificate from the raw traces (direct scan per step, sets not union-find)."""
    maxT = maxT or MAXT
    n = max(len(y) for y in ys)
    T = {r: {r} for r in range(NR)}
    Fc = {}

    def fcl(x):
        return Fc.get(x, {x})

    for side, i, k in steps:
        ok = False
        for t in range(max(j + 1, tmin + j + 1), n):
            act = [p for p in range(len(ys)) if t < len(ys[p])]
            for p in act:
                for q in act:
                    if p == q:
                        continue
                    a, b = ys[p][t], ys[q][t]
                    A = (ys[p][t - j], ys[p][t - j - 1])
                    B = (ys[q][t - j], ys[q][t - j - 1])
                    An, Bn = A[0] * NR + A[1], B[0] * NR + B[1]
                    if side == "F" and {An, Bn} == {i, k} and b in T[a]:
                        ok = True
                    if side == "T" and {a, b} == {i, k} and Bn in fcl(An):
                        ok = True
                    if ok:
                        break
                if ok:
                    break
            if ok:
                break
        if not ok:
            return False, None
        if side == "T":
            s = T[i] | T[k]
            for r in s:
                T[r] = s
        else:
            s = fcl(i) | fcl(k)
            for r in s:
                Fc[r] = s
    big = max(len(s) for s in T.values())
    return big > maxT, big


def closure2(ys, j, tmin=0):
    """Second closure, per clock: the map F-class -> T-class must be a well-defined injection (explicit sigma_t view).
    Plain frozenset classes, no pair list, no union-find. Returns (T partition, F partition over used nodes)."""
    Tcl = {r: frozenset([r]) for r in range(NR)}
    clocks = [[(a, A) for (_p, a, A) in ev] for _t, ev in events(ys, j, tmin)]
    Fcl = {}
    for ev in clocks:
        for _a, A in ev:
            Fcl[A] = frozenset([A])
    changed = True
    while changed:
        changed = False
        for ev in clocks:
            byF, byT = {}, {}
            for a, A in ev:
                byF.setdefault(Fcl[A], set()).add(Tcl[a])
                byT.setdefault(Tcl[a], set()).add(Fcl[A])
            for cls in byF.values():
                if len(cls) > 1:
                    u = frozenset().union(*cls)
                    for r in u:
                        Tcl[r] = u
                    changed = True
            for cls in byT.values():
                if len(cls) > 1:
                    u = frozenset().union(*cls)
                    for r in u:
                        Fcl[r] = u
                    changed = True
            if changed:
                break
    return Tcl, Fcl


def parts(cl, keys=None):
    keys = cl.keys() if keys is None else keys
    return sorted(sorted(s) for s in {cl[k] for k in keys})


def uf_parts(u, keys):
    g = {}
    for r in keys:
        g.setdefault(u.find(r), []).append(r)
    return sorted(sorted(v) for v in g.values())


def used_nodes(ys, j, tmin=0):
    return sorted({A for _t, ev in events(ys, j, tmin) for (_p, _a, A) in ev})


# ------------------------------------------------------------------ relaxation witness search (class level)
POP = [0, 1, 1, 2, 1, 2, 2, 3]
SINGLE = {1: 0, 2: 1, 4: 2}


def search(cons, uT, uF, cap=2_000_000, maxT=None, tcap=None):
    """Branch and propagate over T-class and F-class colours (eq/neq on every constraint), tag counts exactly
    {28,27,27}. Returns dict(status, nodes, witness=(Tc list over 82 ranks, Fc dict node->colour))."""
    maxT = maxT or MAXT
    tr = sorted({uT.find(r) for r in range(NR)})
    ti = {r: i for i, r in enumerate(tr)}
    tsz = [0] * len(tr)
    for r in range(NR):
        tsz[ti[uT.find(r)]] += 1
    fr = sorted({uF.find(x) for c in cons for x in (c[2], c[3])})
    fi = {r: i for i, r in enumerate(fr)}
    C = set()
    for a, b, A, B in cons:
        x, y = ti[uT.find(a)], ti[uT.find(b)]
        u, v = fi[uF.find(A)], fi[uF.find(B)]
        if x == y or u == v:
            assert x == y and u == v, "closure not at fixpoint"
            continue
        C.add((min(x, y), max(x, y), min(u, v), max(u, v)))
    C = sorted(C)
    nT, nF = len(tr), len(fr)
    wT = [[] for _ in range(nT)]
    wF = [[] for _ in range(nF)]
    for k, (x, y, u, v) in enumerate(C):
        wT[x].append(k); wT[y].append(k); wF[u].append(k); wF[v].append(k)
    degT = [len(z) for z in wT]
    degF = [len(z) for z in wF]
    stats = {"nodes": 0, "tclasses": nT, "fclasses": nF, "pair_constraints": len(C)}

    def prop(dT, dF, queue):
        inq = set(queue)
        while queue:
            k = queue.pop()
            inq.discard(k)
            x, y, u, v = C[k]
            ta, tb, fa, fb = dT[x], dT[y], dF[u], dF[v]
            tE = (ta & tb) != 0
            tN = not (ta == tb and POP[ta] == 1)
            fE = (fa & fb) != 0
            fN = not (fa == fb and POP[fa] == 1)
            E, N = tE and fE, tN and fN
            if not E and not N:
                return False
            ch = []
            if E and not N:
                m = ta & tb
                if m != ta:
                    dT[x] = m; ch.append(("T", x))
                if m != tb:
                    dT[y] = m; ch.append(("T", y))
                m = fa & fb
                if m != fa:
                    dF[u] = m; ch.append(("F", u))
                if m != fb:
                    dF[v] = m; ch.append(("F", v))
            elif N and not E:
                if POP[ta] == 1 and tb & ta:
                    dT[y] = tb & ~ta; ch.append(("T", y))
                    if dT[y] == 0:
                        return False
                elif POP[tb] == 1 and ta & tb:
                    dT[x] = ta & ~tb; ch.append(("T", x))
                    if dT[x] == 0:
                        return False
                if POP[fa] == 1 and fb & fa:
                    dF[v] = fb & ~fa; ch.append(("F", v))
                    if dF[v] == 0:
                        return False
                elif POP[fb] == 1 and fa & fb:
                    dF[u] = fa & ~fb; ch.append(("F", u))
                    if dF[u] == 0:
                        return False
            for side, z in ch:
                for k2 in (wT[z] if side == "T" else wF[z]):
                    if k2 not in inq:
                        inq.add(k2); queue.append(k2)
        return True

    def counts_ok(dT):
        cnt, poss = [0, 0, 0], [0, 0, 0]
        for i in range(nT):
            m = dT[i]
            for c in range(3):
                if m >> c & 1:
                    poss[c] += tsz[i]
            if POP[m] == 1:
                cnt[SINGLE[m]] += tsz[i]
        return max(cnt) <= maxT and sum(1 for c in cnt if c == maxT) <= 1 and min(poss) >= maxT - 1

    result = {}

    deadline = None if tcap is None else time.time() + tcap

    def dfs(dT, dF):
        stats["nodes"] += 1
        if stats["nodes"] > cap or (deadline is not None and stats["nodes"] % 64 == 0 and time.time() > deadline):
            raise TimeoutError
        if not counts_ok(dT):
            return False
        best = None
        for i in range(nT):
            p = POP[dT[i]]
            if p > 1:
                key = (0, p, -degT[i])
                if best is None or key < best[0]:
                    best = (key, "T", i)
        if best is None:
            for i in range(nF):
                p = POP[dF[i]]
                if p > 1:
                    key = (1, p, -degF[i])
                    if best is None or key < best[0]:
                        best = (key, "F", i)
        if best is None:
            Tc = [SINGLE[dT[ti[uT.find(r)]]] for r in range(NR)]
            cnt = sorted(Tc.count(c) for c in range(3))
            if cnt != COUNTS:
                return False
            Fc = {}
            for x in fr:
                Fc[x] = SINGLE[dF[fi[x]]]
            result["witness"] = (Tc, Fc)
            return True
        _, side, v = best
        doms = dT if side == "T" else dF
        used = 0
        for m in doms:
            if POP[m] == 1:
                used |= m
        dom = doms[v]
        vals = [1 << c for c in range(3) if (dom & used) >> c & 1]
        fresh = [1 << c for c in range(3) if (dom & ~used) >> c & 1]
        if fresh:
            vals.append(fresh[0])
        for val in vals:
            nT_, nF_ = list(dT), list(dF)
            (nT_ if side == "T" else nF_)[v] = val
            q = list(wT[v] if side == "T" else wF[v])
            if prop(nT_, nF_, q) and dfs(nT_, nF_):
                return True
        return False

    dT0, dF0 = [7] * nT, [7] * nF
    try:
        ok = prop(dT0, dF0, list(range(len(C)))) and dfs(dT0, dF0)
        stats["status"] = "FEASIBLE" if ok else "EXCLUDED"
    except TimeoutError:
        stats["status"] = "UNKNOWN"
    if result.get("witness"):
        Tc, Fc = result["witness"]
        # F classes not in any constraint keep a free colour; expand classes to every node
        full = {}
        for x in range(NN):
            r = uF.find(x)
            if r in fi:
                full[x] = Fc[r]
        stats["witness"] = (Tc, full)
    else:
        stats["witness"] = None
    return stats


def check_witness(ys, j, Tc, Fc, tmin=0):
    """Direct check from raw traces: tag counts {27,27,28}; at every clock the map F -> T is a well-defined injection;
    then build sigma_t explicitly and verify T(a) = sigma_t(F(A)) for every event. Nodes without a colour take one
    consistent with their clock (they occur in no constraint)."""
    if sorted(Tc.count(c) for c in range(3)) != COUNTS:
        return False
    Fc = dict(Fc)
    for _t, ev in events(ys, j, tmin):
        sig = {}
        for _p, a, A in ev:
            if A not in Fc:
                continue
            f, tt = Fc[A], Tc[a]
            if sig.get(f, tt) != tt:
                return False
            sig[f] = tt
        if len(set(sig.values())) != len(sig):
            return False
        for _p, a, A in ev:
            if A in Fc:
                continue
            inv = {v: k for k, v in sig.items()}
            if Tc[a] in inv:
                Fc[A] = inv[Tc[a]]
            else:
                free = [f for f in range(3) if f not in sig]
                Fc[A] = free[0]
            sig[Fc[A]] = Tc[a]
            # a node first seen here may recur later: it now carries this colour
        full = dict(sig)
        freeF = [f for f in range(3) if f not in full]
        freeT = [t for t in range(3) if t not in full.values()]
        for f, t in zip(freeF, freeT):
            full[f] = t
        assert sorted(full.values()) == [0, 1, 2]
        for _p, a, A in ev:
            if full[Fc[A]] != Tc[a]:
                return False
    return True


def decide(ys, j, tmin=0, cap=2_000_000, do_search=True, tcap=None):
    cons = constraints(ys, j, tmin)
    uT, uF, steps, fatal = closure(cons)
    out = {"constraints": len(cons), "closure_steps": len(steps)}
    if fatal:
        out.update(status="EXCLUDED", how="closure", big_tclass=fatal[1], _steps=steps)
        return out
    out["max_tclass"] = max(uT.sz[uT.find(r)] for r in range(NR))
    out["max_fclass"] = max(uF.sz[uF.find(x)] for x in set(c[k] for c in cons for k in (2, 3))) if cons else 1
    if not do_search:
        out.update(status="OPEN", how="closure only")
        return out
    st = search(cons, uT, uF, cap=cap, tcap=tcap)
    out.update(status=st["status"], how="search", nodes=st["nodes"], tclasses=st["tclasses"],
               fclasses=st["fclasses"], pair_constraints=st["pair_constraints"])
    out["_witness"] = st["witness"]
    return out


# ------------------------------------------------------------------ planted encryption
def plant_ranks(rng, xs_panels, j, ncl=140):
    """Random book (rank perm), random H on letter pairs, random sigma_t (all six), spare (letter, tag) duplicated at
    rank perm[81] with probability .5 per use. Returns ys, Tc, Fc (planted relaxation witness)."""
    perm = list(range(NR))
    rng.shuffle(perm)
    book = {(l, u): perm[3 * l + u] for l in range(27) for u in range(3)}
    spl, spu = rng.randrange(27), rng.randrange(3)
    H = [[rng.randrange(3) for _ in range(27)] for _ in range(27)]
    sig = [list(rng.choice(w.PERMS)) for _ in range(ncl)]
    ys = []
    for x in xs_panels:
        y = []
        for t, l in enumerate(x):
            h = H[x[t - j]][x[t - j - 1]] if t >= j + 1 else 0
            u = sig[t][h]
            r = book[(l, u)]
            if (l, u) == (spl, spu) and rng.random() < 0.5:
                r = perm[81]
            y.append(r)
        ys.append(y)
    Tc = [0] * NR
    L = [0] * NR
    for (l, u), r in book.items():
        Tc[r] = u
        L[r] = l
    Tc[perm[81]] = spu
    L[perm[81]] = spl
    Fc = {y1 * NR + y2: H[L[y1]][L[y2]] for y1 in range(NR) for y2 in range(NR)}
    return ys, Tc, Fc, {"H": H, "L": L, "sig": sig}


def encode_tags(rng, x, j, H, sig, book):
    y = []
    for t, l in enumerate(x):
        h = H[x[t - j]][x[t - j - 1]] if t >= j + 1 else 0
        y.append(book[(l, sig[t][h])])
    return y


# ------------------------------------------------------------------ null packets (batch 47 header)
def relabelled_packet(rng, wires):
    """One random bijection of the 83 glyph values applied to every body glyph from c1 on; c0 kept."""
    perm = list(range(83))
    rng.shuffle(perm)
    return [[m[0]] + [perm[g] for g in m[1:]] for m in wires]


def random_deck(rng, B):
    """B[0:74] replaced by a uniform permutation of the same cards; B[74:83] fixed."""
    h = list(B[:74])
    rng.shuffle(h)
    return h + list(B[74:])


# ------------------------------------------------------------------ fork length (batch 47 header)
def x_q(ga, gb, Q, cens=40):
    n = min(len(ga), len(gb))
    f = next((i for i in range(n) if ga[i] != gb[i]), None)
    if f is None:
        return None
    for r in range(f + 1, n - Q + 1):
        if r - f > cens:
            break
        if all(ga[r + i] == gb[r + i] for i in range(Q)):
            return r - f
    return cens + 1
