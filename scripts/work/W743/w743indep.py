"""W743 independent search (no code shared with w743lib/w737lib/w711lib).

Own loader and deal (Schrage arithmetic), panels kept separate (no prefix tree), events visited in event-index order
with panels reversed, an explicit cursor state stepped per panel, roles as explicit ordinal sets per size with physical
list building (predecessor deleted) at every check. Leaves: brute-force partition count (tiny decks only); on full-size
data any leaf is reported, not counted.
"""
import csv
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PM, AM = 2147483647, 16807
QQ, RR = PM // AM, PM % AM  # Schrage
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
sys.setrecursionlimit(50000)


def step(s):
    hi, lo = divmod(s, QQ)
    t = AM * lo - RR * hi
    return t if t > 0 else t + PM


def draw(n, s):
    """Rounded index by remainder comparison: floor(((n-1)s + floor(p/2))/p)."""
    num = (n - 1) * s
    q, r = divmod(num, PM)
    return q + (1 if r + PM // 2 >= PM else 0)


def deal(nsw, single=False):
    d = list(range(83))
    s = 234899046
    for i in range(82, 82 - nsw, -1):
        s = step(s)
        j = draw(i + 1, s)
        d[i], d[j] = d[j], d[i]
    if single:
        s = step(s)
    return d, s


def load():
    m = json.load(open(ROOT / "data" / "derived" / "messages.json"))["messages"]
    rows = [list(m[k]["values"]) for k in NAMES]
    got = {}
    with open(ROOT / "data" / "derived" / "trigrams.csv", newline="") as f:
        for r in csv.DictReader(f):
            d = r["digits_base5"]
            v = (ord(d[0]) - 48) * 25 + (ord(d[1]) - 48) * 5 + (ord(d[2]) - 48)
            got.setdefault(r["message"], []).append((int(r["index"]), v))
    for k, row in zip(NAMES, rows):
        assert [v for _, v in sorted(got[k])] == row
    return rows


def starts():
    d9, s9 = deal(9)
    d, s82 = deal(82)
    _, s83 = deal(82, True)
    return {"D9": (d9, s9), "D82": (d, s82), "D83": (d, s83)}


def panel_events(rows, B, frame):
    where = {c: i for i, c in enumerate(B)}
    out = []
    for row in rows:
        if frame == "c1":
            prev, body = -1, row[1:]
        else:
            assert row[1:3] == [66, 5]
            prev, body = where[5], row[3:]
        ev = []
        for c in body:
            ev.append((where[c], prev))
            prev = where[c]
        out.append(ev)
    return out


class Indep:
    """sizes: list of allowed sizes >= 2; maxS, maxnonS, maxpairs; mult: dict size->count or None; A."""

    def __init__(self, evp, s0, A, N=83, mult=None, cap=10**8, cpu=1800.0):
        self.evp, self.s0, self.A, self.N, self.mult = evp, s0, A, N, mult
        if mult is None:
            self.sizes = list(range(2, N - A + 2))
            self.maxS = A if A == N else A - 1
            self.maxpairs = N // 2 if self.sizes else 0
            self.maxnonS = N
        else:
            self.sizes = sorted(m for m in mult if m >= 2)
            self.maxS = mult.get(1, 0)
            self.maxpairs = mult.get(2, 0)
            self.maxnonS = N - self.maxS
        self.adj = set()
        for ev in evp:
            for x, y in ev:
                if y >= 0:
                    self.adj.add(frozenset((x, y)))
        # order: event index, panels reversed
        self.order = []
        L = max(len(e) for e in evp)
        for t in range(L):
            for p in reversed(range(len(evp))):
                if t < len(evp[p]):
                    self.order.append((p, t))
        self.cap, self.cpu = cap, cpu
        self.nodes, self.capped, self.leaves, self.count = 0, False, 0, 0
        self.leaf_states = []
        self.t0 = time.process_time()
        # explicit cursor states per draw count: S[c] = state after c+1 steps from the stop
        L = max(len(e) for e in evp) + 2
        self.S = []
        s = s0
        for _ in range(L):
            s = step(s)
            self.S.append(s)
        self.vcache = {}
        self.use_sets = True

    # role check by physical list building
    def visit_ok(self, x, m, o, inpool_y, y, s):
        """x at ordinal o of an m-pool; y (slot) deleted if inpool_y. s = state after the advance."""
        pos = list(range(m))
        if inpool_y:
            yo = o - 1 if y < x else o + 1  # any position on the correct side gives the same index
            if yo < 0 or yo >= m:
                return False
            pos.remove(yo)
        n = len(pos)
        return pos.index(o) == draw(n, s)

    def run(self):
        N = self.N
        st = {"sing": [-1] * N, "partner": [-1] * N, "forb": set(),
              "roles": [None] * N,  # dict (m,o) -> frozenset forced predecessors
              "seen": [[] for _ in range(N)],  # list of (y, s) decided draws
              "cur": [self.s0] * len(self.evp), "ptr": 0}
        self.dfs(st)
        return self

    def clone(self, st):
        return {"sing": list(st["sing"]), "partner": list(st["partner"]), "forb": set(st["forb"]),
                "roles": list(st["roles"]), "seen": [list(v) for v in st["seen"]], "cur": list(st["cur"]),
                "ptr": st["ptr"]}

    def fresh_roles(self, x):
        r = {}
        for m in self.sizes:
            for o in range(m):
                if o <= x and m - 1 - o <= self.N - 1 - x:
                    r[(m, o)] = frozenset()
        return r

    def can_pair(self, st, x, y):
        if y < 0 or 2 not in self.sizes:
            return False
        if st["partner"][x] != -1 or st["partner"][y] != -1 or st["sing"][y] == 1 or st["sing"][x] != 0:
            return False
        if frozenset((x, y)) in st["forb"]:
            return False
        if sum(1 for v in st["partner"] if v >= 0) // 2 >= self.maxpairs:
            return False
        ox = 1 if y < x else 0
        if (2, ox) not in st["roles"][x]:
            return False
        if st["sing"][y] == 0 and (2, 1 - ox) not in st["roles"][y]:
            return False
        if st["sing"][y] == -1 and sum(1 for v in st["sing"] if v == 0) >= self.maxnonS:
            return False
        return True

    def take_draw(self, st, x, y, s):
        """Filter roles of x by a draw at state s (after advance). Returns False if empty."""
        out = {}
        sing, partner = st["sing"], st["partner"]
        for (m, o), F in st["roles"][x].items():
            if m == 2:
                if self.visit_ok(x, 2, o, False, y, s):
                    out[(m, o)] = F
                continue
            if y in F:
                if self.visit_ok(x, m, o, True, y, s):
                    out[(m, o)] = F
                continue
            if self.visit_ok(x, m, o, False, y, s):
                out[(m, o)] = F
                continue
            if y < 0 or sing[y] == 1 or partner[y] != -1:
                continue
            if not self.visit_ok(x, m, o, True, y, s):
                continue
            F2 = F | {y}
            lo = sum(1 for z in F2 if z < x)
            if len(F2) > m - 1 or lo > o or len(F2) - lo > m - 1 - o:
                continue
            if all(self.visit_ok(x, m, o, True, y, s2) for (y2, s2) in st["seen"][x] if y2 == y):
                out[(m, o)] = F2
        st["roles"][x] = out
        st["seen"][x].append((y, s))
        return bool(out)

    def consistent(self, st):
        N = self.N
        sing, partner, roles = st["sing"], st["partner"], st["roles"]
        again = True
        while again:
            again = False
            for x in range(N):
                if sing[x] != 0 or partner[x] != -1:
                    continue
                keep = {}
                for (m, o), F in roles[x].items():
                    good = True
                    for y in F:
                        if sing[y] == 1 or partner[y] != -1:
                            good = False
                        elif sing[y] == 0:
                            side = range(0, o) if y < x else range(o + 1, m)
                            good = any((m, o2) in roles[y] for o2 in side)
                        if not good:
                            break
                    if good:
                        keep[(m, o)] = F
                if len(keep) < len(roles[x]):
                    if not keep:
                        return False
                    roles[x] = keep
                    again = True
            # size capacity
            for m in self.sizes:
                need = m * (self.mult[m] if self.mult else 1)
                have = sum(1 for x in range(N) if sing[x] == -1 or (sing[x] == 0 and any(k[0] == m for k in roles[x])))
                if have < need:
                    if self.mult:
                        return False
                    for x in range(N):
                        if sing[x] == 0 and any(k[0] == m for k in roles[x]):
                            roles[x] = {k: v for k, v in roles[x].items() if k[0] != m}
                            if not roles[x]:
                                return False
                            again = True
        nS = sum(1 for v in sing if v == 1)
        if nS > self.maxS:
            return False
        if self.use_sets and not self.count_sets(st):
            return False
        if self.mult is None:
            tot = 0.0
            for x in range(N):
                if sing[x] == -1:
                    tot += 1 - 1 / max(self.sizes) if self.sizes else 0
                elif sing[x] == 0:
                    tot += max(1 - 1 / k[0] for k in roles[x])
            return tot + 1e-9 >= N - self.A
        # profile: Hall check over size classes by greedy max-flow (simple augmenting)
        cls = {m: m * c for m, c in self.mult.items()}
        opts = []
        for x in range(N):
            if sing[x] == 1:
                opts.append({1})
            elif sing[x] == -1:
                opts.append(set(cls))
            else:
                opts.append({k[0] for k in roles[x]})
        load = {m: [] for m in cls}

        def aug(x, vis):
            for m in opts[x]:
                if m not in cls or m in vis:
                    continue
                vis.add(m)
                if len(load[m]) < cls[m]:
                    load[m].append(x)
                    return True
                for z in list(load[m]):
                    if aug(z, vis):
                        load[m].remove(z)
                        load[m].append(x)
                        return True
            return False

        return all(aug(x, set()) for x in range(N))

    def ok_at(self, x, m, o, y, c, st):
        """Can x with role (m,o) be emitted by a draw at count c (state S[c]) after y? y in or out of the pool."""
        key = (x, m, o, y if m > 2 else -2, c)
        r = self.vcache.get(key)
        if r is None:
            s = self.S[c]
            out_ok = self.visit_ok(x, m, o, False, y, s)
            in_ok = m > 2 and y >= 0 and self.visit_ok(x, m, o, True, y, s)
            r = (out_ok, in_ok)
            self.vcache[key] = r
        if r[0]:
            return True
        return r[1] and st["sing"][y] != 1 and st["partner"][y] == -1

    def count_sets(self, st):
        """Per panel: sets of attainable draw counts, forward and backward; roles must be usable at every visit."""
        sing, partner, roles, forb = st["sing"], st["partner"], st["roles"], st["forb"]
        for _round in range(3):
            info = []
            for ev in self.evp:
                fw = [{0}]
                opts = []
                for x, y in ev:
                    cur = fw[-1]
                    pause, drawc = False, set()
                    if sing[x] == 1:
                        pause = True
                    elif sing[x] == -1:
                        pause = True
                        drawc = set(cur)
                    elif partner[x] >= 0:
                        if partner[x] == y:
                            pause = True
                        else:
                            ox = 1 if partner[x] < x else 0
                            drawc = {c for c in cur if self.visit_ok(x, 2, ox, False, y, self.S[c])}
                    else:
                        drawc = {c for c in cur if any(self.ok_at(x, m, o, y, c, st) for (m, o) in roles[x])}
                        ox = 1 if (y >= 0 and y < x) else 0
                        if y >= 0 and (2, ox) in roles[x] and partner[y] == -1 and sing[y] != 1 \
                                and frozenset((x, y)) not in forb and (sing[y] == -1 or (2, 1 - ox) in roles[y]):
                            pause = True
                    nxt = (set(cur) if pause else set()) | {c + 1 for c in drawc}
                    if not nxt:
                        return False
                    opts.append(pause)
                    fw.append(nxt)
                # backward
                bw = [None] * (len(ev) + 1)
                bw[len(ev)] = fw[len(ev)]
                for t in range(len(ev) - 1, -1, -1):
                    x, y = ev[t]
                    b = set()
                    for c in fw[t]:
                        if opts[t] and c in bw[t + 1]:
                            b.add(c)
                        elif c + 1 in bw[t + 1] and (sing[x] == -1 or sing[x] == 0):
                            b.add(c)  # refined per role below; here: some draw reaches a completable count
                    if not b:
                        return False
                    bw[t] = b
                info.append((ev, opts, bw))
            changed = False
            need = {}
            for ev, opts, bw in info:
                for t, (x, y) in enumerate(ev):
                    if sing[x] == 0 and partner[x] == -1:
                        need.setdefault(x, []).append((y, bw[t], bw[t + 1], opts[t]))
            for x, vs in need.items():
                keep = {}
                for (m, o), F in roles[x].items():
                    good = True
                    for y, here, after, pz in vs:
                        if any(c + 1 in after and self.ok_at(x, m, o, y, c, st) for c in here):
                            continue
                        if m == 2 and y >= 0 and o == (1 if y < x else 0) and pz and (here & after):
                            continue
                        good = False
                        break
                    if good:
                        keep[(m, o)] = F
                if len(keep) < len(roles[x]):
                    if not keep:
                        return False
                    roles[x] = keep
                    changed = True
            if not changed:
                return True
        return True

    def advance(self, st):
        """Walk events in order from st['ptr'] while decided. Returns 'fail', 'leaf' or ('branch', p, t)."""
        order = self.order
        evp = self.evp
        sing, partner = st["sing"], st["partner"]
        # need per-panel next index: event (p,t) is reachable only if all (p,t'<t) done; order guarantees it
        while st["ptr"] < len(order):
            p, t = order[st["ptr"]]
            x, y = evp[p][t]
            if sing[x] == -1:
                return ("branch", p, t)
            if sing[x] == 1 or (partner[x] >= 0 and partner[x] == y):
                st["ptr"] += 1
                continue
            if partner[x] == -1 and self.can_pair(st, x, y):
                return ("branch", p, t)
            s = step(st["cur"][p])
            st["cur"][p] = s
            if not self.take_draw(st, x, y, s):
                return "fail"
            if y >= 0:
                st["forb"].add(frozenset((x, y)))
            st["ptr"] += 1
        return "leaf"

    def dfs(self, st):
        self.nodes += 1
        if self.nodes > self.cap or (self.nodes % 512 == 0 and time.process_time() - self.t0 > self.cpu):
            self.capped = True
            return
        r = self.advance(st)
        if r == "fail" or not self.consistent(st):
            return
        if r == "leaf":
            self.leaves += 1
            self.on_leaf(st)
            return
        _, p, t = r
        x, y = self.evp[p][t]
        if st["sing"][x] == -1:
            for choice in ("S", "N"):
                s2 = self.clone(st)
                if choice == "S":
                    if sum(1 for v in s2["sing"] if v == 1) >= self.maxS:
                        continue
                    s2["sing"][x] = 1
                else:
                    if sum(1 for v in s2["sing"] if v == 0) >= self.maxnonS or not self.sizes:
                        continue
                    s2["sing"][x] = 0
                    s2["roles"][x] = self.fresh_roles(x)
                if self.consistent(s2):
                    self.dfs(s2)
                if self.capped:
                    return
        else:
            for choice in ("P", "F"):
                s2 = self.clone(st)
                if choice == "P":
                    ox = 1 if y < x else 0
                    if s2["sing"][y] == -1:
                        s2["sing"][y] = 0
                        s2["roles"][y] = self.fresh_roles(y)
                    if (2, 1 - ox) not in s2["roles"][y]:
                        continue
                    s2["roles"][x] = {(2, ox): frozenset()}
                    s2["roles"][y] = {(2, 1 - ox): frozenset()}
                    s2["partner"][x], s2["partner"][y] = y, x
                else:
                    s2["forb"].add(frozenset((x, y)))
                if self.consistent(s2):
                    self.dfs(s2)
                if self.capped:
                    return

    def on_leaf(self, st):
        """Tiny decks: count partitions consistent with the leaf decisions by brute force over the rest."""
        self.leaf_states.append((tuple(i for i, v in enumerate(st["sing"]) if v == 1),
                                 tuple(sorted({tuple(sorted((x, st["partner"][x]))) for x in range(self.N)
                                               if st["partner"][x] >= 0}))))
        if self.N > 12:
            return
        sing, partner = st["sing"], st["partner"]
        S = [x for x in range(self.N) if sing[x] == 1]
        pairs = {tuple(sorted((x, partner[x]))) for x in range(self.N) if partner[x] >= 0}
        rest = [x for x in range(self.N) if sing[x] != 1 and partner[x] == -1]
        free = {x for x in range(self.N) if sing[x] == -1}
        for blocks in partitions(rest):
            if any(len(b) == 1 and b[0] not in free for b in blocks):
                continue
            if any(len(b) == 2 and frozenset(b) in self.adj for b in blocks):
                continue
            allb = [[x] for x in S] + [list(p) for p in pairs] + blocks
            if len(allb) != self.A:
                continue
            if self.mult is not None:
                from collections import Counter
                if Counter(len(b) for b in allb) != Counter({k: v for k, v in self.mult.items() if v}):
                    continue
            if replay(allb, self.evp, self.s0):
                self.count += 1


def partitions(items):
    if not items:
        yield []
        return
    first, rest = items[0], items[1:]
    for sub in partitions(rest):
        for i in range(len(sub)):
            yield sub[:i] + [[first] + sub[i]] + sub[i + 1:]
        yield [[first]] + sub


def replay(blocks, evp, s0):
    own = {}
    for b in blocks:
        for z in sorted(b):
            own[z] = sorted(b)
    for ev in evp:
        s = s0
        for x, y in ev:
            lst = [z for z in own[x] if z != y]
            if len(lst) > 1:
                s = step(s)
                if lst[draw(len(lst), s)] != x:
                    return False
    return True


def count_all(evp, s0, A, n):
    it = Indep(evp, s0, A, N=n).run()
    assert not it.capped
    return it.count


def main():
    deck, frame, prof = sys.argv[1], sys.argv[2], sys.argv[3]
    out = sys.argv[4]
    rows = load()
    B, s0 = starts()[deck]
    evp = panel_events(rows, B, frame)
    if prof.startswith("PU-"):
        A, mult = int(prof[3:]), None
    else:
        mult = json.loads(sys.argv[5])
        mult = {int(k): v for k, v in mult.items()}
        A = sum(mult.values())
    t0 = time.process_time()
    cpu = float(sys.argv[6]) if len(sys.argv) > 6 else 1800.0
    it = Indep(evp, s0, A, mult=mult, cap=10**8, cpu=cpu).run()
    res = {"deck": deck, "frame": frame, "profile": prof, "A": A, "nodes": it.nodes, "capped": it.capped,
           "leaves": it.leaves, "cpu_s": round(time.process_time() - t0, 2), "stop": s0}
    print(json.dumps(res))
    json.dump(res, open(out, "w"))


if __name__ == "__main__":
    main()
