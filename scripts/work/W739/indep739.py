"""W739 independent implementation (I2), no import of w739lib/w715lib: state path by replay715's Schrage
arithmetic and slot arithmetic directly along each excerpt; breadth-first value propagation; explicit
edge re-check; set-based distinctness and its own translation search (discovery order, first fixed).
Also: explicit forward encoder with a scattered alphabet, and a brute-force tiny oracle."""
import sys
from collections import deque
from itertools import permutations, product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W715"))  # repository layout
sys.path.insert(0, str(Path(__file__).resolve().parent))
import replay715 as R  # noqa: E402


class CapHit(Exception):
    pass


def excerpt_eqs(m, wire_body, prev0, txt, st, n, A, W=32):
    """walk the machine along the excerpt; returns (list of (('S',x),('K',j),a)), fail index or None)."""
    sp = A - 1
    s = m.stop; j = 0; prev = prev0; out = []
    for t in range(n):
        c = wire_body[t]; x = txt[st + t]
        u = R.step(s)
        d = R.rounded(m.NL, u)
        a = (m.index_of(prev, c) - d) % m.NL
        if x == sp:
            if j == 0:
                return out, t
            out.append((("S", x), ("K", j), a))
            s = m.stop; j = 0
        else:
            if j == W:
                return out, t
            out.append((("S", x), ("K", j), a))
            s = m.advance(u, c)
            if s == 0:
                return out, t
            j += 1
        prev = c
    return out, None


def consistent(eqs, Mod, cap=2_000_000):
    """exact decision: is there an injective X and any k satisfying all equations?"""
    adj = {}
    for (u, v, a) in eqs:
        adj.setdefault(u, []).append((v, -a))   # val(v) = val(u) - a
        adj.setdefault(v, []).append((u, a))    # val(u) = val(v) + a
    val = {}
    comps = []
    for start in adj:
        if start in val:
            continue
        val[start] = 0
        dq = deque([start]); members = [start]
        while dq:
            cur = dq.popleft()
            for (w, dlt) in adj[cur]:
                want = (val[cur] + dlt) % Mod
                if w not in val:
                    val[w] = want; dq.append(w); members.append(w)
        comps.append(members)
    for (u, v, a) in eqs:
        if (val[u] - val[v] - a) % Mod:
            return False, "cycle"
    symsets = []
    for members in comps:
        seen = {}
        for w in members:
            if w[0] == "S":
                if val[w] in seen:
                    return False, "collide"
                seen[val[w]] = w
        if seen:
            symsets.append(set(seen))
    if len(symsets) <= 1:
        return True, ""
    counter = [0]

    def rec(i, occupied):
        if i == len(symsets):
            return True
        for t in range(Mod):
            counter[0] += 1
            if counter[0] > cap:
                raise CapHit
            moved = {(v + t) % Mod for v in symsets[i]}
            if not (moved & occupied):
                if rec(i + 1, occupied | moved):
                    return True
        return False

    return (rec(1, set(symsets[0])), "translate")


def encode_scattered(m, xs, prev, X, k, A):
    """explicit forward encoder (scattered alphabet X, word key k)."""
    sp = A - 1
    s = m.stop; j = 0; out = []
    for x in xs:
        u = R.step(s)
        d = R.rounded(m.NL, u)
        c = m.card_at(prev, (X[x] + k[j] + d) % m.NL)
        out.append(c)
        if x == sp:
            s = m.stop; j = 0
        else:
            s = m.advance(u, c); j += 1
            if s == 0:
                raise ZeroDivisionError("zero state")
        prev = c
    return out


def brute(m, wire_body, prev0, xs, A, W):
    """tiny oracle: try EVERY injective X and EVERY key k[0..W]; True if some pair encodes xs to wire."""
    Mod = m.NL
    sp = A - 1
    # precompute the state path (depends only on the text and the wire)
    ds = []; s = m.stop; j = 0; prev = prev0; js = []; prevs = []
    for t, x in enumerate(xs):
        u = R.step(s); d = R.rounded(Mod, u)
        ds.append(d); js.append(j); prevs.append(prev)
        c = wire_body[t]
        if x == sp:
            if j == 0:
                return False
            s = m.stop; j = 0
        else:
            if j == W:
                return False
            s = m.advance(u, c)
            if s == 0:
                return False
            j += 1
        prev = c
    for X in permutations(range(Mod), A):
        for k in product(range(Mod), repeat=W + 1):
            good = True
            for t, x in enumerate(xs):
                if m.card_at(prevs[t], (X[x] + k[js[t]] + ds[t]) % Mod) != wire_body[t]:
                    good = False; break
            if good:
                return True
    return False
