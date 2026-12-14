"""W692 main implementation: seeded letter tapes, forward rule, merged-cursor decoder.

Key material: posted Park-Miller rounding shuffle from S = 234899046 (D9 / D), then 83
further shuffles from the continuing stream. Nothing is fitted.
"""
P = 2147483647
A_MULT = 16807
S0 = 234899046
HALF = P // 2
N = 83
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]


class Stream:
    def __init__(self, s):
        self.s = s
        self.draws = 0

    def draw(self, i):
        """advance, then R(i+1) = floor((i*s + floor(p/2))/p)"""
        self.s = (A_MULT * self.s) % P
        self.draws += 1
        return (i * self.s + HALF) // P


def shuffle_inplace(arr, st, stop_after=None):
    """descending loop i = 82..1, swap i with R(i+1); optional stop after k swaps"""
    k = 0
    for i in range(len(arr) - 1, 0, -1):
        if stop_after is not None and k >= stop_after:
            break
        j = st.draw(i)
        arr[i], arr[j] = arr[j], arr[i]
        k += 1
    return arr


def base_deck(name):
    st = Stream(S0)
    deck = list(range(N))
    if name == "D9":
        shuffle_inplace(deck, st, stop_after=9)
    elif name == "D":
        shuffle_inplace(deck, st)
    else:
        raise ValueError(name)
    assert deck[74:] == C0, (name, deck[74:])
    return deck, st


def rows_for(base, material, nrows=N):
    deck, st = base_deck(base)
    rows = []
    prev = list(deck)
    for _ in range(nrows):
        if material == "I":
            r = shuffle_inplace(list(range(N)), st)
        elif material == "K":
            r = shuffle_inplace(list(deck), st)
        elif material == "KC":
            r = shuffle_inplace(list(prev), st)
            prev = r
        else:
            raise ValueError(material)
        rows.append(r)
    return deck, rows, st


def tapes_for(rows, construction, end, A):
    if construction == "row":
        tapes = [list(rows[a]) for a in range(A)]
    elif construction == "col":
        tapes = [[rows[r][a] for r in range(len(rows))] for a in range(A)]
    else:
        raise ValueError(construction)
    if end == "back":
        tapes = [t[::-1] for t in tapes]
    return tapes


def next_card(tape, cur, prev):
    """next card != prev starting at cursor cur; returns (card, new_cursor mod L) or None"""
    L = len(tape)
    k = cur
    for _ in range(L):
        c = tape[k % L]
        k += 1
        if c != prev:
            return c, k % L
    return None


def encode(tapes, word, prev):
    cur = [0] * len(tapes)
    out = []
    for x in word:
        r = next_card(tapes[x], cur[x], prev)
        if r is None:
            return None
        c, cur[x] = r
        out.append(c)
        prev = c
    return out


def decode(tapes, wire, prev, cap=100000, keep_graph=True):
    """Merged-cursor branch decoder.
    Returns dict: depth (number of symbols consumed on some legal path), complete path count,
    capped flag, max states, and layered graph (for path enumeration) if keep_graph."""
    A = len(tapes)
    layer = {tuple([0] * A): 1}
    graph = []  # graph[t] = {newstate: [(oldstate, letter), ...]}
    maxstates = 1
    depth = 0
    for t, c in enumerate(wire):
        new = {}
        back = {}
        for st, cnt in layer.items():
            for a in range(A):
                r = next_card(tapes[a], st[a], prev)
                if r is None or r[0] != c:
                    continue
                ns = st[:a] + (r[1],) + st[a + 1:]
                new[ns] = new.get(ns, 0) + cnt
                if keep_graph:
                    back.setdefault(ns, []).append((st, a))
        if not new:
            return {"depth": depth, "fail_at": t, "complete": 0, "capped": False,
                    "maxstates": maxstates, "graph": None}
        if len(new) > cap:
            return {"depth": depth, "fail_at": None, "complete": None, "capped": True,
                    "maxstates": len(new), "graph": None}
        layer = new
        graph.append(back)
        maxstates = max(maxstates, len(new))
        prev = c
        depth = t + 1
    return {"depth": depth, "fail_at": None, "complete": sum(layer.values()), "capped": False,
            "maxstates": maxstates, "graph": graph if keep_graph else None, "final": layer}


def enumerate_paths(res, letter_key, limit=32):
    """Up to `limit` complete paths in lexical order of letter_key(letter) (letters as index lists)."""
    graph = res["graph"]
    if graph is None or not res.get("complete"):
        return []
    T = len(graph)
    # states that reach the end
    alive = [set() for _ in range(T + 1)]
    alive[T] = set(res["final"].keys())
    for t in range(T - 1, -1, -1):
        for ns in alive[t + 1]:
            for (os, a) in graph[t][ns]:
                alive[t].add(os)
    # forward adjacency from backward pointers, alive states only
    fwd = [dict() for _ in range(T)]
    for t in range(T):
        for ns in alive[t + 1]:
            for (os, a) in graph[t][ns]:
                fwd[t].setdefault(os, []).append((a, ns))
    out = []

    def dfs(t, st, acc):
        if len(out) >= limit:
            return
        if t == T:
            out.append(list(acc))
            return
        for a, ns in sorted(fwd[t].get(st, []), key=lambda z: letter_key(z[0])):
            acc.append(a)
            dfs(t + 1, ns, acc)
            acc.pop()
            if len(out) >= limit:
                return
    import sys
    sys.setrecursionlimit(10000)
    A = len(next(iter(graph[0].values()))[0][0])
    dfs(0, tuple([0] * A), [])
    return out
