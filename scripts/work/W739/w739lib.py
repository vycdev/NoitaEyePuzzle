"""W739 primary implementation (I1): excerpt consistency under W715's word-restart machine with a
SCATTERED alphabet X (any injective map symbols -> Z_M) and any word key k[0..W].

Equation per body symbol x at word clock j (state path fixed by the supplied excerpt):
    X(x) + k[j] = a  (mod M),  a = (index of glyph in L_prev) - R(M) from u      (W715 traces)
Vertices: symbols 0..A-1 and negated key digits N_j = -k[j] (vertex A+j); edge val(x) - val(N_j) = a.
Consistent iff no cycle contradiction, no two symbols equal inside a component, and component symbol
sets can be translated to be pairwise disjoint.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W715"))  # repository layout
sys.path.insert(0, str(Path(__file__).resolve().parent))
import w715lib as L  # noqa: E402

M82 = 82
WCAP = 32


class Cap(Exception):
    pass


def rot(m, d, M, FULL):
    d %= M
    if d == 0:
        return m
    return ((m << d) | (m >> (M - d))) & FULL


def table(cell, body, prev0, W=WCAP, n=64):
    """T[q][j] = (a, letter_ok) for word start q < n, j <= W, q + j < n (W715 traces on body[:n])."""
    return L.traces(cell, body[:n], prev0, W)


class UF:
    """union-find with offsets mod M and per-root symbol-value masks."""
    __slots__ = ("A", "M", "FULL", "par", "off", "mask", "touched")

    def __init__(self, A, W, M):
        self.A = A; self.M = M; self.FULL = (1 << M) - 1
        V = A + W + 1
        self.par = list(range(V)); self.off = [0] * V
        self.mask = [1] * A + [0] * (W + 1)
        self.touched = set()

    def find(self, v):
        par = self.par
        if par[v] == v:
            return v, 0
        path = []
        while par[v] != v:
            path.append(v); v = par[v]
        root = v; acc = 0; off = self.off; M = self.M
        for w in reversed(path):
            acc = (acc + off[w]) % M
            off[w] = acc; par[w] = root
        return root, off[path[0]]

    def add(self, x, kv, a):
        """edge val(x) - val(kv) = a. returns 0 ok, 1 cycle contradiction, 2 collision."""
        self.touched.add(x)
        rx, ox = self.find(x); rn, on = self.find(kv)
        M = self.M
        if rx == rn:
            return 0 if (ox - on - a) % M == 0 else 1
        delta = (a - ox + on) % M          # val(rx) - val(rn)
        sh = rot(self.mask[rx], delta, M, self.FULL)
        if sh & self.mask[rn]:
            return 2
        self.par[rx] = rn; self.off[rx] = delta
        self.mask[rn] |= sh; self.mask[rx] = 0
        return 0

    def comp_masks(self):
        roots = {}
        for x in self.touched:
            r, _ = self.find(x)
            roots[r] = self.mask[r]
        return roots


def translate_ok(masks, M, cap, counter):
    """can the component masks be rotated to be pairwise disjoint (first, largest, fixed)?"""
    ms = sorted(masks, key=lambda m: -bin(m).count("1"))
    if len(ms) <= 1:
        return True, [0] * len(ms), ms
    FULL = (1 << M) - 1
    shifts = [0] * len(ms)

    def rec(i, used):
        if i == len(ms):
            return True
        for t in range(M):
            counter[0] += 1
            if counter[0] > cap:
                raise Cap()
            m = rot(ms[i], t, M, FULL)
            if m & used == 0:
                shifts[i] = t
                if rec(i + 1, used | m):
                    return True
        return False

    ok = rec(1, ms[0])
    return ok, shifts, ms


def equations(txt, st, n, T, A, W=WCAP):
    """symbol equations for excerpt txt[st:st+n] against table T.
    returns (eqs list of (x, j, a), fail_t or None, reason)."""
    sp = A - 1
    eqs = []; q = 0
    for t in range(n):
        x = txt[st + t]
        j = t - q
        if x == sp:
            if j == 0:
                return eqs, t, "empty"
            a = T[q][j][0]
            eqs.append((x, j, a)); q = t + 1
        else:
            if j >= W:
                return eqs, t, "wordcap"
            a, ok = T[q][j]
            if not ok:
                return eqs, t, "zero"
            eqs.append((x, j, a))
    return eqs, None, ""


def first_fail(txt, st, n, T, A, M=M82, W=WCAP):
    """I1 local: index of the first failing symbol (n if none) under cycle/collision/word rules, the
    reason, and the UF (for translation)."""
    sp = A - 1
    uf = UF(A, W, M)
    q = 0
    for t in range(n):
        x = txt[st + t]
        j = t - q
        if x == sp:
            if j == 0:
                return t, "empty", uf
            a = T[q][j][0]; q = t + 1
        else:
            if j >= W:
                return t, "wordcap", uf
            a, ok = T[q][j]
            if not ok:
                return t, "zero", uf
        r = uf.add(x, A + j, a)
        if r:
            return t, ("cycle" if r == 1 else "collide"), uf
    return n, "", uf


def system_ok(eq_lists, A, M=M82, W=WCAP, cap=2_000_000, counter=None):
    """I1 joint decision for several equation lists sharing X and k. returns (ok, reason, uf, shifts)."""
    uf = UF(A, W, M)
    for eqs in eq_lists:
        for (x, j, a) in eqs:
            r = uf.add(x, A + j, a)
            if r:
                return False, ("cycle" if r == 1 else "collide"), uf, None
    counter = counter if counter is not None else [0]
    roots = uf.comp_masks()
    ok, shifts, ms = translate_ok(list(roots.values()), M, cap, counter)
    return ok, ("" if ok else "translate"), uf, (roots, shifts, ms)


def assignment(uf, roots, shifts, ms, A, W, M=M82):
    """read off one explicit (X, k) from a consistent UF: component root values from the translation
    search, X(x) = val(x), k[j] = -val(N_j); unseen symbols get unused values, unused key digits 0."""
    # map each root to its shift (the translation applied to its mask = value of root)
    order = sorted(roots.items(), key=lambda kv: -bin(kv[1]).count("1"))
    # translate_ok sorted masks the same way (stable on equal counts); rebuild by matching masks in order
    rootval = {}
    used_idx = set()
    for r, m in order:
        for i, mm in enumerate(ms):
            if i not in used_idx and mm == m:
                rootval[r] = shifts[i]; used_idx.add(i); break
    X = [None] * A; k = [0] * (W + 1)
    V = A + W + 1
    for v in range(V):
        r, o = uf.find(v)
        if r in rootval:
            val = (rootval[r] + o) % M
        elif v >= A:
            # key vertex in a component without symbols (or untouched): any value; use its own offset
            val = o % M
        else:
            continue
        if v < A:
            if v in uf.touched:
                X[v] = val
        else:
            # key vertex: only meaningful if its component has an edge
            k[v - A] = (-val) % M
    usedv = set(x for x in X if x is not None)
    assert len(usedv) == sum(1 for x in X if x is not None), "assignment not injective"
    free = [v for v in range(M) if v not in usedv]
    for i in range(A):
        if X[i] is None:
            X[i] = free.pop(0)
    return X, k
