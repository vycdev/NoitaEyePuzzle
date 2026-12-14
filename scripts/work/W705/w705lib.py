"""W705 library: seeded column tapes, exact per-excerpt feasibility over a prefix trie, joins.

Cipher law: each letter owns a column c (injective). Column tape c = rows[0][c], rows[1][c], ...
Row 0 = deck B; rows k>=1 are further Park-Miller shuffles (fresh copy of B, or chain of the previous row).
Emit letter x: next entry of x's tape, discarding entries equal to the preceding wire glyph (<=256 skips).
Cursors reset per panel. Nothing fitted.
"""
import numpy as np

P = 2147483647
AM = 16807
S0 = 234899046
HALF = P // 2
N = 83
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]
NROWS = 200
MAXSKIP = 256


class Stream:
    def __init__(self, s):
        self.s = s

    def draw(self, i):
        self.s = (AM * self.s) % P
        return (i * self.s + HALF) // P


def shuffle(arr, st, low=1, stop_after=None):
    """descending i = len-1 .. low, swap i with R(i+1). low=0 gives the extra no-op draw."""
    k = 0
    for i in range(len(arr) - 1, low - 1, -1):
        if stop_after is not None and k >= stop_after:
            break
        j = st.draw(i)
        arr[i], arr[j] = arr[j], arr[i]
        k += 1
    return arr


def base_deck(name):
    st = Stream(S0)
    deck = list(range(N))
    shuffle(deck, st, stop_after=9 if name == "D9" else None)
    assert deck[74:] == C0
    return deck, st.s


STARTS = [("D9", "stop"), ("D", "stop"), ("D", "single")]
ROWMODES = ["fresh", "chain"]
DRAWS = [82, 83]


def stream_start(bname, stop):
    deck, s = base_deck(bname)
    if stop == "single":
        st = Stream(s)
        st.draw(0)  # singleton draw, swap 0 with 0
        s = st.s
    return s


def make_rows(B, s_start, rowmode, ndraws, nrows=NROWS):
    st = Stream(s_start)
    rows = [list(B)]
    prev = list(B)
    low = 1 if ndraws == 82 else 0
    for _ in range(nrows - 1):
        src = list(B) if rowmode == "fresh" else list(prev)
        r = shuffle(src, st, low=low)
        rows.append(r)
        prev = r
    return np.array(rows, dtype=np.int16)  # T[k, c]


def settings():
    out = []
    for (b, stop) in STARTS:
        for rm in ROWMODES:
            for nd in DRAWS:
                out.append({"B": b, "stop": stop, "rows": rm, "draws": nd})
    return out


def sname(s):
    return f'{s["B"]}@{s["stop"]}/{s["rows"]}/{s["draws"]}'


# ------------------------------------------------------------------ book / trie
def clean(path, letters):
    txt = open(path, encoding="utf-8", errors="ignore").read().upper()
    out = []
    sp = True
    for ch in txt:
        if ch in letters:
            out.append(ch)
            sp = False
        elif not sp:
            out.append(" ")
            sp = True
    return "".join(out)


class Trie:
    """Sorted windows of length Lmax; per level t (prefix length t+1) node starts in sorted order."""

    def __init__(self, W, offsets, Lmax, levels_pre=None):
        # W: (n, Lmax) uint8 letter codes; offsets: (n,) original offsets
        n = W.shape[0]
        order = np.lexsort(W.T[::-1])
        self.W = W[order]
        self.off = offsets[order]
        self.n = n
        self.Lmax = Lmax
        eq = self.W[1:] == self.W[:-1]
        lcp = np.where(eq.all(1), Lmax, eq.argmin(1))
        self.lcp = np.concatenate([[-1], lcp]).astype(np.int32)  # lcp[i] between i-1 and i
        self.cache = {}

    def _get(self, t):
        if t in self.cache:
            return self.cache[t]
        st = np.flatnonzero(self.lcp < t + 1).astype(np.int64)
        en = np.append(st[1:], self.n)
        if t < 16:
            self.cache[t] = (st, en)
        return st, en

    def starts(self, t):
        return self._get(t)[0]

    def ends(self, t):
        return self._get(t)[1]


def windows(codes, Lmax):
    n = len(codes) - Lmax + 1
    idx = np.arange(n)[:, None] + np.arange(Lmax)[None, :]
    return codes[idx].astype(np.uint8), np.arange(n)


def first_candidates(T, g, prev):
    """columns whose first emission (cursor 0, skipping prev) equals g -> list of (col, new cursor)"""
    K, ncol = T.shape
    out = []
    for c in range(ncol):
        k = 0
        sk = 0
        while prev is not None and T[k, c] == prev:
            k += 1
            sk += 1
            if k >= K or sk > MAXSKIP:
                k = None
                break
        if k is None:
            continue
        if T[k, c] == g:
            out.append((c, k + 1))
    return out


def run_panel(T, wire, start, prev0, trie, A, Lmax, checkpoints, track_depth=False):
    """Exact feasibility of every window over the trie.
    Returns dict: maxdepth, saved rows at checkpoint lengths {L: (starts, ends, col)}, unknown count,
    and optionally per-sorted-position depth array."""
    ncol = T.shape[1]
    K = T.shape[0]
    saved = {}
    unknown = 0
    depth_sorted = np.zeros(trie.n, dtype=np.int16) if track_depth else None
    # level 0 rows: each level-0 node
    t = 0
    nodes = np.arange(len(trie.starts(0)))
    col = np.full((len(nodes), A), -1, dtype=np.int16)
    cur = np.zeros((len(nodes), A), dtype=np.int16)
    maxdepth = 0
    while True:
        g = int(wire[start + t])
        prev = prev0 if t == 0 else int(wire[start + t - 1])
        st_t = trie.starts(t)
        letters = trie.W[st_t[nodes], t].astype(np.int64)
        R = len(nodes)
        ri = np.arange(R)
        c_now = col[ri, letters]
        assigned = c_now >= 0
        keep_rows = []
        # assigned rows
        ia = np.flatnonzero(assigned)
        if len(ia):
            c = c_now[ia].astype(np.int64)
            k = cur[ia, letters[ia]].astype(np.int64)
            ok = np.ones(len(ia), dtype=bool)
            if prev is not None:
                sk = np.zeros(len(ia), dtype=np.int64)
                while True:
                    inb = k < K
                    m = np.zeros(len(ia), dtype=bool)
                    m[inb] = T[k[inb], c[inb]] == prev
                    if not m.any():
                        break
                    k[m] += 1
                    sk[m] += 1
                    bad = sk > MAXSKIP
                    if bad.any():
                        ok &= ~bad
                        k[bad] = K
            inb = k < K
            unknown += int((~inb & ok).sum())
            ok &= inb
            ok2 = np.zeros(len(ia), dtype=bool)
            ok2[ok] = T[k[ok], c[ok]] == g
            sel = ia[ok2]
            cur[sel, letters[sel]] = (k[ok2] + 1).astype(np.int16)
            keep_rows.append((sel, None))
        # unassigned rows: branch on first-emission candidates
        iu = np.flatnonzero(~assigned)
        new_parts = []
        if len(iu):
            cands = first_candidates(T, g, prev)
            for (cc, kk) in cands:
                used = (col[iu] == cc).any(1)
                sel = iu[~used]
                if len(sel) == 0:
                    continue
                ncol_ = col[sel].copy()
                ncur = cur[sel].copy()
                ncol_[np.arange(len(sel)), letters[sel]] = cc
                ncur[np.arange(len(sel)), letters[sel]] = kk
                new_parts.append((sel, ncol_, ncur))
        # assemble survivors
        sel_a = keep_rows[0][0] if keep_rows else np.zeros(0, dtype=np.int64)
        all_nodes = [nodes[sel_a]]
        all_col = [col[sel_a]]
        all_cur = [cur[sel_a]]
        for (sel, ncol_, ncur) in new_parts:
            all_nodes.append(nodes[sel])
            all_col.append(ncol_)
            all_cur.append(ncur)
        nodes = np.concatenate(all_nodes)
        col = np.concatenate(all_col)
        cur = np.concatenate(all_cur)
        if len(nodes) == 0:
            break
        L = t + 1
        maxdepth = L
        if track_depth:
            s_ = st_t[nodes]
            e_ = trie.ends(t)[nodes]
            mark = np.zeros(trie.n + 1, dtype=np.int64)
            np.add.at(mark, s_, 1)
            np.add.at(mark, e_, -1)
            alive = np.cumsum(mark[:-1]) > 0
            depth_sorted[alive] = L
        if L in checkpoints:
            saved[L] = (st_t[nodes].copy(), trie.ends(t)[nodes].copy(), col.copy())
        if L >= Lmax:
            break
        # expand to children at level t+1
        st_n = trie.starts(t + 1)
        s_ = st_t[nodes]
        e_ = trie.ends(t)[nodes]
        lo = np.searchsorted(st_n, s_)
        hi = np.searchsorted(st_n, e_)
        cnt = hi - lo
        rep = np.repeat(np.arange(len(nodes)), cnt)
        base = np.repeat(lo - np.concatenate([[0], np.cumsum(cnt)[:-1]]), cnt)
        nodes = base + np.arange(len(rep))
        col = col[rep]
        cur = cur[rep]
        t += 1
    return {"maxdepth": maxdepth, "saved": saved, "unknown": unknown, "depth_sorted": depth_sorted}


def offsets_of(trie, s, e):
    return trie.off[s:e]


def join(saved1, saved4, L1, L4, trie, cap=2_000_000):
    """Joint feasibility at identical offsets: returns (number of distinct offset pairs, pairs list (capped 50),
    row-pair checks, capped flag)."""
    if L1 not in saved1 or L4 not in saved4:
        return 0, [], 0, False
    s1, e1, c1 = saved1[L1]
    s4, e4, c4 = saved4[L4]
    checks = len(s1) * len(s4)
    if checks > cap:
        return None, [], checks, True
    good = set()
    for i in range(len(s1)):
        for j in range(len(s4)):
            a, b = c1[i], c4[j]
            both = (a >= 0) & (b >= 0)
            if (a[both] != b[both]).any():
                continue
            u = np.where(a >= 0, a, b)
            u = u[u >= 0]
            if len(np.unique(u)) != len(u):
                continue
            good.add((int(s1[i]), int(e1[i]), int(s4[j]), int(e4[j])))
    pairs = []
    npairs = 0
    join.last_good = good
    for (a0, a1, b0, b1) in good:
        npairs += (a1 - a0) * (b1 - b0)
        for o1 in trie.off[a0:a1][:5]:
            for o4 in trie.off[b0:b1][:5]:
                if len(pairs) < 50:
                    pairs.append((int(o1), int(o4)))
    return npairs, pairs, checks, False


# ------------------------------------------------------------------ forward encoder (used by checks)
def encode(T, text, colmap, prev0):
    """text: list of letter codes; colmap: dict letter->column. returns wire list or None"""
    K = T.shape[0]
    cur = {}
    out = []
    prev = prev0
    for x in text:
        c = colmap[x]
        k = cur.get(x, 0)
        sk = 0
        while prev is not None and k < K and T[k, c] == prev:
            k += 1
            sk += 1
            if sk > MAXSKIP:
                return None
        if k >= K:
            return None
        v = int(T[k, c])
        out.append(v)
        cur[x] = k + 1
        prev = v
    return out
