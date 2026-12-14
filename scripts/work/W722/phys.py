"""W722 independent exact check on a physical list deck.

Family: emit deck[r]; rotate left by d; if r == h swap the emitted card (now at (h-d) % n) with ANY slot q.
Bank: set of slots containing h and every reader, safety: for r in bank, r != h: (r-d) % n not in bank.
No relaxation: every partner slot q is enumerated; branches are merged only when every card still to be read in
this panel sits at the same slot (and the bank is identical). Bank carried across panels (each panel resets the deck).
"""
import sys


def path_order(n, d, h):
    # conflict graph edges (r, r-d) for r != h form the path h, h+d, h+2d, ..., h+(n-1)d
    return [(h + k * d) % n for k in range(n)]


def max_extension(n, d, h, bank):
    order = path_order(n, d, h)
    idx = {s: k for k, s in enumerate(order)}
    inb = [False] * n
    for s in bank:
        inb[idx[s]] = True
    total = len(bank)
    run = 0
    for k in range(n):
        blocked = inb[k] or (k > 0 and inb[k - 1]) or (k < n - 1 and inb[k + 1])
        if blocked:
            total += (run + 1) // 2
            run = 0
        else:
            run += 1
    total += (run + 1) // 2
    return total


SAFETY = True   # False: width-only follow-up (no safety rule, no extension test)


def bank_ok(n, d, h, bank, A):
    if len(bank) > A:
        return False
    if not SAFETY:
        return True
    for r in bank:
        if r != h and (r - d) % n in bank:
            return False
    return max_extension(n, d, h, bank) >= A


class Exact:
    def __init__(self, n, deck, d, h, A, panels, cap=2_000_000):
        self.n, self.deck, self.d, self.h, self.A = n, list(deck), d, h, A
        self.panels = panels
        self.cap = cap
        self.nodes = 0
        self.capped = False
        self.failed = set()
        self.deep = (-1, -1)
        self.fut = []
        for p in panels:
            f = [None] * (len(p) + 1)
            f[len(p)] = ()
            seen = []
            for t in range(len(p) - 1, -1, -1):
                if p[t] not in seen:
                    seen.append(p[t])
                f[t] = tuple(sorted(seen))
            self.fut.append(f)

    def run(self):
        sys.setrecursionlimit(100000)
        ok = self.dfs(0, 0, list(self.deck), frozenset([self.h]))
        return "CAP" if self.capped else ("PASS" if ok else "FAIL")

    def dfs(self, pi, t, deck, bank):
        if self.capped:
            return True
        if (pi, t) > self.deep:
            self.deep = (pi, t)
        panel = self.panels[pi]
        if t == len(panel):
            if pi + 1 == len(self.panels):
                return bank_ok(self.n, self.d, self.h, bank, self.A)
            return self.dfs(pi + 1, 0, list(self.deck), bank)
        pos = {c: i for i, c in enumerate(deck)}
        key = (pi, t, bank, tuple(pos[c] for c in self.fut[pi][t]))
        if key in self.failed:
            return False
        self.nodes += 1
        if self.nodes > self.cap:
            self.capped = True
            return True
        c = panel[t]
        r = pos[c]
        nb = bank | {r}
        if not bank_ok(self.n, self.d, self.h, nb, self.A):
            self.failed.add(key)
            return False
        d, n, h = self.d, self.n, self.h
        rot = deck[d:] + deck[:d]
        if r != h:
            ok = self.dfs(pi, t + 1, rot, nb)
        else:
            ok = False
            seen = set()
            fut = self.fut[pi][t + 1]
            a = (h - d) % n
            for q in range(n):
                z = list(rot)
                z[a], z[q] = z[q], z[a]
                zp = {cc: i for i, cc in enumerate(z)}
                sig = tuple(zp[cc] for cc in fut)
                if sig in seen:
                    continue
                seen.add(sig)
                if self.dfs(pi, t + 1, z, nb):
                    ok = True
                    break
        if not ok and not self.capped:
            self.failed.add(key)
        return ok


def encrypt(n, deck, d, h, slots, partners):
    """slots: list of reader slots (one per plaintext symbol); partners: iterator of partner slots q used at spaces."""
    deck = list(deck)
    out = []
    it = iter(partners)
    for r in slots:
        out.append(deck[r])
        deck = deck[d:] + deck[:d]
        if r == h:
            q = next(it)
            a = (h - d) % n
            deck[a], deck[q] = deck[q], deck[a]
    return out
