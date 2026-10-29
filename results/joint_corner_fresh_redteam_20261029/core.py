"""Step 236 independent context-action and physical codec primitives.

Random draws use Python's Random and are distributional, not seed-identical to
step 214. Gate hashing follows the published JSON/SHA recipe.
"""
import hashlib
import json
import random

NAMESPACE = 236000000

def seed(*tags):
    raw = json.dumps([NAMESPACE, *tags], separators=(',', ':'), ensure_ascii=False).encode()
    return int.from_bytes(hashlib.sha256(raw).digest(), 'big')

def gates(a, trial):
    def digest(index):
        s = json.dumps([NAMESPACE, 'gate', trial, index], separators=(',', ':')).encode()
        return hashlib.sha256(s).hexdigest(), index
    return frozenset(sorted(range((a+1)**2), key=digest)[:(a+1)**2//2])

def dense_action(n, readers, f, g, h, a, trial):
    assert sorted(f+g) == list(range(n)) and readers[a] in f+g
    r = random.Random(seed('DP2', trial, list(h), a))
    while True:
        fp, gp = r.sample(f, len(f)), r.sample(g, len(g))
        u = list(range(n))
        for i, x in enumerate(f): u[x] = fp[i]
        for i, x in enumerate(g): u[x] = gp[i]
        xf, xg = r.sample(f, len(f)), r.sample(g, len(g))
        for x, y in zip(xf, xg):
            if r.randrange(1000000000) < 15673386: u[x], u[y] = u[y], u[x]
        if all(u[x] != readers[a] for x in readers): return tuple(u)

def compose_gather(deck, action):
    return tuple(deck[x] for x in action)

def compose_scatter(deck, action):
    out = [None] * len(deck)
    for i, x in enumerate(action): out[x] = deck[i]
    # scatter with inverse gives the same physical gather
    inv = [0] * len(action)
    for i, x in enumerate(action): inv[x] = i
    out = [None] * len(deck)
    for i, x in enumerate(inv): out[x] = deck[i]
    return tuple(out)

class Engine:
    def __init__(self, kind, deck, readers, actions, f, g, trial, pi=None):
        self.kind, self.deck, self.readers = kind, tuple(deck), tuple(readers)
        self.actions, self.f, self.g, self.trial = actions, f, g, trial
        self.a = len(readers); self.pi = tuple(pi if pi is not None else range(self.a))
        self.selected = gates(self.a, trial); self.cache = {}
    def action(self, h, a):
        if self.kind == 'TB3' or (self.kind == 'GX' and h[0]*(self.a+1)+h[1] not in self.selected):
            return self.actions[a]
        tag = (tuple(h), a)
        if tag not in self.cache:
            self.cache[tag] = dense_action(len(self.deck), self.readers, self.f, self.g, h, a, self.trial)
        return self.cache[tag]
    def codec(self, inp, decode=False, state=None):
        deck, h = (self.deck, (self.a, self.a)) if state is None else state
        out = []
        for v in inp:
            if decode:
                hits = [i for i,p in enumerate(self.pi) if deck[self.readers[p]] == v]
                if len(hits) != 1: raise ValueError('invalid ciphertext')
                a = hits[0]
            else: a = v
            physical = self.pi[a]
            c = deck[self.readers[physical]]
            out.append(a if decode else c)
            deck = compose_gather(deck, self.action(h, physical))
            h = (h[1], physical)
        return out, (deck, h)

def provenance(lengths, events, edits):
    masks = [[False]*n for n in lengths]
    for e in events:
        for t in range(e['at'], e['at']+len(e['tokens'])): masks[e['body']][t] = True
    before = sum(sum(row) for row in masks)
    for e in edits:
        for i in e['members']:
            for t in range(e['at'], e['at']+e['L']): masks[i][t] = False
    return before, sum(sum(row) for row in masks)
