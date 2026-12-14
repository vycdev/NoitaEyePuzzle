"""W685 library: seeded generator, banks, plants and the three checkers.

Machine: deck = slot -> card. At reader slot r emit deck[r], then gather by q: new[j] = old[q[j]].
Transport form (checker C): state pos[label] = current slot of the card that started at slot `label`;
an action q moves the card at slot s to slot inv_q[s].
"""
import time

P = 2**31 - 1
S0 = 234899046
H_EXPECT = 278659395
DEALT = [50, 80, 36, 76, 63, 34, 27, 77, 33]
BODY_LENS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
NAMES = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']


class Gen:
    def __init__(self, s):
        self.s = s
        self.draws = 0

    def R(self, n):
        self.s = 16807 * self.s % P
        self.draws += 1
        return ((n - 1) * self.s + P // 2) // P

    def shuffle(self, lst):
        a = list(lst)
        for i in range(len(a) - 1, 0, -1):
            j = self.R(i + 1)
            a[i], a[j] = a[j], a[i]
        return a


def seeded_deck():
    g = Gen(S0)
    D = g.shuffle(range(83))
    assert D[74:] == DEALT, D[74:]
    assert g.s == H_EXPECT, g.s
    return D, g.s


def inverse(q):
    inv = [0] * len(q)
    for j, x in enumerate(q):
        inv[x] = j
    return inv


def domains(R, menu, safe=True):
    """dom[r] = indices of actions q with r not in q(R) (safe) or all actions."""
    dom = {}
    for r in R:
        dom[r] = [i for i, q in enumerate(menu) if not safe or all(q[x] != r for x in R)]
    return dom


def make_bank(g, A, kind):
    """Draw one bank from generator g. Returns dict (readers in letter order, menu)."""
    start = g.s
    d0 = g.draws
    readers = g.shuffle(range(83))[:A]
    Rset = set(readers)
    extra = {}
    if kind == 'F5':
        menu = [g.shuffle(range(83)) for _ in range(5)]
    elif kind == 'QC':
        nonr = [x for x in range(83) if x not in Rset]
        sh = g.shuffle(nonr)
        Q = [None] * 83
        for a, r in enumerate(readers):
            Q[r] = sh[a]
        used = set(Q[r] for r in readers)
        rest = g.shuffle([x for x in range(83) if x not in used])
        for site, img in zip(nonr, rest):
            Q[site] = img
        assert sorted(Q) == list(range(83))
        cuts = g.shuffle(range(83))[:A]
        menu = [[Q[(j + k) % 83] for j in range(83)] for k in cuts]
        extra = {'Q': Q, 'cuts': cuts}
    else:
        raise ValueError(kind)
    for q in menu:
        assert sorted(q) == list(range(83))
    return dict(readers=readers, menu=menu, start=start, end=g.s, draws=g.draws - d0, **extra)


def normalize_text(path, lang):
    raw = open(path, encoding='utf-8').read().upper()
    keep = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ') | (set('ÅÄÖ') if lang == 'FI' else set())
    out = []
    prev_space = True
    for ch in raw:
        if ch in keep:
            out.append(ch)
            prev_space = False
        elif not prev_space:
            out.append(' ')
            prev_space = True
    return ''.join(out).strip()


def alphabet(lang):
    return 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' + ('ÅÄÖ' if lang == 'FI' else '') + ' '


def encrypt(D, readers, menu, letters, chooser):
    """letters: list of letter indices. chooser(r) -> action index. Returns cards and action indices."""
    deck = list(D)
    out, acts = [], []
    for a in letters:
        r = readers[a]
        out.append(deck[r])
        i = chooser(r)
        acts.append(i)
        q = menu[i]
        deck = [deck[q[j]] for j in range(len(q))]
    return out, acts


def rr_order(lens):
    order = []
    for t in range(max(lens)):
        for m, L in enumerate(lens):
            if t < L:
                order.append((m, t))
    return order


class Cap(Exception):
    pass


def reach_sets(R, menu, n):
    reach = [set(R)]
    full = set(range(n))
    while reach[-1] != full and len(reach) < 200:
        prev = reach[-1]
        nxt = set()
        for q in menu:
            for x in prev:
                nxt.add(q[x])
        if nxt == prev:
            break
        reach.append(nxt)
    return reach


def check_C(norm, R, menu, dom, n=83, cap_nodes=200000, cap_sec=5.0, injective=False, lookahead=True):
    """Consistency checker, transport form, start = identity. Returns (status, f, nodes)."""
    isR = [False] * n
    for r in R:
        isR[r] = True
    invs = [inverse(q) for q in menu]
    reach = reach_sets(R, menu, n) if lookahead else [set(R)]
    reachb = [[p in s for p in range(n)] for s in reach]
    nreach = len(reachb)
    order = rr_order([len(w) for w in norm])
    K = len(order)
    ident = tuple(range(n))
    st = {'nodes': 0, 't0': time.perf_counter(), 'f': None}

    def look_ok(m, t, state):
        w = norm[m]
        for j in range(2, nreach + 1):
            if t + j >= len(w):
                break
            if not reachb[j - 1][state[w[t + j]]]:
                return False
        return True

    def run(k, states, f, usedA):
        states = list(states)
        while k < K:
            st['nodes'] += 1
            if st['nodes'] > cap_nodes or (st['nodes'] & 1023 == 0 and time.perf_counter() - st['t0'] > cap_sec):
                raise Cap
            m, t = order[k]
            r = states[m][norm[m][t]]
            if not isR[r]:
                return False
            a = f[r]
            if a < 0:
                for a in dom[r]:
                    if injective and a in usedA:
                        continue
                    inv = invs[a]
                    s2 = tuple(inv[p] for p in states[m])
                    if lookahead and not look_ok(m, t, s2):
                        continue
                    f2 = f[:]
                    f2[r] = a
                    st2 = states[:]
                    st2[m] = s2
                    if run(k + 1, st2, f2, usedA | {a}):
                        return True
                return False
            inv = invs[a]
            states[m] = tuple(inv[p] for p in states[m])
            if lookahead and not look_ok(m, t, states[m]):
                return False
            k += 1
        st['f'] = f
        return True

    try:
        ok = run(0, [ident] * len(norm), [-1] * n, frozenset())
    except Cap:
        return 'cap', None, st['nodes']
    return ('open' if ok else 'closed'), st['f'], st['nodes']


def check_Cphys(norm, R, menu, dom, n=83, cap_nodes=2000000, cap_sec=60.0, injective=False):
    """Independent checker: physical deck slot -> card, start identity, list.index lookups,
    reverse menu order, no lookahead."""
    Rs = set(R)
    order = rr_order([len(w) for w in norm])
    K = len(order)
    count = [0]
    t0 = time.perf_counter()
    found = [None]
    # explicit stack of frames: (k, decks, fmap, used, options_iterator_state)
    decks0 = [list(range(n)) for _ in norm]

    def run(k, decks, fmap, used):
        decks = [d for d in decks]
        while k < K:
            count[0] += 1
            if count[0] > cap_nodes or (count[0] % 4096 == 0 and time.perf_counter() - t0 > cap_sec):
                raise Cap
            m, t = order[k]
            d = decks[m]
            r = d.index(norm[m][t])
            if r not in Rs:
                return False
            if r not in fmap:
                for a in reversed(dom[r]):
                    if injective and a in used:
                        continue
                    q = menu[a]
                    nd = [d[q[j]] for j in range(n)]
                    fm = dict(fmap)
                    fm[r] = a
                    dd = list(decks)
                    dd[m] = nd
                    if run(k + 1, dd, fm, used | {a}):
                        return True
                return False
            q = menu[fmap[r]]
            decks[m] = [d[q[j]] for j in range(n)]
            k += 1
        found[0] = fmap
        return True

    try:
        ok = run(0, decks0, {}, frozenset())
    except Cap:
        return 'cap', None, count[0]
    return ('open' if ok else 'closed'), found[0], count[0]


def check_R1_panel(word, R, menu, dom, n=83, cap_nodes=200000):
    """Relaxed any-action walk on one panel (normalized, start identity). W675 Follow-up 6 predicate."""
    isR = [False] * n
    for r in R:
        isR[r] = True
    invs = [inverse(q) for q in menu]
    reach = reach_sets(R, menu, n)
    reachb = [[p in s for p in range(n)] for s in reach]
    cnt = [0]
    L = len(word)
    seen = set()

    def ok_future(t, state):
        for j in range(1, len(reachb) + 1):
            if t + j >= L:
                break
            if not reachb[j - 1][state[word[t + j]]]:
                return False
        return True

    def run(t, state):
        if t == L:
            return True
        key = (t, state)
        if key in seen:
            return False
        cnt[0] += 1
        if cnt[0] > cap_nodes:
            raise Cap
        r = state[word[t]]
        if not isR[r]:
            seen.add(key)
            return False
        for a in dom[r]:
            inv = invs[a]
            s2 = tuple(inv[p] for p in state)
            if not ok_future(t, s2):
                continue
            if run(t + 1, s2):
                return True
        seen.add(key)
        return False

    try:
        return ('open' if run(0, tuple(range(n))) else 'closed'), cnt[0]
    except Cap:
        return 'cap', cnt[0]


def replay(norm, R, menu, f, n=83):
    """Forward re-encryption of the normalized panels from the found map, physical form, start identity.
    Returns the reader token streams if every emitted label equals the observed one."""
    toks = []
    for w in norm:
        deck = list(range(n))
        inv_pos = None
        tk = []
        for x in w:
            r = deck.index(x)
            if r not in f:
                return None
            tk.append(r)
            q = menu[f[r]]
            deck = [deck[q[j]] for j in range(n)]
        toks.append(tk)
    # forward direction: re-emit from the token stream and compare
    for w, tk in zip(norm, toks):
        deck = list(range(n))
        for x, r in zip(w, tk):
            if deck[r] != x or r not in set(R):
                return None
            q = menu[f[r]]
            deck = [deck[q[j]] for j in range(n)]
    return toks


def ioc(seq):
    from collections import Counter
    c = Counter(seq)
    N = len(seq)
    return sum(v * (v - 1) for v in c.values()) / (N * (N - 1)) if N > 1 else 0.0


# ---------------------------------------------------------------------------------------------
# v2 (declared after the v1 synthetic caps on QC banks): propagate bound readers in every panel,
# then branch on the blocked reader with the fewest surviving actions (unit propagation).

def check_C2(norm, R, menu, dom, n=83, cap_nodes=200000, cap_sec=5.0, injective=False, lookahead=True, limit=1, want_sols=False):
    isR = [False] * n
    for r in R:
        isR[r] = True
    invs = [inverse(q) for q in menu]
    reach = reach_sets(R, menu, n) if lookahead else [set(R)]
    reachb = [[p in s for p in range(n)] for s in reach]
    nreach = len(reachb)
    M = len(norm)
    lens = [len(w) for w in norm]
    st = {'nodes': 0, 't0': time.perf_counter(), 'f': None}

    def tick():
        st['nodes'] += 1
        if st['nodes'] > cap_nodes or (st['nodes'] & 1023 == 0 and time.perf_counter() - st['t0'] > cap_sec):
            raise Cap

    def look_ok(m, t, state):
        w = norm[m]
        for j in range(1, nreach + 1):
            if t + j >= lens[m]:
                break
            if not reachb[j - 1][state[w[t + j]]]:
                return False
        return True

    def advance(m, state, t, f):
        """Panel m stands at step t (its observed card already at a reader whose action is f-bound or
        just bound). Apply actions while bound; return (ok, state, t) with t = next unbound step or end."""
        w = norm[m]
        while t < lens[m]:
            tick()
            r = state[w[t]]
            if not isR[r]:
                return False, state, t
            a = f[r]
            if a < 0:
                return True, state, t
            inv = invs[a]
            state = tuple(inv[p] for p in state)
            if lookahead and not look_ok(m, t, state):
                return False, state, t
            t += 1
        return True, state, t

    def search(states, ts, f, used):
        blocked = {}
        for m in range(M):
            if ts[m] < lens[m]:
                blocked.setdefault(states[m][norm[m][ts[m]]], []).append(m)
        if not blocked:
            st['f'] = f
            st.setdefault('sols', []).append(f)
            return len(st['sols']) >= limit
        best = None
        for r in sorted(blocked):
            surv = []
            for a in dom[r]:
                if injective and a in used:
                    continue
                f2 = f[:]
                f2[r] = a
                s2 = list(states)
                t2 = list(ts)
                good = True
                for m in blocked[r]:
                    ok, s2[m], t2[m] = advance(m, states[m], ts[m], f2)
                    if not ok:
                        good = False
                        break
                if good:
                    surv.append((a, s2, t2, f2))
            if best is None or len(surv) < len(best[1]):
                best = (r, surv)
            if len(surv) <= 1:
                break
        r, surv = best
        for a, s2, t2, f2 in surv:
            if search(s2, t2, f2, used | {a}):
                return True
        return False

    ident = tuple(range(n))
    try:
        states, ts = [], []
        f0 = [-1] * n
        ok = True
        for m in range(M):
            good, s, t = advance(m, ident, 0, f0)
            if not good:
                ok = False
                break
            states.append(s)
            ts.append(t)
        ok = ok and search(states, ts, f0, frozenset())
    except Cap:
        if want_sols:
            return 'cap', st.get('sols', []), st['nodes']
        return 'cap', None, st['nodes']
    if want_sols:
        return ('open' if st.get('sols') else 'closed'), st.get('sols', []), st['nodes']
    return ('open' if ok else 'closed'), st['f'], st['nodes']


def check_C2phys(norm, R, menu, dom, n=83, cap_nodes=2000000, cap_sec=60.0, injective=False):
    """Independent v2: physical decks (slot -> card) with list.index, no lookahead, blocked readers
    scanned in descending order, actions tried in reverse order."""
    Rs = set(R)
    M = len(norm)
    cnt = [0]
    t0 = time.perf_counter()
    out = [None]

    def adv(m, deck, t, fm):
        w = norm[m]
        while t < len(w):
            cnt[0] += 1
            if cnt[0] > cap_nodes or (cnt[0] % 4096 == 0 and time.perf_counter() - t0 > cap_sec):
                raise Cap
            r = deck.index(w[t])
            if r not in Rs:
                return None
            if r not in fm:
                return deck, t
            q = menu[fm[r]]
            deck = [deck[q[j]] for j in range(n)]
            t += 1
        return deck, t

    def rec(decks, ts, fm, used):
        blk = {}
        for m in range(M):
            if ts[m] < len(norm[m]):
                blk.setdefault(decks[m].index(norm[m][ts[m]]), []).append(m)
        if not blk:
            out[0] = fm
            return True
        best = None
        for r in sorted(blk, reverse=True):
            surv = []
            for a in reversed(dom[r]):
                if injective and a in used:
                    continue
                fm2 = dict(fm)
                fm2[r] = a
                d2 = list(decks)
                t2 = list(ts)
                good = True
                for m in blk[r]:
                    res = adv(m, decks[m], ts[m], fm2)
                    if res is None:
                        good = False
                        break
                    d2[m], t2[m] = res
                if good:
                    surv.append((a, d2, t2, fm2))
            if best is None or len(surv) < len(best[1]):
                best = (r, surv)
            if not surv:
                break
        for a, d2, t2, fm2 in best[1]:
            if rec(d2, t2, fm2, used | {a}):
                return True
        return False

    try:
        decks, ts = [], []
        ok = True
        for m in range(M):
            res = adv(m, list(range(n)), 0, {})
            if res is None:
                ok = False
                break
            decks.append(res[0])
            ts.append(res[1])
        ok = ok and rec(decks, ts, {}, frozenset())
    except Cap:
        return 'cap', None, cnt[0]
    return ('open' if ok else 'closed'), out[0], cnt[0]
