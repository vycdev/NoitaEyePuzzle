"""W743 primary: scattered pools in B order, one shared Park-Miller cursor per panel (reset to the stop), PAUSE law
(no draw when the reduced list has one card), previous glyph removed if in the pool.

Exact DFS over pause decisions (singleton set, pausing two-card pools) in lockstep over a prefix tree of the nine
panels, with W737's B-order per-visit ordinal law at every decided draw. Leaves: W737 card fixpoint, B-ordered pool
enumeration with exact replay, exact cover. See notes/work/WORK_W743.md.
"""
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parent / "W711"))
sys.path.insert(2, str(HERE.parent / "W737"))
from w711lib import decks, load_eyes, events, P, G, HALF  # noqa: E402

sys.setrecursionlimit(20000)


def R(n, s):
    return ((n - 1) * s + HALF) // P


class Trie:
    """Prefix tree of event sequences. Node i: X[i] emitted slot, Y[i] excluded predecessor slot (-1 none)."""

    def __init__(self, evp):
        self.X, self.Y, self.D, self.ch = [], [], [], []
        self.roots = []
        index = {}
        for ev in evp:
            par = None
            for t, (x, y) in enumerate(ev):
                key = (par, x, y)
                if key not in index:
                    i = len(self.X)
                    index[key] = i
                    self.X.append(x)
                    self.Y.append(y)
                    self.D.append(t)
                    self.ch.append([])
                    if par is None:
                        self.roots.append(i)
                    else:
                        self.ch[par].append(i)
                par = index[key]
        self.n = len(self.X)
        self.maxdepth = max(self.D) + 1


def edge(a, b):
    return 1 << (a * 83 + b if a < b else b * 83 + a)


class Profile:
    """sizes: None (unrestricted, A pools, sizes 1..84-A) or dict size -> number of pools (exact multiset)."""

    def __init__(self, A, sizes=None, N=83):
        self.A, self.N = A, N
        self.mult = sizes
        if sizes is None:
            self.allowed = list(range(2, N - A + 2))
            self.maxS = A if A == N else A - 1
            self.maxnonS = N
            self.maxpairs = N // 2
        else:
            assert sum(sizes.values()) == A and sum(m * c for m, c in sizes.items()) == N
            self.allowed = sorted(m for m in sizes if m >= 2)
            self.maxS = sizes.get(1, 0)
            self.maxnonS = N - self.maxS
            self.maxpairs = sizes.get(2, 0)
        self.mmax = max(self.allowed) if self.allowed else 1
        if not self.allowed:
            self.maxpairs = 0


class Search:
    def __init__(self, evp, s0, profile, nslots=83, cap=5_000_000, cpu_cap=1800.0, keep=50, leafcap=300_000):
        self.evp, self.N, self.pf = evp, nslots, profile
        self.trie = Trie(evp)
        K = max(len(e) for e in evp) + 2
        self.K = K
        self.ALL = (1 << (K + 1)) - 1
        st = []
        s = s0
        for _ in range(K):
            s = G * s % P
            st.append(s)  # st[k] = state used by a draw with k draws before
        self.RT = {m: [R(m, v) for v in st] for m in range(1, max(profile.mmax, 2) + 1)}
        self.st = st
        self.MO = {}
        for m, row in self.RT.items():
            d = {}
            for k, o in enumerate(row):
                d[o] = d.get(o, 0) | (1 << k)
            self.MO[m] = d
        self.lookahead_on = True
        self.cap, self.cpu_cap, self.keep, self.leafcap = cap, cpu_cap, keep, leafcap
        self.nodes = 0
        self.capped = False
        self.leaves = 0
        self.total = 0
        self.survivors = []
        self.leafcapped = 0
        self.maxdepth_reached = 0
        self.t0 = time.process_time()
        # adjacency edges present in data (a two-card pool of adjacent cards always pauses at its transitions)
        self.adj = 0
        for ev in evp:
            for x, y in ev:
                if y >= 0:
                    self.adj |= edge(x, y)
        self.init_roles = {}
        self.leaf_mode = "full"
        self.leaf_sigs = []

    # ---------- roles ----------
    def init_dom(self, x):
        d = self.init_roles.get(x)
        if d is None:
            N = self.N
            d = {}
            for m in self.pf.allowed:
                for o in range(m):
                    if x >= o and (N - 1 - x) >= (m - 1 - o):
                        d[(m, o)] = frozenset()
            self.init_roles[x] = d
        return d

    def apply_visit(self, st, x, y, k):
        """Filter dom[x] by a decided draw (y excluded predecessor, k draws before). Returns new dict or None."""
        sing, partner, hist = st["sing"], st["partner"], st["hist"]
        RT = self.RT
        new = {}
        d = 1 if (0 <= y < x) else 0
        y_ok = y >= 0 and sing[y] != 1 and partner[y] == -1
        for (m, o), F in st["dom"][x].items():
            if m == 2:
                if RT[2][k] == o:
                    new[(m, o)] = F
                continue
            rin = RT[m - 1][k] + d
            if y in F:
                if o == rin:
                    new[(m, o)] = F
            elif o == RT[m][k]:
                new[(m, o)] = F
            elif y_ok and o == rin:
                if len(F) + 1 > m - 1:
                    continue
                below = sum(1 for z in F if z < x) + d
                if below > o or (len(F) + 1 - below) > (m - 1 - o):
                    continue
                if all(o == RT[m - 1][k2] + d for (y2, k2) in hist[x] if y2 == y):
                    new[(m, o)] = F | {y}
        return new if new else None

    def pair_possible(self, st, x, y):
        if y < 0 or 2 not in self.pf.allowed:
            return False
        sing, partner, dom = st["sing"], st["partner"], st["dom"]
        if partner[x] != -1 or partner[y] != -1 or sing[y] == 1 or sing[x] != 0:
            return False
        if st["forb"] & edge(x, y):
            return False
        if st["npairs"] >= self.pf.maxpairs:
            return False
        if (2, 1 if y < x else 0) not in dom[x]:
            return False
        if sing[y] == 0 and (2, 1 if x < y else 0) not in dom[y]:
            return False
        if sing[y] == -1 and st["nnonS"] >= self.pf.maxnonS:
            return False
        return True

    # ---------- processing ----------
    def process(self, st, work):
        """Advance through decided events. work: list of (node, k). Returns False on contradiction.
        Leaves the blocked frontier in st['blocked']."""
        tr = self.trie
        X, Y, CH = tr.X, tr.Y, tr.ch
        sing, partner = st["sing"], st["partner"]
        blocked = []
        while work:
            node, k = work.pop()
            x, y = X[node], Y[node]
            sx = sing[x]
            if sx == 1:
                for c in CH[node]:
                    work.append((c, k))
                continue
            if sx == -1:
                blocked.append((node, k))
                continue
            px = partner[x]
            if px >= 0 and px == y:
                for c in CH[node]:
                    work.append((c, k))
                continue
            if px == -1 and self.pair_possible(st, x, y):
                blocked.append((node, k))
                continue
            nd = self.apply_visit(st, x, y, k)
            if nd is None:
                return False
            st["dom"][x] = nd
            st["hist"][x] = st["hist"][x] + ((y, k),)
            if y >= 0:
                st["forb"] |= edge(x, y)
            for c in CH[node]:
                work.append((c, k + 1))
        st["blocked"] = blocked
        return True

    # ---------- propagation / bounds ----------
    def propagate(self, st):
        sing, partner, dom = st["sing"], st["partner"], st["dom"]
        N, pf = self.N, self.pf
        changed = True
        while changed:
            changed = False
            # forced-member support
            for x in range(N):
                if sing[x] != 0 or partner[x] != -1:
                    continue
                dx = dom[x]
                bad = None
                for (m, o), F in dx.items():
                    if not F:
                        continue
                    for y in F:
                        if sing[y] == 1 or partner[y] != -1:
                            ok = False
                        elif sing[y] == -1:
                            ok = True
                        else:
                            dy = dom[y]
                            if y < x:
                                ok = any((m, o2) in dy for o2 in range(o))
                            else:
                                ok = any((m, o2) in dy for o2 in range(o + 1, m))
                        if not ok:
                            if bad is None:
                                bad = []
                            bad.append((m, o))
                            break
                if bad:
                    nd = {key: v for key, v in dx.items() if key not in set(bad)}
                    if not nd:
                        return False
                    dom[x] = nd
                    changed = True
            # per-size live count
            cnt = {m: 0 for m in pf.allowed}
            for x in range(N):
                if sing[x] == -1:
                    for m in pf.allowed:
                        cnt[m] += 1
                elif sing[x] == 0:
                    for m in {m for (m, o) in dom[x]}:
                        cnt[m] += 1
            dead = {m for m in pf.allowed if cnt[m] < m}
            if pf.mult is not None:
                dead |= {m for m in pf.allowed if cnt[m] < m * pf.mult[m]}
            if dead:
                for x in range(N):
                    if sing[x] == 0:
                        dx = dom[x]
                        if any(m in dead for (m, o) in dx):
                            nd = {key: v for key, v in dx.items() if key[0] not in dead}
                            if not nd:
                                return False
                            dom[x] = nd
                            changed = True
                if pf.mult is not None:
                    return False  # a required size class cannot be filled
        if not self.bound(st):
            return False
        if self.lookahead_on:
            return self.lookahead(st)
        return True

    # ---------- draw-count bitsets over the whole prefix tree ----------
    def role_mask(self, x, y, m, o, st):
        """Bitmask over k (draws before) at which a draw at an event (x after y) is consistent with role (m,o)."""
        MO = self.MO
        if m == 2:
            return MO[2].get(o, 0)
        msk = MO[m].get(o, 0)
        if y >= 0 and st["sing"][y] != 1 and st["partner"][y] == -1:
            d = 1 if y < x else 0
            if 0 <= o - d < m - 1:
                msk |= MO[m - 1].get(o - d, 0)
        return msk

    def lookahead(self, st):
        tr = self.trie
        X, Y, CH = tr.X, tr.Y, tr.ch
        sing, partner, dom = st["sing"], st["partner"], st["dom"]
        n = tr.n
        ALL = self.ALL
        for _round in range(3):
            pz = [False] * n
            dz = [0] * n
            for e in range(n):
                x, y = X[e], Y[e]
                sx = sing[x]
                if sx == 1:
                    pz[e] = True
                elif sx == -1:
                    pz[e] = True
                    dz[e] = ALL
                else:
                    px = partner[x]
                    if px >= 0:
                        if px == y:
                            pz[e] = True
                        else:
                            dz[e] = self.MO[2].get(1 if px < x else 0, 0)
                    else:
                        msk = 0
                        for (m, o) in dom[x]:
                            msk |= self.role_mask(x, y, m, o, st)
                        dz[e] = msk
                        if y >= 0 and (2, 1 if y < x else 0) in dom[x] and partner[y] == -1 and sing[y] != 1 \
                                and not (st["forb"] & edge(x, y)) and (sing[y] == -1 or (2, 1 if x < y else 0) in dom[y]):
                            pz[e] = True
            F = [0] * n
            for r in tr.roots:
                F[r] = 1
            for e in range(n):
                f = F[e]
                if not f:
                    return False
                nf = (f if pz[e] else 0) | ((f & dz[e]) << 1)
                if not nf:
                    return False
                for c in CH[e]:
                    F[c] = nf
            Bk = [0] * n
            for e in range(n - 1, -1, -1):
                bn = ALL
                for c in CH[e]:
                    bn &= Bk[c]
                b = (bn if pz[e] else 0) | ((bn >> 1) & dz[e])
                b &= F[e]
                if not b:
                    return False
                Bk[e] = b
            # role support at every visit
            changed = False
            visits = {}
            for e in range(n):
                x = X[e]
                if sing[x] == 0 and partner[x] == -1:
                    visits.setdefault(x, []).append(e)
            for x, es in visits.items():
                keep = {}
                for (m, o), Fr in dom[x].items():
                    ok = True
                    for e in es:
                        y = Y[e]
                        bn = ALL
                        for c in CH[e]:
                            bn &= Bk[c]
                        f = Bk[e]  # feasible k at e (already intersected with F)
                        if (self.role_mask(x, y, m, o, st) & f & (bn >> 1)):
                            continue
                        # pause via pair with y
                        if m == 2 and y >= 0 and o == (1 if y < x else 0) and pz[e] and (f & bn):
                            continue
                        ok = False
                        break
                    if ok:
                        keep[(m, o)] = Fr
                if len(keep) < len(dom[x]):
                    if not keep:
                        return False
                    dom[x] = keep
                    changed = True
            if not changed:
                return True
        return True

    def bound(self, st):
        sing, partner, dom = st["sing"], st["partner"], st["dom"]
        pf = self.pf
        nS = sum(1 for v in sing if v == 1)
        if nS > pf.maxS:
            return False
        if pf.mult is None:
            need = self.N - pf.A
            tot = 0.0
            full = 1 - 1 / pf.mmax
            for x in range(self.N):
                if sing[x] == -1:
                    tot += full
                elif sing[x] == 0:
                    tot += 1 - 1 / max(m for (m, o) in dom[x])
            return tot >= need - 1e-9
        return self.flow_ok(st)

    def flow_ok(self, st):
        """Profile: every card assignable to a size class (1 = singleton) within capacity m * count."""
        sing, dom = st["sing"], st["dom"]
        mult = self.pf.mult
        capc = {m: m * c for m, c in mult.items()}
        allc = sorted(capc)
        opts = []
        for x in range(self.N):
            if sing[x] == 1:
                opts.append([1])
            elif sing[x] == -1:
                opts.append(allc)
            else:
                opts.append(sorted({m for (m, o) in dom[x]}))
        used = {m: [] for m in allc}

        def aug(x, seen):
            for m in opts[x]:
                if m in seen or m not in capc:
                    continue
                seen.add(m)
                if len(used[m]) < capc[m]:
                    used[m].append(x)
                    return True
                for z in list(used[m]):
                    if aug(z, seen):
                        used[m].remove(z)
                        used[m].append(x)
                        return True
            return False

        for x in sorted(range(self.N), key=lambda z: len(opts[z])):
            if not aug(x, set()):
                return False
        return True

    # ---------- search ----------
    def new_state(self):
        N = self.N
        return {"sing": [-1] * N, "partner": [-1] * N, "dom": [None] * N, "hist": [()] * N, "forb": 0,
                "npairs": 0, "nnonS": 0, "blocked": [], "dec": []}

    @staticmethod
    def copy(st):
        return {"sing": list(st["sing"]), "partner": list(st["partner"]), "dom": list(st["dom"]),
                "hist": list(st["hist"]), "forb": st["forb"], "npairs": st["npairs"], "nnonS": st["nnonS"],
                "blocked": list(st["blocked"]), "dec": st["dec"]}

    def run(self):
        st = self.new_state()
        work = [(r, 0) for r in self.trie.roots]
        if self.process(st, work) and self.propagate(st):
            self.dfs(st)
        return self

    def dfs(self, st):
        self.nodes += 1
        if self.nodes > self.cap or (self.nodes & 1023 == 0 and time.process_time() - self.t0 > self.cpu_cap):
            self.capped = True
            return
        bl = st["blocked"]
        if not bl:
            self.leaf(st)
            return
        D = self.trie.D
        node, k = min(bl, key=lambda nk: (D[nk[0]], nk[0]))
        if D[node] > self.maxdepth_reached:
            self.maxdepth_reached = D[node]
        x, y = self.trie.X[node], self.trie.Y[node]
        sing = st["sing"]
        branches = []
        if sing[x] == -1:
            branches = [("S", x), ("N", x)]
        else:
            branches = [("P", x, y), ("F", x, y)]
        for br in branches:
            s2 = self.copy(st)
            if not self.decide(s2, br):
                continue
            s2["dec"] = st["dec"] + [br]
            work = s2["blocked"]
            s2["blocked"] = []
            if self.process(s2, work) and self.propagate(s2):
                self.dfs(s2)
            if self.capped:
                return

    def decide(self, st, br):
        pf = self.pf
        kind = br[0]
        if kind == "S":
            x = br[1]
            if sum(1 for v in st["sing"] if v == 1) + 1 > pf.maxS:
                return False
            st["sing"][x] = 1
            return True
        if kind == "N":
            x = br[1]
            if st["nnonS"] + 1 > pf.maxnonS or not pf.allowed:
                return False
            st["sing"][x] = 0
            st["nnonS"] += 1
            st["dom"][x] = self.init_dom(x)
            return bool(st["dom"][x])
        x, y = br[1], br[2]
        if kind == "F":
            st["forb"] |= edge(x, y)
            return True
        # pair
        if not self.pair_possible(st, x, y):
            return False
        ox, oy = (1 if y < x else 0), (1 if x < y else 0)
        if st["sing"][y] == -1:
            st["sing"][y] = 0
            st["nnonS"] += 1
            st["dom"][y] = self.init_dom(y)
        if (2, oy) not in st["dom"][y]:
            return False
        st["dom"][x] = {(2, ox): frozenset()}
        st["dom"][y] = {(2, oy): frozenset()}
        st["partner"][x], st["partner"][y] = y, x
        st["npairs"] += 1
        return True

    # ---------- leaves ----------
    def leaf(self, st):
        """All pause decisions fixed. Exact pool enumeration + cover for the remaining cards.
        Cards never emitted (undecided) are free: singletons or pool members without visits."""
        from w737lib import Setting
        self.leaves += 1
        sing, partner, hist = st["sing"], st["partner"], st["hist"]
        N, pf = self.N, self.pf
        S = [x for x in range(N) if sing[x] == 1]
        pairs = sorted({(min(x, partner[x]), max(x, partner[x])) for x in range(N) if partner[x] >= 0})
        U = [x for x in range(N) if sing[x] == 0 and partner[x] == -1]
        free = [x for x in range(N) if sing[x] == -1]
        q = pf.A - len(S) - len(pairs)
        if len(self.leaf_sigs) < 100000:
            self.leaf_sigs.append((tuple(S), tuple(pairs)))
        if q < 0 or self.leaf_mode == "sig":
            return
        pools = []
        if U or free:
            sett = Setting.__new__(Setting)
            sett.N = N
            sett.mmax = pf.mmax
            vis = [[] for _ in range(N)]
            for x in U:
                vis[x] = sorted(set((k, y) for (y, k) in hist[x]))
            sett.vis = vis
            sett.T = len(self.st)
            sett.Rt = {m: self.RT[m] for m in range(1, pf.mmax + 1)}
            sett.st = self.st
            if pf.allowed:
                domB = sett.card_level("B", sizes=list(pf.allowed), local_only=True)
                keep = set(U) | set(free)
                for m in domB:
                    for x in list(domB[m]):
                        if x not in keep:
                            del domB[m][x]
                sett._fixpoint(domB, "B")
                pools, pn, pcap = sett.enumerate_pools(domB, cap=self.leafcap)
                if pcap:
                    self.leafcapped += 1
            pools = [p for p in pools if not (len(p) == 2 and self.adj & edge(p[0], p[1]))]
            if pf.mult is None or pf.mult.get(1, 0) > 0:
                pools = pools + [(x,) for x in free]
        target = None
        if pf.mult is not None:
            target = dict(pf.mult)
            target[1] = target.get(1, 0) - len(S)
            target[2] = target.get(2, 0) - len(pairs)
            if any(v < 0 for v in target.values()):
                return
            target = {m: v for m, v in target.items() if v}
        cnt, ccap = cover_count(U + free, pools, q, target, cap=self.leafcap)
        if ccap:
            self.leafcapped += 1
        if cnt:
            self.total += cnt
            if len(self.survivors) < self.keep:
                self.survivors.append({"S": S, "pairs": pairs, "U": U, "free": free, "count": cnt,
                                       "pools": [list(p) for p in pools][:200]})


def cover_count(U, pools, q, target=None, cap=300_000):
    """Number of partitions of U into exactly q listed pools (size multiset = target dict if given)."""
    from functools import lru_cache
    idx = {x: i for i, x in enumerate(sorted(U))}
    full = (1 << len(U)) - 1
    by_low = {}
    for p in set(tuple(sorted(p)) for p in pools):
        if not all(z in idx for z in p):
            continue
        mask = 0
        for z in p:
            mask |= 1 << idx[z]
        low = min(idx[z] for z in p)
        by_low.setdefault(low, []).append((mask, len(p)))
    steps = [0]
    capped = [False]
    sizes_t = tuple(sorted(target.items())) if target is not None else None

    @lru_cache(maxsize=None)
    def f(used, left, tgt):
        steps[0] += 1
        if steps[0] > cap:
            capped[0] = True
            return 0
        if used == full:
            if left != 0:
                return 0
            if tgt is not None and any(v for _, v in tgt):
                return 0
            return 1
        if left <= 0:
            return 0
        low = (~used & full & -(~used & full)).bit_length() - 1
        tot = 0
        for mask, sz in by_low.get(low, []):
            if used & mask:
                continue
            if tgt is not None:
                d = dict(tgt)
                if d.get(sz, 0) <= 0:
                    continue
                d[sz] -= 1
                nt = tuple(sorted(d.items()))
            else:
                nt = None
            tot += f(used | mask, left - 1, nt)
        return tot

    c = f(0, q, sizes_t)
    return c, capped[0]


def encode_pause(B, pools_slots, letter_rows, s0, frame, first_cards):
    """Physical forward encoder (pause law). pools_slots: letter -> sorted slots. Returns full rows incl. c0/frame."""
    out = []
    for m, text in enumerate(letter_rows):
        s = s0
        row = [first_cards[m]]
        prev = None
        if frame == "c3":
            row += [66, 5]
            prev = 5
        for ch in text:
            lst = [B[z] for z in pools_slots[ch] if B[z] != prev]
            if not lst:
                return None
            if len(lst) == 1:
                c = lst[0]
            else:
                s = G * s % P
                c = lst[R(len(lst), s)]
            row.append(c)
            prev = c
        out.append(row)
    return out


def setting_events(rows, B, frame):
    return events(rows, B, frame)
