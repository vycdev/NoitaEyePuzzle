"""W715 independent implementation (no import of w715lib): Schrage arithmetic, slot arithmetic for the
event lists, eventwise traversal (I2) with per-clock value sets, explicit forward encoder, brute decoder."""
M = 2147483647
Q, Rr = 127773, 2836


def step(s):
    hi, lo = divmod(s, Q)
    t = 16807 * lo - Rr * hi
    return t + M if t < 0 else t


def mulmod_small(u, z):
    q, r = divmod(M, z)
    hi, lo = divmod(u, q)
    t = z * lo - r * hi
    return t + M if t < 0 else t


def rounded(n, s):
    whole, frac = divmod((n - 1) * s, M)
    return whole + (1 if frac >= (M + 1) // 2 else 0)


def deck(stop):
    s = 234899046
    slots = list(range(83))
    for i in range(82, 82 - stop, -1):
        s = step(s)
        j = rounded(i + 1, s)
        slots[i], slots[j] = slots[j], slots[i]
    return slots, s


class Machine:
    def __init__(self, B, stop, upd, zmode):
        self.B = list(B); self.stop = stop; self.upd = upd; self.zmode = zmode
        self.NL = len(B) - 1
        self.where = {c: i for i, c in enumerate(B)}

    def index_of(self, prev, c):
        """position of c in B with prev removed (slot arithmetic)."""
        a = self.where[prev]; b = self.where[c]
        assert a != b
        return b - 1 if b > a else b

    def card_at(self, prev, k):
        a = self.where[prev]
        return self.B[k + 1] if k >= a else self.B[k]

    def zval(self, c):
        return c + 1 if self.zmode == "gl" else self.where[c] + 1

    def advance(self, u, c):
        z = self.zval(c)
        if self.upd == "add":
            t = u + z
            return t - M if t >= M else t
        return mulmod_small(u, z)


def forward(m, xs, prev, keyfn, A):
    sp = A - 1
    s = m.stop; j = 0; out = []
    for x in xs:
        u = step(s)
        d = rounded(m.NL, u)
        c = m.card_at(prev, (x + keyfn(j) + d) % m.NL)
        out.append(c)
        if x == sp:
            s = m.stop; j = 0
        else:
            s = m.advance(u, c); j += 1
            if s == 0:
                raise ZeroDivisionError
        prev = c
    return out


def brute_panel(m, seq, prev, key, A, W):
    """decode with explicit key list; return tuple of space positions or None if illegal."""
    sp = A - 1
    s = m.stop; j = 0; spaces = []
    for t, c in enumerate(seq):
        u = step(s)
        d = rounded(m.NL, u)
        x = (m.index_of(prev, c) - d - key[j]) % m.NL
        if x == sp:
            if j == 0:
                return None
            spaces.append(t); s = m.stop; j = 0
        elif x < sp:
            if j == W:
                return None
            s = m.advance(u, c)
            if s == 0:
                return None
            j += 1
        else:
            return None
        prev = c
    return tuple(spaces)


class CapHit(Exception):
    pass


def eventwise(machines, seqs, prevs, A, W, cap=20_000_000, merge_probe=None, sol_limit=None):
    """I2: event-by-event DFS over all panels; per-clock allowed-value sets.
    machines/seqs/prevs: per panel. Returns solutions [(spaces per panel, domains)], count, events, capped.
    merge_probe: optional function(spaces_per_panel) -> label, tallied over solutions."""
    NL = machines[0].NL
    sp = A - 1
    letter_vals = {a: frozenset((a - x) % NL for x in range(sp)) for a in range(NL)}
    n = len(seqs)
    stats = {"events": 0, "count": 0}
    sols = []
    tally = {}

    def rec(cur, doms, spaces):
        # pick the panel with the smallest position, ties to the highest panel index
        pick = -1
        for pi in range(n - 1, -1, -1):
            pos = cur[pi][0]
            if pos < len(seqs[pi]) and (pick < 0 or pos < cur[pick][0]):
                pick = pi
        if pick < 0:
            stats["count"] += 1
            if sol_limit is None or len(sols) < sol_limit:
                sols.append((tuple(tuple(x) for x in spaces), tuple(doms)))
            if merge_probe:
                lab = merge_probe(spaces)
                tally[lab] = tally.get(lab, 0) + 1
            return
        pos, s, j, prev = cur[pick]
        m = machines[pick]
        c = seqs[pick][pos]
        u = step(s)
        d = rounded(NL, u)
        a = (m.index_of(prev, c) - d) % NL
        dj = doms[j]
        # space branch
        if j >= 1:
            v = (a - sp) % NL
            if v in dj:
                stats["events"] += 1
                if stats["events"] > cap:
                    raise CapHit
                nd = list(doms); nd[j] = frozenset((v,))
                nc = list(cur); nc[pick] = (pos + 1, m.stop, 0, c)
                spaces[pick].append(pos)
                rec(nc, nd, spaces)
                spaces[pick].pop()
        # letter branch
        if j < W:
            inter = dj & letter_vals[a]
            if inter:
                ns = m.advance(u, c)
                if ns != 0:
                    stats["events"] += 1
                    if stats["events"] > cap:
                        raise CapHit
                    nd = list(doms); nd[j] = inter
                    nc = list(cur); nc[pick] = (pos + 1, ns, j + 1, c)
                    rec(nc, nd, spaces)

    full = frozenset(range(NL))
    capped = False
    try:
        rec([(0, machines[i].stop, 0, prevs[i]) for i in range(n)], [full] * (W + 1), [[] for _ in range(n)])
    except CapHit:
        capped = True
    return {"solutions": sols, "count": stats["count"], "events": stats["events"], "capped": capped,
            "tally": tally}
