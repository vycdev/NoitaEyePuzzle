"""W705 part B: crib-free decision. Can a panel be explained by the column-tape law with <= m open columns?
main: numpy cursor-matrix DP with exact merging. indep: pure-Python sets of sorted (col,cursor) pairs."""
import numpy as np

CAP_STATES = 2_000_000
MAXSKIP = 256


def decide_main(T, wire, start, prev0, m=37, cap=CAP_STATES):
    """returns dict(feasible, death (relative position where all states die, or None), peak, capped, minopen)"""
    K, ncol = T.shape
    cols = np.arange(ncol)
    C = np.zeros((1, ncol), dtype=np.int16)
    peak = 1
    for t in range(start, len(wire)):
        g = wire[t]
        p = prev0 if t == start else wire[t - 1]
        kp = C.astype(np.int64)
        if p is not None:
            for _ in range(MAXSKIP + 1):
                inb = kp < K
                m_ = np.zeros(kp.shape, dtype=bool)
                m_[inb] = T[kp[inb], np.broadcast_to(cols, kp.shape)[inb]] == p
                if not m_.any():
                    break
                kp[m_] += 1
        inb = kp < K
        E = np.full(kp.shape, -1, dtype=np.int64)
        E[inb] = T[kp[inb], np.broadcast_to(cols, kp.shape)[inb]]
        si, ci = np.nonzero(E == g)
        if len(si) == 0:
            return {"feasible": False, "death": t - start, "peak": peak, "capped": False, "minopen": None}
        NC = C[si].copy()
        NC[np.arange(len(si)), ci] = (kp[si, ci] + 1).astype(np.int16)
        nopen = (NC > 0).sum(1)
        NC = NC[nopen <= m]
        if len(NC) == 0:
            return {"feasible": False, "death": t - start, "peak": peak, "capped": False, "minopen": None}
        NC = np.unique(NC, axis=0)
        if len(NC) > cap:
            return {"feasible": None, "death": None, "peak": len(NC), "capped": True, "minopen": None}
        C = NC
        peak = max(peak, len(C))
    return {"feasible": True, "death": None, "peak": peak, "capped": False,
            "minopen": int((C > 0).sum(1).min()), "final_states": len(C)}


def decide_indep(cols_lists, wire, start, prev0, m=37):
    """cols_lists: list of 83 column tapes (python lists). states: frozenset of sorted tuples."""
    first = []
    states = {()}
    for t in range(start, len(wire)):
        g = wire[t]
        p = prev0 if t == start else wire[t - 1]
        new = set()
        opening = []
        for c in range(len(cols_lists)):
            tape = cols_lists[c]
            kk = 0
            while p is not None and kk < len(tape) and tape[kk] == p:
                kk += 1
            if kk < len(tape) and tape[kk] == g:
                opening.append((c, kk))
        for st in states:
            d = dict(st)
            # advance an open column
            for c, k in st:
                tape = cols_lists[c]
                kk = k
                while p is not None and kk < len(tape) and tape[kk] == p:
                    kk += 1
                if kk < len(tape) and tape[kk] == g:
                    d2 = dict(d)
                    d2[c] = kk + 1
                    new.add(tuple(sorted(d2.items())))
            # open a new column
            if len(st) < m:
                for c, kk in opening:
                    if c in d:
                        continue
                    d2 = dict(d)
                    d2[c] = kk + 1
                    new.add(tuple(sorted(d2.items())))
        if not new:
            return {"feasible": False, "death": t - start}
        states = new
    return {"feasible": True, "death": None, "nstates": len(states),
            "minopen": min(len(s) for s in states)}


def witness_dfs(T, wire, start, prev0, m=37, node_cap=2_000_000):
    """exact DFS with failure memo: returns (status, walk) where walk lists the column used at each position.
    status True = complete walk with <= m open columns found, False = proved none, None = node cap."""
    import sys
    K, ncol = T.shape
    n = len(wire) - start
    cur = [0] * ncol
    failed = set()
    nodes = [0]
    walk = []
    sys.setrecursionlimit(10000)

    def nxt(c, p):
        k = cur[c]
        while p is not None and k < K and T[k, c] == p:
            k += 1
        return k

    def rec(i, nopen):
        if i == n:
            return True
        key = (i, bytes(cur))
        if key in failed:
            return False
        nodes[0] += 1
        if nodes[0] > node_cap:
            raise OverflowError
        t = start + i
        g = wire[t]
        p = prev0 if i == 0 else wire[t - 1]
        opts = []
        for c in range(ncol):
            k = nxt(c, p)
            if k < K and T[k, c] == g:
                if cur[c] > 0:
                    opts.append((0, c, k))
                elif nopen < m:
                    opts.append((1, c, k))
        opts.sort()
        for (isnew, c, k) in opts:
            old = cur[c]
            cur[c] = k + 1
            walk.append(c)
            if rec(i + 1, nopen + isnew):
                return True
            walk.pop()
            cur[c] = old
        failed.add(key)
        return False
    try:
        ok = rec(0, 0)
    except OverflowError:
        return None, None, nodes[0]
    return ok, (list(walk) if ok else None), nodes[0]


def decide_main_states(T, wire, start, prev0, upto, m=37):
    """DP over the first `upto` positions; returns final state matrix (for plant prefix checks)."""
    K, ncol = T.shape
    cols = np.arange(ncol)
    C = np.zeros((1, ncol), dtype=np.int16)
    for t in range(start, start + upto):
        g = wire[t]
        p = prev0 if t == start else wire[t - 1]
        kp = C.astype(np.int64)
        if p is not None:
            while True:
                m_ = T[np.minimum(kp, K - 1), np.broadcast_to(cols, kp.shape)] == p
                m_ &= kp < K
                if not m_.any():
                    break
                kp[m_] += 1
        E = T[np.minimum(kp, K - 1), np.broadcast_to(cols, kp.shape)].astype(np.int64)
        E[kp >= K] = -1
        si, ci = np.nonzero(E == g)
        NC = C[si].copy()
        NC[np.arange(len(si)), ci] = (kp[si, ci] + 1).astype(np.int16)
        NC = NC[(NC > 0).sum(1) <= m]
        if len(NC) == 0:
            return NC
        C = np.unique(NC, axis=0)
    return C
