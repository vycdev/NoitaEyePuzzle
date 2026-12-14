"""W737 primary implementation: scattered (arbitrary) homophone pools in B order, one shared always-advancing cursor
per panel with stride h (select on the first step, discard h-1), previous glyph removed if in the pool.

Card-level necessary conditions (relaxed any-order and B order), per-size matching, savings bound, B-ordered pool
enumeration with exact replay at leaves, and exact-cover counting into exactly A pools.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parent.parent / "W711"))  # repository layout: scripts/work/W711
from w711lib import decks, load_eyes, events, P, G, HALF  # noqa: E402

MMAX = 57


def R(n, s):
    return ((n - 1) * s + HALF) // P


def event_states(s0, h, T):
    """st[t] = state used by payload event t: G^(h t + 1) s0."""
    gh = pow(G, h, P)
    s = G * s0 % P
    out = []
    for _ in range(T):
        out.append(s)
        s = s * gh % P
    return out


def visits_of(evp, nslots):
    """Distinct (t, y) per emitted slot x. y = -1 for no predecessor."""
    vis = [set() for _ in range(nslots)]
    for ev in evp:
        for t, (x, y) in enumerate(ev):
            vis[x].add((t, y))
    return [sorted(v) for v in vis]


class Setting:
    def __init__(self, evp, st, nslots=83, mmax=MMAX):
        self.evp, self.st, self.N = evp, st, nslots
        self.mmax = min(mmax, nslots)
        self.vis = visits_of(evp, nslots)
        # precompute R(m, s_t) for needed m and t
        T = max(len(e) for e in evp)
        self.T = T
        self.Rt = {m: [R(m, st[t]) for t in range(T)] for m in range(1, self.mmax + 1)}

    # ---------- card-level analysis ----------
    def card_info(self, x, m, o, mode):
        """Return None if (x,m,o) is dead by local checks, else dict y->dir (dir +1: y after x in order, -1: before).
        mode 'rel': direction free per visit; 'B': direction from slots."""
        Rm, Rm1 = self.Rt[m], self.Rt[m - 1]
        F = {}
        need_in = []  # visits that require y in pool
        for t, y in self.vis[x]:
            if Rm[t] == o:
                continue
            if y < 0:
                return None
            need_in.append(y)
        Fset = set(need_in)
        if len(Fset) > m - 1:
            return None
        for t, y in self.vis[x]:
            if y not in Fset:
                continue
            r = Rm1[t]
            if mode == "B":
                d = 1 if y < x else 0  # y precedes x in B order
                if o != r + d:
                    return None
                dirn = -1 if y < x else 1
            else:
                if o == r:
                    dirn = 1  # y after x
                elif o == r + 1:
                    dirn = -1
                else:
                    return None
            if F.get(y, dirn) != dirn:
                return None
            F[y] = dirn
        below = sum(1 for d in F.values() if d < 0)
        above = len(F) - below
        if below > o or above > m - 1 - o:
            return None
        if mode == "B":
            if x < o or (self.N - 1 - x) < (m - 1 - o):
                return None
        return F

    def card_level(self, mode, sizes=None, local_only=False):
        """Fixpoint of local checks + forced-member domain support + per-size matching.
        Returns dom[m][x] = {o: F}."""
        N = self.N
        sizes = list(range(2, self.mmax + 1)) if sizes is None else sizes
        dom = {}
        for m in sizes:
            dm = {}
            for x in range(N):
                cand = {}
                if not self.vis[x]:
                    for o in range(m):
                        if mode == "B" and (x < o or (N - 1 - x) < (m - 1 - o)):
                            continue
                        cand[o] = {}
                else:
                    t0, y0 = self.vis[x][0]
                    opts = {self.Rt[m][t0]}
                    if y0 >= 0:
                        opts |= {self.Rt[m - 1][t0], self.Rt[m - 1][t0] + 1}
                    for o in opts:
                        if 0 <= o < m:
                            F = self.card_info(x, m, o, mode)
                            if F is not None:
                                cand[o] = F
                if cand:
                    dm[x] = cand
            dom[m] = dm
        if not local_only:
            self._fixpoint(dom, mode)
        return dom

    def _supported(self, dom_m, x, o, F, mode):
        for y, d in F.items():
            dy = dom_m.get(y)
            if not dy:
                return False
            if d > 0:
                if not any(o2 > o for o2 in dy):
                    return False
            else:
                if not any(o2 < o for o2 in dy):
                    return False
        return True

    def _fixpoint(self, dom, mode):
        changed = True
        while changed:
            changed = False
            for m, dm in dom.items():
                # local support
                inner = True
                while inner:
                    inner = False
                    for x in list(dm):
                        for o in list(dm[x]):
                            if not self._supported(dm, x, o, dm[x][o], mode):
                                del dm[x][o]
                                inner = True
                        if not dm[x]:
                            del dm[x]
                    if len(dm) < m and dm:
                        dm.clear()
                        inner = True
                # matching conditional on each (x,o)
                for x in list(dm):
                    for o in list(dm[x]):
                        if not self._cond_matching(dm, m, x, o, dm[x][o]):
                            del dm[x][o]
                            changed = True
                    if not dm[x]:
                        del dm[x]
                if dm and len(dm) < m:
                    dm.clear()
                    changed = True

    @staticmethod
    def _max_matching(left, adj):
        """left: list of left ids; adj: id -> iterable of right ids. Returns matching size."""
        match_r = {}

        def aug(u, seen):
            for v in adj[u]:
                if v in seen:
                    continue
                seen.add(v)
                if v not in match_r or aug(match_r[v], seen):
                    match_r[v] = u
                    return True
            return False

        cnt = 0
        for u in left:
            if aug(u, set()):
                cnt += 1
        return cnt

    def _cond_matching(self, dm, m, x, o, F):
        rest = [r for r in range(m) if r != o]
        # allowed ordinals per other card
        allowed = {}
        for z, dz in dm.items():
            if z == x:
                continue
            ords = [r for r in dz if r != o]
            if z in F:
                ords = [r for r in ords if (r > o if F[z] > 0 else r < o)]
                if not ords:
                    return False
            if ords:
                allowed[z] = ords
        # (1) forced members can be matched simultaneously
        Fl = list(F)
        if any(z not in allowed for z in Fl):
            return False
        if self._max_matching(Fl, allowed) < len(Fl):
            return False
        # (2) all remaining ordinals can be matched to distinct cards
        adj_r = {r: [] for r in rest}
        for z, ords in allowed.items():
            for r in ords:
                adj_r[r].append(z)
        if self._max_matching(rest, adj_r) < len(rest):
            return False
        return True

    # ---------- bounds ----------
    @staticmethod
    def live_sizes(dom):
        ls = {}
        for m, dm in dom.items():
            for x in dm:
                ls.setdefault(x, []).append(m)
        return ls

    def savings_bound(self, dom):
        ls = self.live_sizes(dom)
        return sum(1 - 1 / max(v) for v in ls.values()), len(ls)

    # ---------- exact replay ----------
    def pool_ok(self, pool):
        """pool: sorted list of slots (B order). Exact replay of every visit of every member."""
        ps = set(pool)
        m = len(pool)
        rank = {x: i for i, x in enumerate(pool)}
        for x in pool:
            for t, y in self.vis[x]:
                if y in ps:
                    n = m - 1
                    idx = rank[x] - (1 if rank[y] < rank[x] else 0)
                else:
                    n = m
                    idx = rank[x]
                if idx != self.Rt[n][t]:
                    return False
        return True

    # ---------- B-ordered pool enumeration ----------
    def _partial_ok(self, chosen, rank, m, frontier):
        """Exact check of every visit of chosen members whose predecessor is decided (chosen, absent, or < frontier)."""
        Rm, Rm1 = self.Rt[m], self.Rt[m - 1]
        for z in chosen:
            rz = rank[z]
            for t, y in self.vis[z]:
                if y in rank:
                    if rz != Rm1[t] + (1 if y < z else 0):
                        return False
                elif y < frontier:  # includes y = -1
                    if rz != Rm[t]:
                        return False
        return True

    def enumerate_pools(self, domB, cap=2_000_000):
        """All B-ordered pools of size m>=2 consistent with every visit (exact). Returns (pools, nodes, capped)."""
        pools = []
        nodes = 0
        capped = False
        N = self.N
        for m in sorted(domB):
            dm = domB[m]
            if len(dm) < m:
                continue
            cands = sorted(dm)
            # latest feasible slot per rank along an increasing chain
            latest = [None] * m
            nxt = N
            for j in range(m - 1, -1, -1):
                best = None
                for x in cands:
                    if x < nxt and j in dm[x]:
                        best = x
                if best is None:
                    break
                latest[j] = best
                nxt = best
            if latest[0] is None:
                continue
            chosen = []
            rank = {}

            def dfs(j, last, required):
                nonlocal nodes, capped
                if capped:
                    return
                nodes += 1
                if nodes > cap:
                    capped = True
                    return
                if j == m:
                    if not required and self._partial_ok(chosen, rank, m, N) and self.pool_ok(chosen):
                        pools.append(tuple(chosen))
                    return
                lo_req = min(required) if required else None
                for x in cands:
                    if x <= last:
                        continue
                    if x > latest[j]:
                        break
                    if lo_req is not None and x > lo_req:
                        break
                    if j not in dm[x]:
                        continue
                    F = dm[x][j]
                    ok = True
                    newreq = set(required)
                    newreq.discard(x)
                    for y, d in F.items():
                        if y < x:
                            if y not in rank:
                                ok = False
                                break
                        else:
                            newreq.add(y)
                    if not ok or len(newreq) > m - 1 - j:
                        continue
                    chosen.append(x)
                    rank[x] = j
                    if self._partial_ok(chosen, rank, m, x):
                        dfs(j + 1, x, newreq)
                    chosen.pop()
                    del rank[x]

            dfs(0, -1, set())
            if capped:
                break
        return pools, nodes, capped


def count_covers(pools, A, N=83, cap=50_000_000):
    """Number of partitions of N slots into exactly A pools using listed nonsingleton pools (+ singletons).
    Returns (count, capped)."""
    need = N - A  # total savings
    if need < 0:
        return 0, False
    pools = [tuple(sorted(p)) for p in set(pools)]
    by_min = {}
    for p in pools:
        by_min.setdefault(p[0], []).append(p)
    steps = [0]
    capped = [False]

    from functools import lru_cache

    @lru_cache(maxsize=None)
    def f(start, used, rem):
        steps[0] += 1
        if steps[0] > cap:
            capped[0] = True
            return 0
        if rem == 0:
            return 1
        tot = 0
        for a in range(start, N):
            if used >> a & 1:
                continue
            for p in by_min.get(a, []):
                mask = 0
                okp = True
                for z in p:
                    if used >> z & 1:
                        okp = False
                        break
                    mask |= 1 << z
                if not okp or len(p) - 1 > rem:
                    continue
                tot += f(a + 1, used | mask, rem - (len(p) - 1))
        return tot

    c = f(0, 0, need)
    return c, capped[0]


def encode(B, pools_slots, text_rows, s0, h, frame, letter_of_pool):
    """Forward encoder. pools_slots: dict letter -> sorted list of slots. Returns rows of cards (c0 omitted:
    returned rows start at the first payload position; c3 frame prepends 66,5)."""
    st_cache = event_states(s0, h, max(len(r) for r in text_rows) + 1)
    out = []
    for text in text_rows:
        prev = None if frame == "c1" else 5
        row = [] if frame == "c1" else [66, 5]
        for t, ch in enumerate(text):
            pool = [B[z] for z in pools_slots[ch]]
            lst = [c for c in pool if c != prev]
            if not lst:
                return None
            c = lst[R(len(lst), st_cache[t])]
            row.append(c)
            prev = c
        out.append(row)
    return out
