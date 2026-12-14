"""W738 follow-up 1: exact SAT decision of the grouped two-table family.
Encoding A (permutation of +1 mates, CaDiCaL) and Encoding B (q=2 matching / q=3 inverse permutation, Glucose).
Run with the repository's .venv python (python-sat)."""
import itertools
import threading
from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver


class CNF:
    def __init__(self):
        self.pool = IDPool()
        self.cl = []

    def v(self, *name):
        return self.pool.id(name)

    def add(self, c):
        self.cl.append(list(c))

    def exactly_one(self, lits):
        self.add(lits)
        enc = CardEnc.atmost(lits=lits, bound=1, vpool=self.pool, encoding=EncType.seqcounter)
        self.cl.extend(enc.clauses)

    def atmost_one(self, lits):
        enc = CardEnc.atmost(lits=lits, bound=1, vpool=self.pool, encoding=EncType.seqcounter)
        self.cl.extend(enc.clauses)


def event_rows(ev):
    return ev  # (clk, tag, sel, oth)


# ---------------------------------------------------------------- encoding A
def encode_A(ev, q, m, nt, order0):
    F = CNF()
    if q == 2:
        P = [F.v('P', r) for r in range(m)]
        T = [F.v('T', r) for r in range(m)]
        H = [[F.v('H', b, r) for r in range(m)] for b in (0, 1)]
        K = [F.v('K', t) for t in range(nt)]
        for clk, y, s, o in ev:
            for b in (0, 1):
                guard = P[s] if b == 0 else -P[s]          # clause active when P(s)=b
                xs = [T[y], K[clk], H[b][o]]
                for signs in itertools.product((1, -1), repeat=3):
                    # forbid odd parity assignments: assignment x_i = (signs_i>0); forbid if parity odd
                    par = sum(1 for sg in signs if sg > 0) % 2
                    if par == 1:
                        F.add([guard] + [-sg * x for sg, x in zip(signs, xs)])
        X = {}
        for a in range(m):
            for b in range(m):
                if a != b:
                    X[a, b] = F.v('X', a, b)
        for a in range(m):
            F.exactly_one([X[a, b] for b in range(m) if b != a])
            F.exactly_one([X[b, a] for b in range(m) if b != a])
        for (a, b), x in X.items():
            for A_, B_ in ((P[a], P[b]), (H[0][a], H[0][b]), (H[1][a], H[1][b])):
                F.add([-x, -A_, B_]); F.add([-x, A_, -B_])
            F.add([-x, T[a], T[b]]); F.add([-x, -T[a], -T[b]])
        F.add([-P[order0]]); F.add([-T[0]]); F.add([-H[0][0]])
        return F, dict(P=P, T=T, H=H, K=K)
    # q == 3
    P = [F.v('P', r) for r in range(m)]
    T = [[F.v('T', r, v) for v in range(3)] for r in range(m)]
    H = [[[F.v('H', b, r, v) for v in range(3)] for r in range(m)] for b in (0, 1)]
    K = [[F.v('K', t, v) for v in range(3)] for t in range(nt)]
    for grp in T + H[0] + H[1] + K:
        F.exactly_one(grp)
    for clk, y, s, o in ev:
        for b in (0, 1):
            guard = P[s] if b == 0 else -P[s]
            for a_, c_ in itertools.product(range(3), repeat=2):
                F.add([guard, -K[clk][a_], -H[b][o][c_], T[y][(a_ + c_) % 3]])
    Z = [F.v('Z', r) for r in range(m)]
    F.exactly_one(Z)
    X = {}
    for a in range(m):
        for b in range(m):
            if a != b:
                X[a, b] = F.v('X', a, b)
    for a in range(m):
        outs = [X[a, b] for b in range(m) if b != a]
        ins = [X[b, a] for b in range(m) if b != a]
        F.add([Z[a]] + outs); F.atmost_one(outs)
        F.add([Z[a]] + ins); F.atmost_one(ins)
        for x in outs + ins:
            F.add([-Z[a], -x])
    for (a, b), x in X.items():
        F.add([-x, -P[a], P[b]]); F.add([-x, P[a], -P[b]])
        for bb in (0, 1):
            for v in range(3):
                F.add([-x, -H[bb][a][v], H[bb][b][v]]); F.add([-x, H[bb][a][v], -H[bb][b][v]])
        for v in range(3):
            F.add([-x, -T[a][v], T[b][(v + 1) % 3]])
    # spare twin
    TW = {}
    for z in range(m):
        for w in range(m):
            if z != w:
                TW[z, w] = F.v('TW', z, w)
    F.exactly_one(list(TW.values()))
    for z in range(m):
        F.add([-Z[z]] + [TW[z, w] for w in range(m) if w != z])
    for (z, w), x in TW.items():
        F.add([-x, Z[z]])
        F.add([-x, -P[z], P[w]]); F.add([-x, P[z], -P[w]])
        for bb in (0, 1):
            for v in range(3):
                F.add([-x, -H[bb][z][v], H[bb][w][v]]); F.add([-x, H[bb][z][v], -H[bb][w][v]])
        for v in range(3):
            F.add([-x, -T[z][v], T[w][v]]); F.add([-x, T[z][v], -T[w][v]])
    F.add([-P[order0]]); F.add([T[0][0]]); F.add([H[0][0][0]])
    return F, dict(P=P, T=T, H=H, K=K)


# ---------------------------------------------------------------- encoding B (written separately)
def encode_B(ev, q, m, nt):
    pool = IDPool(start_from=1)
    cls = []
    var = lambda *k: pool.id(('b',) + k)

    def eo(lits):
        cls.append(list(lits))
        cls.extend(CardEnc.atmost(lits=lits, bound=1, vpool=pool, encoding=EncType.pairwise if len(lits) <= 6 else EncType.ladder).clauses)

    def same(x, u, w):          # x -> (u <-> w)
        cls.append([-x, -u, w]); cls.append([-x, u, -w])

    if q == 2:
        sel = lambda r: var('sel', r)
        tag = lambda r: var('tag', r)
        tab = lambda b, r: var('tab', b, r)
        key = lambda t: var('key', t)
        # event: tag(y) xor key(t) xor tab(P(s), o) == 0  via auxiliary g_e
        for i, (clk, y, s, o) in enumerate(ev):
            g = var('g', i)
            # g <-> (sel(s) ? tab1(o) : tab0(o))
            cls += [[sel(s), -tab(0, o), g], [sel(s), tab(0, o), -g],
                    [-sel(s), -tab(1, o), g], [-sel(s), tab(1, o), -g]]
            a, b_, c = tag(y), key(clk), g
            cls += [[-a, b_, c], [a, -b_, c], [a, b_, -c], [-a, -b_, -c]]
        pair = {}
        for a, b_ in itertools.combinations(range(m), 2):
            pair[a, b_] = var('pair', a, b_)
        for r in range(m):
            eo([pair[min(r, s_), max(r, s_)] for s_ in range(m) if s_ != r])
        for (a, b_), x in pair.items():
            same(x, sel(a), sel(b_)); same(x, tab(0, a), tab(0, b_)); same(x, tab(1, a), tab(1, b_))
            cls.append([-x, tag(a), tag(b_)]); cls.append([-x, -tag(a), -tag(b_)])
        return pool, cls, dict(sel=sel, tag=tag, tab=tab, key=key)
    sel = lambda r: var('sel', r)
    tag = lambda r, v: var('tag', r, v)
    tab = lambda b, r, v: var('tab', b, r, v)
    key = lambda t, v: var('key', t, v)
    for r in range(m):
        eo([tag(r, v) for v in range(3)])
        for b in (0, 1):
            eo([tab(b, r, v) for v in range(3)])
    for t in range(nt):
        eo([key(t, v) for v in range(3)])
    for i, (clk, y, s, o) in enumerate(ev):
        g = [var('g', i, v) for v in range(3)]
        eo(g)
        for v in range(3):     # g = tab(sel(s), o)
            cls.append([sel(s), -tab(0, o, v), g[v]])
            cls.append([-sel(s), -tab(1, o, v), g[v]])
        for kv in range(3):
            for gv in range(3):
                cls.append([-key(clk, kv), -g[gv], tag(y, (kv + gv) % 3)])
    # inverse permutation: back(a,b) means b is a's -1 mate: tag(b)=tag(a)-1, same profile
    spare = [var('spare', r) for r in range(m)]
    eo(spare)
    twin = [var('twin', r) for r in range(m)]
    eo(twin)
    back = {}
    for a in range(m):
        for b_ in range(m):
            if a != b_:
                back[a, b_] = var('back', a, b_)
    for a in range(m):
        outs = [back[a, b_] for b_ in range(m) if b_ != a]
        ins = [back[b_, a] for b_ in range(m) if b_ != a]
        cls.append([spare[a]] + outs)
        cls.extend(CardEnc.atmost(lits=outs, bound=1, vpool=pool, encoding=EncType.ladder).clauses)
        cls.append([spare[a]] + ins)
        cls.extend(CardEnc.atmost(lits=ins, bound=1, vpool=pool, encoding=EncType.ladder).clauses)
        for x in outs + ins:
            cls.append([-spare[a], -x])
        cls.append([-spare[a], -twin[a]])
    for (a, b_), x in back.items():
        same(x, sel(a), sel(b_))
        for bb in (0, 1):
            for v in range(3):
                same(x, tab(bb, a, v), tab(bb, b_, v))
        for v in range(3):
            cls.append([-x, -tag(a, v), tag(b_, (v - 1) % 3)])
    for z in range(m):
        for w in range(m):
            if z == w:
                continue
            both = [-spare[z], -twin[w]]
            cls.append(both + [-sel(z), sel(w)]); cls.append(both + [sel(z), -sel(w)])
            for bb in (0, 1):
                for v in range(3):
                    cls.append(both + [-tab(bb, z, v), tab(bb, w, v)])
            for v in range(3):
                cls.append(both + [-tag(z, v), tag(w, v)])
    return pool, cls, dict(sel=sel, tag=tag, tab=tab, key=key)


def run_solver(name, clauses, secs):
    s = Solver(name=name, bootstrap_with=clauses)
    timer = threading.Timer(secs, s.interrupt)
    timer.start()
    try:
        r = s.solve_limited(expect_interrupt=True)
    finally:
        timer.cancel()
    model = s.get_model() if r else None
    st = s.accum_stats()
    s.delete()
    return ('SAT' if r else 'UNSAT' if r is False else 'TIMEOUT'), model, st


def decode_model(model, q, m, nt, enc, which):
    pos = set(l for l in model if l > 0)
    if which == 'A':
        if q == 2:
            P = [int(x in pos) for x in enc['P']]
            T = [int(x in pos) for x in enc['T']]
            H = [[int(x in pos) for x in enc['H'][b]] for b in (0, 1)]
        else:
            P = [int(x in pos) for x in enc['P']]
            T = [[v for v in range(3) if enc['T'][r][v] in pos][0] for r in range(m)]
            H = [[[v for v in range(3) if enc['H'][b][r][v] in pos][0] for r in range(m)] for b in (0, 1)]
    else:
        if q == 2:
            P = [int(enc['sel'](r) in pos) for r in range(m)]
            T = [int(enc['tag'](r) in pos) for r in range(m)]
            H = [[int(enc['tab'](b, r) in pos) for r in range(m)] for b in (0, 1)]
        else:
            P = [int(enc['sel'](r) in pos) for r in range(m)]
            T = [[v for v in range(3) if enc['tag'](r, v) in pos][0] for r in range(m)]
            H = [[[v for v in range(3) if enc['tab'](b, r, v) in pos][0] for r in range(m)] for b in (0, 1)]
    return P, T, H


def verify(ev, q, m, P, T, H):
    """Independent replay: one key per clock and the grouping (profile-class balance)."""
    key = {}
    for clk, y, s, o in ev:
        v = (T[y] - H[P[s]][o]) % q
        if key.setdefault(clk, v) != v:
            return False, 'event'
    cls = {}
    for r in range(m):
        cls.setdefault((P[r], H[0][r], H[1][r]), [0] * q)[T[r]] += 1
    extra = 0
    for c in cls.values():
        if max(c) == min(c):
            continue
        if q == 2:
            return False, 'balance'
        n = min(c)
        if max(c) == n + 1 and sum(c) == 3 * n + 1 and n >= 1:
            extra += 1
        else:
            return False, 'balance'
    if q == 3 and extra != 1:
        return False, 'spare'
    return True, 'ok'
