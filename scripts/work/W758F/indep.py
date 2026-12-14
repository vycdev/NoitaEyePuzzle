"""W758F implementation 2 (written separately): closed-form generator powers, float rounding index, set membership,
list.pop() packs, rotated-list cursor search. Used only to cross-check the main encoders glyph for glyph."""
import math

P = 2147483647
G = 16807
NC = 83


def gen(s0, n):
    """State after n advances from s0."""
    return s0 * pow(G, n, P) % P


def idx(m, s):
    return int(math.floor((m - 1) * s / P + 0.5))


class Enc:
    def __init__(self, rule, B, pid, A, init):
        self.rule, self.B = rule, list(B)
        self.pools = [set(c for c in range(NC) if pid[c] == i) for i in range(A)]
        self.lists = [sorted(p, key=self.B.index) for p in self.pools]
        self.bar = -1
        if rule == 'T5':
            self.s0 = list(init)
            self.n = [0] * A
        elif rule == 'T4':
            self.pos = init
        else:
            self.s0, self.n = init, 0
        if rule == 'T2':
            self.pack = list(self.B)

    def nxt(self, x=None):
        if self.rule == 'T5':
            self.n[x] += 1
            return gen(self.s0[x], self.n[x])
        self.n += 1
        return gen(self.s0, self.n)

    def emit(self, x):
        r, pool, lst, bar = self.rule, self.pools[x], self.lists[x], self.bar
        if pool <= {bar}:
            raise ValueError('impossible')
        if r == 'T1':
            while True:
                c = self.B[idx(83, self.nxt())]
                if c in pool and c != bar:
                    break
        elif r == 'T2':
            while True:
                if not self.pack:
                    self.pack = list(self.B)
                s = self.nxt()
                j = idx(len(self.pack), s)
                self.pack[j], self.pack[-1] = self.pack[-1], self.pack[j]
                c = self.pack.pop()
                if c in pool and c != bar:
                    break
        elif r == 'T3':
            cards = list(self.B)
            while True:
                j = idx(len(cards), self.nxt())
                cards[j], cards[-1] = cards[-1], cards[j]
                c = cards.pop()
                if c in pool and c != bar:
                    break
        elif r == 'T4':
            order = self.B[self.pos + 1:] + self.B[:self.pos + 1]
            c = next(c for c in order if c in pool and c != bar)
            self.pos = self.B.index(c)
        elif r in ('T5', 'T7'):
            while True:
                c = lst[idx(len(lst), self.nxt(x) if r == 'T5' else self.nxt())]
                if c != bar:
                    break
        elif r == 'T6':
            cand = [c for c in lst if c != bar]
            c = cand[0] if len(cand) == 1 else cand[idx(len(cand), self.nxt())]
        elif r == 'N1':
            cand = [c for c in lst if c != bar]
            c = cand[idx(len(cand), self.nxt())]
        self.bar = c
        return c
