"""W730: nine panels taking turns holding cards from one pack (hold model, W672 I widened).

Physical law: panel m starts holding c0[m]; a request takes a free card and frees the previous hold;
illegal if the card is held by another panel at that moment or equals the requester's own hold.
Final hold: retain (kept for ever) or release (freed right after the last request).

F1 common cuts: cut points 0=q0<...<qr=Lmax, chunks processed uninterrupted in any order per segment.
F2 staggered launch: delay d_m in 0..Lmax, one request per tick, requests at a tick distinct and free
at the start of the tick.
"""
import csv
import json
from functools import lru_cache

P31 = 2147483647
S0 = 234899046
ORDER = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
NAMES = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
HERE = 'C:/Users/Vycto/eyeopus/W730/'


def load_wires():
    m = json.load(open(HERE + 'messages.json'))['messages']
    rows = [list(m[k]['values']) for k in ORDER]
    # independent rebuild from base-5 digits
    rebuilt = {k: {} for k in ORDER}
    with open(HERE + 'trigrams.csv', newline='') as f:
        for r in csv.DictReader(f):
            d = r['digits_base5']
            v = int(d[0]) * 25 + int(d[1]) * 5 + int(d[2])
            assert v == int(r['value'])
            rebuilt[r['message']][int(r['index'])] = v
    for k, row in zip(ORDER, rows):
        rb = [rebuilt[k][i] for i in range(len(rebuilt[k]))]
        assert rb == row, k
    return rows


def deal(nsteps=82):
    s = S0
    deck = list(range(83))
    states = []
    for i in range(82, 82 - nsteps, -1):
        s = 16807 * s % P31
        j = (i * s + P31 // 2) // P31
        deck[i], deck[j] = deck[j], deck[i]
        states.append(s)
    return deck, states


# ---------------------------------------------------------------- generic replay (independent of deciders)

def replay_events(C0, P, events, retain):
    """events: list of ticks; each tick is a list of panels making their next request in that tick.
    Sequential schedules use singleton ticks. Returns (ok, info)."""
    n = len(P)
    hold = list(C0)
    ptr = [0] * n
    done = [False] * n
    for t, tick in enumerate(events):
        start_held = {}
        for m in range(n):
            if hold[m] is not None:
                start_held[hold[m]] = m
        reqs = {}
        for m in tick:
            k = ptr[m]
            assert k < len(P[m])
            x = P[m][k]
            if x in reqs:
                return False, ('same-tick', t, m, reqs[x], x)
            if x in start_held:
                return False, ('held', t, m, start_held[x], x)
            reqs[x] = m
        for m in tick:
            hold[m] = P[m][ptr[m]]
            ptr[m] += 1
            if ptr[m] == len(P[m]):
                done[m] = True
                if not retain:
                    hold[m] = None
    assert all(ptr[m] == len(P[m]) for m in range(n))
    return True, None


def f1_events(P, cuts, orders):
    """cuts: [0,q1,...,Lmax]; orders: per segment a list of panels (active ones) -> singleton ticks."""
    ev = []
    for a, b, order in zip(cuts, cuts[1:], orders):
        for m in order:
            for k in range(a, min(b, len(P[m]))):
                ev.append([m])
    return ev


def f2_events(P, d):
    T = max(d[m] + len(P[m]) for m in range(len(P)))
    ev = []
    for t in range(T):
        ev.append([m for m in range(len(P)) if d[m] <= t < d[m] + len(P[m])])
    return ev


# ---------------------------------------------------------------- F1 decider (edges + subset DP)

def seg_preds(C0, P, a, b, retain):
    """Return (active list, pred bitmasks) or None if infeasible regardless of order."""
    n = len(P)
    act = [m for m in range(n) if a < len(P[m])]
    R = {}
    ent = {}
    lev = {}
    comp = {}
    for m in act:
        ch = P[m][a:min(b, len(P[m]))]
        ent[m] = P[m][a - 1] if a > 0 else C0[m]
        if ch[0] == ent[m] or any(x == y for x, y in zip(ch, ch[1:])):
            return None
        R[m] = set(ch)
        lev[m] = ch[-1]
        comp[m] = b >= len(P[m])
    if retain:
        for m in range(n):
            if a >= len(P[m]):
                fin = P[m][-1]
                if any(fin in R[j] for j in act):
                    return None
    pred = {m: 0 for m in act}
    for i in act:
        for j in act:
            if i == j:
                continue
            if ent[i] in R[j]:
                pred[j] |= 1 << i
            if lev[i] in R[j] and not (comp[i] and not retain):
                pred[i] |= 1 << j
    return act, pred


def count_orders(act, pred):
    full = 0
    for m in act:
        full |= 1 << m

    @lru_cache(None)
    def go(done):
        if done == full:
            return 1
        s = 0
        for m in act:
            if not done >> m & 1 and not (pred[m] & ~done):
                s += go(done | 1 << m)
        return s
    return go(0)


def count_orders_live(C0, P, a, b, retain):
    """Independent: add one panel at a time, test its chunk against the live holds of all others."""
    n = len(P)
    act = [m for m in range(n) if a < len(P[m])]
    full = 0
    for m in act:
        full |= 1 << m

    def holds(done):
        h = {}
        for m in range(n):
            if a >= len(P[m]):
                if retain:
                    h[m] = P[m][-1]
            elif done >> m & 1:
                e = min(b, len(P[m]))
                if not (e == len(P[m]) and not retain):
                    h[m] = P[m][e - 1]
            else:
                h[m] = P[m][a - 1] if a > 0 else C0[m]
        return h

    @lru_cache(None)
    def go(done):
        if done == full:
            return 1
        h = holds(done)
        s = 0
        for m in act:
            if done >> m & 1:
                continue
            own = h[m]
            others = {v for k, v in h.items() if k != m}
            ok = True
            for x in P[m][a:min(b, len(P[m]))]:
                if x in others or x == own:
                    ok = False
                    break
                own = x
            if ok:
                s += go(done | 1 << m)
        return s
    return go(0)


def acyclic(act, pred):
    rem = 0
    for m in act:
        rem |= 1 << m
    done = 0
    while rem:
        prog = False
        for m in act:
            if rem >> m & 1 and not (pred[m] & ~done):
                rem &= ~(1 << m)
                done |= 1 << m
                prog = True
        if not prog:
            return False
    return True


def f1_masks(C0, P):
    """prefix bitmasks for fast segment checks"""
    return None


def f1_exist(C0, P, retain, want_count=False):
    """Path DP over cut points. Returns dict with feasible, log10 count (if wanted), min max-segment,
    feasible first cuts. Fast existence: bitmask checks with monotone break on enter-graph cycles."""
    n = len(P)
    L = [len(p) for p in P]
    Lmax = max(L)
    ok_seg = {}
    for a in range(Lmax):
        act = [m for m in range(n) if a < L[m]]
        ent = {m: (P[m][a - 1] if a > 0 else C0[m]) for m in act}
        bad = False
        for m in act:
            if P[m][a] == ent[m]:
                bad = True
        if bad:
            continue
        finals = 0
        if retain:
            for m in range(n):
                if a >= L[m]:
                    finals |= 1 << P[m][-1]
        R = {m: 0 for m in act}
        for b in range(a + 1, Lmax + 1):
            dbl = False
            for m in act:
                if b - 1 < L[m]:
                    R[m] |= 1 << P[m][b - 1]
                    if b - 2 >= a and P[m][b - 2] == P[m][b - 1]:
                        dbl = True
            if dbl:
                break
            # monotone failures: retained finals, enter-graph cycle
            if any(R[m] & finals for m in act):
                break
            epred = {m: 0 for m in act}
            for i in act:
                bi = 1 << ent[i]
                for j in act:
                    if j != i and R[j] & bi:
                        epred[j] |= 1 << i
            if not acyclic(act, epred):
                break
            pred = dict(epred)
            for i in act:
                if b >= L[i] and not retain:
                    continue
                li = 1 << P[i][min(b, L[i]) - 1]
                for j in act:
                    if j != i and R[j] & li:
                        pred[i] |= 1 << j
            if acyclic(act, pred):
                ok_seg[(a, b)] = (act, pred)
    # path DP
    INF = 10 ** 9
    best = [INF] * (Lmax + 1)
    best[0] = 0
    reach = [False] * (Lmax + 1)
    reach[0] = True
    ways = [0] * (Lmax + 1)
    ways[0] = 1
    by_end = {}
    for (a, b) in ok_seg:
        by_end.setdefault(b, []).append(a)
    cnt_cache = {}
    for b in range(1, Lmax + 1):
        for a in by_end.get(b, []):
            if reach[a]:
                reach[b] = True
                best[b] = min(best[b], max(best[a], b - a))
                if want_count:
                    c = count_orders(*ok_seg[(a, b)])
                    cnt_cache[(a, b)] = c
                    ways[b] += ways[a] * c
    # backward reachability for first cuts
    back = [False] * (Lmax + 1)
    back[Lmax] = True
    by_start = {}
    for (a, b) in ok_seg:
        by_start.setdefault(a, []).append(b)
    for a in range(Lmax - 1, -1, -1):
        if any(back[b] for b in by_start.get(a, [])):
            back[a] = True
    first = sorted(b for b in by_start.get(0, []) if back[b])
    out = dict(feasible=reach[Lmax], min_max_seg=(best[Lmax] if reach[Lmax] else None),
               n_ok_segments=len(ok_seg), first_cuts=first)
    if want_count:
        import math
        w = ways[Lmax]
        out['count'] = w
        out['log10_count'] = (round(math.log10(w), 4) if w > 0 else None)
        out['_cnt'] = cnt_cache
    out['_ok'] = ok_seg
    out['_best'] = best
    return out


# ---------------------------------------------------------------- F2 decider

def f2_forbidden(C0, P, i, j, retain, Lmax):
    """allowed set of delta=d_i-d_j in [-Lmax,Lmax] as bitmask (bit delta+Lmax). analytic."""
    W = 2 * Lmax + 1
    forb = set()
    Li, Lj = len(P[i]), len(P[j])

    def add_ge(v):
        for dl in range(max(v, -Lmax), Lmax + 1):
            forb.add(dl)

    def add_le(v):
        for dl in range(-Lmax, min(v, Lmax) + 1):
            forb.add(dl)
    posi = {}
    for k, x in enumerate(P[i]):
        posi.setdefault(x, []).append(k)
    posj = {}
    for m, x in enumerate(P[j]):
        posj.setdefault(x, []).append(m)
    # j requests x=P_j[m] at tick d_j+m
    for m, x in enumerate(P[j]):
        for k in posi.get(x, []):
            forb.add(m - k)                      # same tick
            if k < Li - 1:
                forb.add(m - k - 1)              # i holds P_i[k] at start of d_i+k+1
            elif retain:
                add_le(m - Li)                   # retained final: d_j+m >= d_i+Li
        if x == C0[i]:
            add_ge(m)                            # d_j+m <= d_i
    # i requests x=P_i[k] at tick d_i+k
    for k, x in enumerate(P[i]):
        for m in posj.get(x, []):
            if m < Lj - 1:
                forb.add(m + 1 - k)
            elif retain:
                add_ge(Lj - k)
        if x == C0[j]:
            add_le(-k)
    mask = 0
    for dl in range(-Lmax, Lmax + 1):
        if dl not in forb:
            mask |= 1 << (dl + Lmax)
    return mask


def f2_forbidden_replay(C0, P, i, j, retain, Lmax):
    """independent: two-panel direct tick replay at every delta"""
    mask = 0
    PP = [P[i], P[j]]
    CC = [C0[i], C0[j]]
    for dl in range(-Lmax, Lmax + 1):
        d = (dl, 0) if dl >= 0 else (0, -dl)
        ok, _ = replay_events(CC, PP, f2_events(PP, d), retain)
        if ok:
            mask |= 1 << (dl + Lmax)
    return mask


class F2Solver:
    def __init__(self, C0, P, retain, Lmax=None, forb=None):
        self.n = len(P)
        self.Lmax = Lmax if Lmax is not None else max(len(p) for p in P)
        self.selfbad = any(P[m][0] == C0[m] or any(x == y for x, y in zip(P[m], P[m][1:]))
                           for m in range(self.n))
        if forb is None:
            forb = {}
            for i in range(self.n):
                for j in range(i + 1, self.n):
                    forb[(i, j)] = f2_forbidden(C0, P, i, j, retain, self.Lmax)
        self.A = {}
        Lm = self.Lmax
        for (i, j), msk in forb.items():
            self.A[(i, j)] = msk
            # reverse: e = d_j - d_i = -delta
            rev = 0
            for dl in range(-Lm, Lm + 1):
                if msk >> (dl + Lm) & 1:
                    rev |= 1 << (-dl + Lm)
            self.A[(j, i)] = rev
        self.nodes = 0

    def allowed_given(self, u, v, x, S):
        """allowed d_u values in [0,S] given d_v = x; A[(u,v)] holds e=d_u-d_v."""
        m = self.A[(u, v)]
        sh = m << x
        sh >>= self.Lmax
        return sh & ((1 << (S + 1)) - 1)

    def solve(self, S, cap, dynamic=True):
        """existence of d in [0,S]^n. returns ('SAT', d) / ('UNSAT', None) / ('CAP', None)"""
        if self.selfbad:
            return 'UNSAT', None
        n = self.n
        full = (1 << (S + 1)) - 1
        dom = [full] * n
        assign = [None] * n
        self.nodes = 0

        def rec(dom, assign):
            self.nodes += 1
            if self.nodes > cap:
                raise OverflowError
            free = [u for u in range(n) if assign[u] is None]
            if not free:
                return list(assign)
            if dynamic:
                v = min(free, key=lambda u: bin(dom[u]).count('1'))
            else:
                v = free[0]
            dv = dom[v]
            while dv:
                low = dv & -dv
                x = low.bit_length() - 1
                dv ^= low
                nd = list(dom)
                ok = True
                for u in free:
                    if u == v:
                        continue
                    nd[u] &= self.allowed_given(u, v, x, S)
                    if not nd[u]:
                        ok = False
                        break
                if not ok:
                    continue
                na = list(assign)
                na[v] = x
                nd[v] = 1 << x
                r = rec(nd, na)
                if r is not None:
                    return r
            return None
        try:
            r = rec(dom, assign)
        except OverflowError:
            return 'CAP', None
        if r is None:
            return 'UNSAT', None
        return 'SAT', r


def f2_decide(C0, P, retain, cap=5_000_000, forb=None, dynamic=True):
    """existence over spans 0..Lmax and minimum span."""
    sol = F2Solver(C0, P, retain, forb=forb)
    Lmax = sol.Lmax
    st, d = sol.solve(Lmax, cap, dynamic)
    nodes = sol.nodes
    if st != 'SAT':
        return dict(status=st, min_span=None, nodes=nodes, delays=None)
    lo, hi = 0, max(d) - min(d)
    best = [x - min(d) for x in d]
    unknown_below = False
    while lo < hi:
        mid = (lo + hi) // 2
        st2, d2 = sol.solve(mid, cap, dynamic)
        nodes += sol.nodes
        if st2 == 'SAT':
            hi = max(d2) - min(d2)
            best = [x - min(d2) for x in d2]
        elif st2 == 'UNSAT':
            lo = mid + 1
        else:
            unknown_below = True
            lo = mid + 1
    return dict(status='SAT', min_span=hi, nodes=nodes, delays=best, span_unknown_below=unknown_below)


# ---------------------------------------------------------------- planted shared-pack encoder

def encode_schedule(B, C0, letters, events, offset, retain):
    """events: list of ticks (lists of panels). Free-list rank encoder on one pack ordered by B.
    Returns ciphertext payloads. Always legal by construction."""
    n = len(letters)
    hold = list(C0)
    ptr = [0] * n
    out = [[] for _ in range(n)]
    for tick in events:
        held_start = {h for h in hold if h is not None}
        taken = set()
        newh = {}
        for m in tick:
            free = [c for c in B if c not in held_start and c not in taken]
            idx = letters[m][ptr[m]]
            x = free[(idx + offset) % len(free)]
            taken.add(x)
            out[m].append(x)
            newh[m] = x
        for m in tick:
            hold[m] = newh[m]
            ptr[m] += 1
            if ptr[m] == len(letters[m]) and not retain:
                hold[m] = None
    return out
