"""W759 independent replay: separately computed shuffles (one pow per draw), physical deletion lists, class tuples for
patterns and first-use dictionaries, and a forward lookup of every legal column at every replayed clock."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w759lib as K  # noqa: E402  (only constants, wires and decks are taken from it)

P, G, HALF, NL = 2147483647, 16807, 2147483647 // 2, 82


def indep_shuffle(stop, k, draw):
    swaps = []
    m = 81 * k
    for i in range(NL - 1, 0, -1):
        m += 1
        s = pow(G, m, P) * stop % P
        if draw == "R":
            q, rr = divmod(i * s, P)
            j = q + (1 if rr >= P - HALF else 0)
        else:
            j = (i + 1) * s // P
        swaps.append((i, j))
    a = list(range(NL))
    for i, j in swaps:
        a[i], a[j] = a[j], a[i]
    return a


def indep_ranks(B, wire, frame):
    prev = B[0] if frame == 1 else 5
    out = []
    for g in wire[frame:]:
        lst = list(B)
        lst.remove(prev)
        out.append(lst.index(g))
        prev = g
    return out


class Fwd:
    """Forward lookup y -> j at (row r, clock s) for every legal column."""

    def __init__(self, stop, draw, mk, qor, crule, A):
        self.stop, self.draw, self.mk, self.qor, self.A = stop, draw, mk, qor, A
        self.C = [j if crule == "id" else 82 * j // A for j in range(A)]
        self.rows, self.masks, self.tab = {}, {}, {}

    def _row(self, r):
        if r not in self.rows:
            q = indep_shuffle(self.stop, r, self.draw)
            if self.qor == "inv":
                qi = [0] * NL
                for a, b in enumerate(q):
                    qi[b] = a
                q = qi
            self.rows[r] = q
        return self.rows[r]

    def _mask(self, s):
        if s not in self.masks:
            m = indep_shuffle(self.stop, s, self.draw)
            if self.mk == "I":
                mi = [0] * NL
                for a, b in enumerate(m):
                    mi[b] = a
                m = mi
            elif self.mk == "U":
                m = list(range(NL))
            self.masks[s] = m
        return self.masks[s]

    def lookup(self, r, s):
        key = (r, s)
        if key not in self.tab:
            q, m = self._row(r), self._mask(s)
            self.tab[key] = {m[q[c]]: j for j, c in enumerate(self.C)}
        return self.tab[key]

    def encode(self, r, s, j):
        return self._mask(s)[self._row(r)[self.C[j]]]


def row_number(pattern, num, dct):
    if num == "code":
        v = 0
        for c in pattern:
            v = 4 * v + c
        return v
    if pattern not in dct:
        dct[pattern] = len(dct)
    return dct[pattern]


def window_cmp(a, b, assign):
    unknown = False
    for x, y in zip(a, b):
        if x == y:
            continue
        cx, cy = assign.get(x), assign.get(y)
        if cx is None or cy is None:
            unknown = True
        elif cx != cy:
            return "ne"
    return "unk" if unknown else "eq"


def replay_panel(fwd, Y, assign, num, upto):
    """Decode clocks 0..upto-1 forward. Returns ('ok', upto, js) or (reason, clock, js); reasons 'illegal',
    'unnamed' (code arm: class needed but unassigned), 'undetermined' (first-use arm: repeat status unknown)."""
    js = []
    if num == "code":
        pat = (0,) * 12
        for s in range(upto):
            r = row_number(pat, num, None)
            j = fwd.lookup(r, s).get(Y[s])
            if j is None:
                return ("illegal", s, js)
            c = assign.get(j)
            if c is None:
                return ("unnamed", s, js)
            js.append(j)
            pat = pat[1:] + (c,)
        return ("ok", upto, js)
    reps = []
    for s in range(upto):
        if s < 12:
            r = s
        else:
            win = tuple(js[s - 12:s])
            found, und = None, False
            for k, rw in enumerate(reps):
                st = window_cmp(win, rw, assign)
                if st == "eq":
                    found = k
                    break
                if st == "unk":
                    und = True
            if found is not None:
                r = 12 + found
            elif und:
                return ("undetermined", s, js)
            else:
                r = 12 + len(reps)
                reps.append(win)
        j = fwd.lookup(r, s).get(Y[s])
        if j is None:
            return ("illegal", s, js)
        js.append(j)
    return ("ok", upto, js)


def verify_tree(events, Ys, fwd, num, totals, preset=None):
    """Replay a recorded split tree. Every split must cover every class with capacity; every dead leaf must be
    confirmed illegal by forward lookup; every surviving leaf must decode all panels. Returns survivors count."""
    assign = dict(preset) if preset else {}
    rem = list(totals) if totals is not None else None
    if rem is not None:
        for c in assign.values():
            rem[c - 1] -= 1
    state = {"i": 0, "surv": 0, "dead": 0, "splits": 0}

    def parse():
        e = events[state["i"]]
        state["i"] += 1
        if e[0] == "D":
            p, t = e[1], e[2]
            out = replay_panel(fwd, Ys[p], assign, num, t + 1)
            assert out[0] == "illegal" and out[1] == t, (e, out[:2])
            state["dead"] += 1
        elif e[0] == "L":
            for p, Y in enumerate(Ys):
                out = replay_panel(fwd, Y, assign, num, len(Y))
                assert out[0] == "ok", (p, out[:2])
            state["surv"] += 1
        else:
            j, opts = e[1], tuple(e[2])
            assert j not in assign
            exp = tuple(c for c in (1, 2, 3) if rem is None or rem[c - 1] > 0)
            assert opts == exp, (opts, exp)
            state["splits"] += 1
            for c in opts:
                assign[j] = c
                if rem is not None:
                    rem[c - 1] -= 1
                parse()
                if rem is not None:
                    rem[c - 1] += 1
                del assign[j]

    parse()
    assert state["i"] == len(events)
    return state


if __name__ == "__main__":
    print(json.dumps(indep_shuffle(K.STOPS["s82"], 0, "R")[:10]))
