"""W692 independent implementation (written separately from w692_main.py).

Generator by Schrage's method with remainder-comparison rounding; shuffles recorded as swap
lists and applied physically; letter tapes held as physical queues (collections.deque);
forward encoder and an unmerged depth-first decoder that rotates queues and undoes moves.
"""
from collections import deque

M = 2147483647
G = 16807
Q, R = M // G, M % G  # 127773, 2836
THRESH = M - M // 2   # rem >= THRESH  <=> rounding goes up


def pm_next(s):
    s = G * (s % Q) - R * (s // Q)
    return s + M if s <= 0 else s


def swap_list(state, n=83, count=None):
    """descending swaps for i = n-1 .. 1, j = round(i*s/M) by remainder comparison"""
    sw = []
    i = n - 1
    while i >= 1 and (count is None or len(sw) < count):
        state = pm_next(state)
        q, rem = divmod(i * state, M)
        j = q + (1 if rem >= THRESH else 0)
        sw.append((i, j))
        i -= 1
    return sw, state


def apply_swaps(arr, sw):
    a = list(arr)
    for i, j in sw:
        t = a[i]
        a[i] = a[j]
        a[j] = t
    return a


def build_rows(base, material, nrows=83):
    s = 234899046
    if base == "D9":
        sw, s = swap_list(s, count=9)
    else:
        sw, s = swap_list(s)
    deck = apply_swaps(range(83), sw)
    rows = []
    last = deck
    for _ in range(nrows):
        sw, s = swap_list(s)
        if material == "I":
            r = apply_swaps(range(83), sw)
        elif material == "K":
            r = apply_swaps(deck, sw)
        else:  # KC
            r = apply_swaps(last, sw)
            last = r
        rows.append(r)
    return deck, rows, s


def build_queues(rows, construction, end, A):
    qs = []
    for a in range(A):
        if construction == "row":
            seq = rows[a]
        else:
            seq = [row[a] for row in rows]
        if end == "back":
            seq = list(reversed(seq))
        qs.append(deque(seq))
    return qs


def emit(q, prev):
    """pop cards to the back until one differs from prev; returns (card, moves) or (None, moves)"""
    L = len(q)
    moves = 0
    while moves < L:
        c = q[0]
        q.rotate(-1)
        moves += 1
        if c != prev:
            return c, moves
    q.rotate(moves)  # restore
    return None, 0


def encode(queues_proto, word, prev):
    qs = [deque(q) for q in queues_proto]
    out = []
    for x in word:
        c, m = emit(qs[x], prev)
        if c is None:
            return None
        out.append(c)
        prev = c
    return out


def dfs_decode(queues_proto, wire, prev, node_cap=3_000_000):
    """Unmerged depth-first enumeration. Returns (max legal depth, complete paths, capped, first paths)."""
    qs = [deque(q) for q in queues_proto]
    A = len(qs)
    n = len(wire)
    best = [0]
    complete = [0]
    nodes = [0]
    capped = [False]
    sample = []
    path = []

    def rec(t, pv):
        if capped[0]:
            return
        if t > best[0]:
            best[0] = t
        if t == n:
            complete[0] += 1
            if len(sample) < 4:
                sample.append(list(path))
            return
        c = wire[t]
        for a in range(A):
            nodes[0] += 1
            if nodes[0] > node_cap:
                capped[0] = True
                return
            q = qs[a]
            # look without moving first
            L = len(q)
            k = 0
            while k < L and q[k] == pv:
                k += 1
            if k == L or q[k] != c:
                continue
            q.rotate(-(k + 1))
            path.append(a)
            rec(t + 1, c)
            path.pop()
            q.rotate(k + 1)

    import sys
    sys.setrecursionlimit(20000)
    rec(0, prev)
    return best[0], complete[0], capped[0], sample


def count_memo(queues_proto, wire, prev):
    """Top-down path count with memo on (depth, rotation offsets); physical deques rotated and restored."""
    qs = [deque(q) for q in queues_proto]
    A = len(qs)
    n = len(wire)
    off = [0] * A
    memo = {}
    import sys
    sys.setrecursionlimit(20000)

    def rec(t, pv):
        if t == n:
            return 1
        key = (t, tuple(off))
        if key in memo:
            return memo[key]
        total = 0
        c = wire[t]
        for a in range(A):
            q = qs[a]
            L = len(q)
            k = 0
            while k < L and q[k] == pv:
                k += 1
            if k == L or q[k] != c:
                continue
            q.rotate(-(k + 1))
            off[a] = (off[a] + k + 1) % L
            total += rec(t + 1, c)
            q.rotate(k + 1)
            off[a] = (off[a] - k - 1) % L
        memo[key] = total
        return total

    return rec(0, prev)
