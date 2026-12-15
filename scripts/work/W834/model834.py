"""W834 inputs, direct versus inverse observations, literal reading and verification."""
import sys
import types
from pathlib import Path
from collections import defaultdict, Counter
from random import Random
from functools import lru_cache
import json
from graph import bits, shift, checked

HERE = Path(__file__).resolve().parent
OLD = HERE.parent/'W816'
sys.path.insert(1, str(OLD))
# Use W816 with W804/W790/W756 writing only in W834. No old driver runs.
P = types.ModuleType('pairs834')
path = OLD/'pairs.py'
P.__file__ = str(path)
src = path.read_text().replace('work_W816', 'work_W834').replace('results/work/W816', 'results/work/W834')
src = src.replace("OUT.name=='W816'", "OUT.name=='W834'")
exec(compile(src, str(path), 'exec'), P.__dict__)
import proof as direct
L, base, I = P.L, P.B, P.I
GEN, OUT, ROOT, save = P.GEN, P.OUT, P.ROOT, P.save
assert GEN == ROOT/'generated/work_W834' and OUT == ROOT/'results/work/W834'
assert L.KEYS == direct.KEYS and __debug__


def rng(*tag):
    return Random('/'.join(map(str, (834,)+tag)))


def prepare(real=False):
    if real:
        w, split = P.public()
        assert w == direct.wires()
        return w, split
    P.M.prepare()


@lru_cache(None)
def tables(cid):
    stop = (9, 82, 83)[cid//16]
    m = 30 if cid & 4 else 27
    return direct.rowbank(stop, bool(cid & 8), m)


def init(c, wire):
    return c.B[0] if c.frame == 1 else wire[2]


class Packet:
    def __init__(self, c, wires, perm=None):
        self.c, self.wires = c, wires
        m, cid = c.A, c.cid
        B, Q, K = tables(cid)
        if perm:
            B = [B[i] for i in perm] + B[74:]
        C = [82*j//m if cid & 2 else j for j in range(m)]
        f = 3 if cid & 1 else 1
        assert B == list(c.B) and Q == list(map(list, c.Q))
        assert K == c.tape[:len(K)] and C == c.C and f == c.frame
        self.B, self.K = B, K
        self.lists = {}
        for g in B:
            deck = B.copy()
            deck.remove(g)
            self.lists[g] = [[deck[row[k]] for k in C] for row in Q]
        self.forbidden = any(w[f] == init(c, w) for w in wires)
        self.reset = set(range(m+1))
        self.raw, self.rev = [], {}
        if self.forbidden:
            self.reset.clear()
            return
        self.ys, self.split = I.traces(c, wires)
        ok, _ = I.eyes.split_check_physical(c, wires)
        self.split_ok = ok
        # W816 ranks and pair lists, once per physical observation.
        R, _, events = P.inverse(c, wires, self.ys)
        self.raw = [(p, i-f, key, z) for key, line in events.items() for p, i, z in line]
        # Independent jump-ahead row bank, direct emission, no ranks.
        for p in range(len(wires)-1, -1, -1):
            wire = wires[p]
            first = B[0] if f == 1 else wire[f-1]
            self.reset &= {r for r, line in enumerate(self.lists[first]) if wire[f] in line}
            for i in range(len(wire)-1, f, -1):
                g = wire[i-1]
                h = wire[i-2] if i > f+1 else first
                t = i-f
                self.rev[p, t] = ((g, h), {x for x in range(m)
                                   if wire[i] in self.lists[g][(x+K[t]) % m]})
        assert R == self.reset and len(self.raw) == len(self.rev)
        assert {(p,t): (key, z) for p,t,key,z in self.raw} == {
            k: (key, bits(s)) for k, (key, s) in self.rev.items()}

    def graph(self, length):
        m = self.c.A
        left = {}
        for p, t, key, z in self.raw:
            e = key, t % length if length else t
            left[e] = left.get(e, (1 << m)-1) & z
        right = {}
        for (p, t), (key, s) in self.rev.items():
            i = t - (t//length)*length if length else t
            right.setdefault((key, i), set(range(m))).intersection_update(s)
        return left, right

    def physical(self, reset, digits, H, length):
        """Check unnamed feasibility without decoding a fitted assignment."""
        f, m = self.c.frame, self.c.A
        for w in self.wires:
            g, h = init(self.c, w), None
            for t, v in enumerate(w[f:]):
                r = reset if not t else (H[g,h] + self.K[t] + digits[t % length if length else t]) % m
                assert v in self.lists[g][r]
                h, g = g, v

    def solve(self, length, fixed=None):
        assert self.reset
        a, b = self.graph(length)
        z, proofs = checked(self.c.A, a, b, fixed)
        for proof in proofs:
            if proof is not None:
                self.physical(min(self.reset), *proof, length)
        return z

    def literal(self, word, sign):
        c, m = self.c, self.c.A
        alpha, codes = P.M.key(c, word)
        assert alpha == ''.join(dict.fromkeys(x for x in word+c.alpha if x in c.alpha))
        wordcodes = list(map(ord, word))
        texts = []
        for p, wire in enumerate(self.wires):
            prev, older = init(c, wire), None
            rebuilt = wire[:c.frame]
            text = ''
            for t, v in enumerate(wire[c.frame:]):
                r = m if not t else (codes[prev] + sign*codes[older] +
                                      c.tape[t] + wordcodes[t % len(word)]) % m
                j = -1 if self.forbidden else c.D[r][self.ys[p][t]]
                # Physical reconstruction, with the cyclic code indexed directly.
                rr = m
                if t:
                    raw = word * 136
                    rr = (ord(raw[self.B.index(prev)]) + sign*ord(raw[self.B.index(older)])
                          + self.K[t] + ord(raw[t])) % m
                options = self.lists[prev][rr]
                assert rr == r and j == (options.index(v) if v in options else -1)
                if j < 0:
                    break
                text += alpha[j]
                deck = [x for x in c.B if x != prev]
                rebuilt.append(deck[c.Q[r][c.C[j]]])
                older, prev = prev, rebuilt[-1]
            assert rebuilt == wire[:c.frame+len(text)]
            texts.append(text)
        return texts


def compare(w):
    for i in range(8):
        s = list(range(83))
        rng('body', i).shuffle(s)
        yield 'R'+str(i), [[v[0]]+[s[j] for j in v[1:]] for v in w], None
    for i in range(8):
        s = list(range(74))
        rng('head', i).shuffle(s)
        yield 'B'+str(i), w, s
    yield 'eyes', w, None


def cell(cid, perm=None):
    decks = {k: tuple(b[j] for j in perm)+b[74:] for k, b in base.decks().items()} if perm else None
    return L.Cell(cid, decks)
