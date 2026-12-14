"""W711 independent implementation (separate from w711lib/w711fast).

Schrage arithmetic, remainder-comparison rounding, physical candidate lists built from the deck, panel-sequential
branching order, pure-Python alive-interval bookkeeping with trail undo, count-based DP.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PM = 2147483647
MUL, Q, RR = 16807, 127773, 2836
HALFUP = PM - PM // 2  # 1073741824


def nxt(s):
    hi, lo = divmod(s, Q)
    t = MUL * lo - RR * hi
    return t if t > 0 else t + PM


def draw(n, s):
    q, rem = divmod((n - 1) * s, PM)
    return q + (1 if rem >= HALFUP else 0)


def physical_deck(nswaps, extra=0):
    s = 234899046
    deck = list(range(83))
    for size in range(83, 83 - nswaps, -1):
        s = nxt(s)
        j = draw(size, s)
        deck[size - 1], deck[j] = deck[j], deck[size - 1]
    for _ in range(extra):
        s = nxt(s)
    return deck, s


def eye_rows():
    p = HERE / "messages.json"
    if not p.exists():
        p = HERE.parents[2] / "data" / "derived" / "messages.json"
    m = json.load(open(p))["messages"]
    order = [("east", 1), ("west", 1), ("east", 2), ("west", 2), ("east", 3), ("west", 3), ("east", 4), ("west", 4),
             ("east", 5)]
    byso = {(v["side"], v["ordinal"]): v["values"] for v in m.values()}
    return [byso[k] for k in order]


def panel_events(rows, frame):
    """(card, previous card or None) per event."""
    out = []
    for row in rows:
        if frame == "c1":
            prev, body = None, row[1:]
        else:
            prev, body = row[2], row[3:]
        ev = []
        for c in body:
            ev.append((c, prev))
            prev = c
        out.append(ev)
    return out


class IndepSearch:
    def __init__(self, deck, s0, evc, law, A, cap=4_000_000, check_every=4, order="panel"):
        self.deck, self.law, self.A, self.evc = deck, law, A, evc
        self.N = len(deck)
        self.slot = {c: i for i, c in enumerate(deck)}
        L = max(len(e) for e in evc) + 2
        self.st = [s0]
        for _ in range(L):
            self.st.append(nxt(self.st[-1]))
        if order == "panel":
            self.sched = [(m, k) for m in range(len(evc)) for k in range(len(evc[m]))]  # panel-sequential
        else:  # event index first, panels in reverse order (differs from the primary's lockstep)
            L1 = max(len(e) for e in evc)
            self.sched = [(m, k) for k in range(L1) for m in reversed(range(len(evc))) if k < len(evc[m])]
        self.by_slot = [set() for _ in range(self.N)]
        for a in range(self.N):
            for b in range(a, self.N):
                for x in range(a, b + 1):
                    self.by_slot[x].add((a, b))
        self.alive = set((a, b) for a in range(self.N) for b in range(a, self.N))
        self.trail = []
        self.cap, self.check_every = cap, check_every
        self.nodes = 0
        self.capped = False
        self.total = 0
        self.leaves = 0

    def kill(self, iv):
        self.alive.discard(iv)
        a, b = iv
        for x in range(a, b + 1):
            self.by_slot[x].discard(iv)
        self.trail.append(iv)

    def undo(self, mark):
        while len(self.trail) > mark:
            iv = self.trail.pop()
            self.alive.add(iv)
            a, b = iv
            for x in range(a, b + 1):
                self.by_slot[x].add(iv)

    def count(self):
        """Number of partitions into exactly A alive intervals."""
        byend = {}
        for a, b in self.alive:
            byend.setdefault(b, []).append(a)
        f = [dict() for _ in range(self.N + 1)]
        f[0][0] = 1
        for b in range(self.N):
            acc = f[b + 1]
            for a in byend.get(b, ()):
                for k, c in f[a].items():
                    if k < self.A:
                        acc[k + 1] = acc.get(k + 1, 0) + c
        return f[self.N].get(self.A, 0)

    def classify(self, card, prev, x, dnext):
        """Split alive intervals containing slot x into pause-compatible and draw-compatible sets."""
        pz, dr = [], []
        for (a, b) in self.by_slot[x]:
            lst = [self.deck[i] for i in range(a, b + 1) if self.deck[i] != prev]
            n = len(lst)
            j = lst.index(card)
            if self.law == "pause" and n == 1:
                pz.append((a, b))
            elif draw(n, self.st[dnext]) == j:
                dr.append((a, b))
        return pz, dr

    def run(self):
        if self.count():
            self.go(0, [0] * len(self.evc))
        return self

    def go(self, pos, drw):
        self.nodes += 1
        if self.nodes > self.cap:
            self.capped = True
            return
        mark0 = len(self.trail)
        drw = list(drw)
        since = 0
        while pos < len(self.sched):
            m, k = self.sched[pos]
            card, prev = self.evc[m][k]
            x = self.slot[card]
            pz, dr = self.classify(card, prev, x, drw[m] + 1)
            allc = list(self.by_slot[x])
            if pz and dr:
                for choice in ("pause", "draw"):
                    mark = len(self.trail)
                    keep = set(pz if choice == "pause" else dr)
                    for iv in allc:
                        if iv not in keep:
                            self.kill(iv)
                    d2 = list(drw)
                    if choice == "draw":
                        d2[m] += 1
                    if self.count():
                        self.go(pos + 1, d2)
                    self.undo(mark)
                    if self.capped:
                        break
                self.undo(mark0)
                return
            keep = set(pz or dr)
            if not keep:
                self.undo(mark0)
                return
            if dr:
                drw[m] += 1
            changed = False
            for iv in allc:
                if iv not in keep:
                    self.kill(iv)
                    changed = True
            if changed:
                since += 1
                if since >= self.check_every:
                    since = 0
                    if not self.count():
                        self.undo(mark0)
                        return
            pos += 1
        self.leaves += 1
        self.total += self.count()
        self.undo(mark0)
