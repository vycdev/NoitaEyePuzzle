"""W738 driver: events, solver calls, tiny brute force, planted packets."""
import itertools
import json
import os
import subprocess
import sys
from collections import Counter
from random import Random

HERE = os.path.dirname(os.path.abspath(__file__))
# In the repository: scripts/work/W713 next to this folder. (The run used a private mirror of the same files.)
W713 = os.path.join(HERE, '..', 'W713')
if not os.path.isdir(W713):
    W713 = os.path.join(HERE, 'repo', 'scripts', 'work', 'W713')
sys.path.insert(0, W713)
import frames  # noqa: E402  (W713's packet builder, unchanged)

EXE = os.environ.get('W738_EXE', os.path.join(HERE, 'w738.exe'))   # clang++ -O3 -std=c++17 w738.cpp -o w738.exe
CELLS = [('D9', 'F2', 1, q, lag) for q in (2, 3) for lag in (1, 2)] + \
        [('D9', 'F3', 1, q, lag) for q in (2, 3) for lag in (1, 2)] + \
        [('D', 'F3', 1, q, 1) for q in (2, 3)]


def cell_key(c):
    b, f, u, q, lag = c
    return f'{b}_{f}_U{u}_{q}_2_{lag}'   # W713 naming: deck_frame_U_q_law_lag (law 2 = two tables)


def events(y, lag):
    """(clock, tag rank, selector rank, other rank) for t>=2, exactly as W713 selector.solve."""
    return [(t - 2, r[t], r[t - lag], r[t - 3 + lag]) for r in y for t in range(2, len(r))]


def solve(y, q, lag, audit=0, cap=10_000_000, secs=1800.0, fixed=None, m=82):
    ev = events(y, lag)
    nt = max(map(len, y)) - 2
    fx = fixed if fixed is not None else []
    lines = [f'{q} {m} {nt} {len(ev)} {audit} {cap} {secs} {len(fx)}', ' '.join(map(str, fx))]
    lines += [' '.join(map(str, e)) for e in ev]
    out = subprocess.run([EXE], input='\n'.join(lines) + '\n', capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


def eye_packet(base, frame, u):
    msgs = frames.inputs()
    y, bad = frames.packet(frames.decks()[base], frame, u, msgs)
    assert not bad
    return y


# ---------------- tiny brute force, straight from the family definition ----------------
def groupings(m, q):
    """All ways to split ranks 0..m-1 into letters with tags, up to relabelling letters.
    Yields (letter_of_rank, tag_of_rank). q=2: pairs with tags {0,1}. q=3: triples {0,1,2}
    plus one quartet with all three tags and one repeated."""
    ranks = list(range(m))
    if q == 2:
        def pairings(rest):
            if not rest:
                yield []
                return
            a = rest[0]
            for i in range(1, len(rest)):
                b = rest[i]
                for p in pairings(rest[1:i] + rest[i + 1:]):
                    yield [(a, b)] + p
        for pr in pairings(ranks):
            for orient in itertools.product((0, 1), repeat=len(pr)):
                L = [0] * m
                T = [0] * m
                for li, ((a, b), o) in enumerate(zip(pr, orient)):
                    L[a] = L[b] = li
                    T[a], T[b] = o, 1 - o
                yield L, T
    else:
        nl = (m - 1) // 3
        for quart in itertools.combinations(ranks, 4):
            rest = [r for r in ranks if r not in quart]

            def triples(rest):
                if not rest:
                    yield []
                    return
                a = rest[0]
                for i, j in itertools.combinations(range(1, len(rest)), 2):
                    rr = [rest[k] for k in range(1, len(rest)) if k not in (i, j)]
                    for p in triples(rr):
                        yield [(a, rest[i], rest[j])] + p
            qtags = set()
            for e in range(3):
                for perm in set(itertools.permutations((0, 1, 2, e))):
                    qtags.add(perm)
            for tr in triples(rest):
                for perms in itertools.product(list(itertools.permutations((0, 1, 2))), repeat=len(tr)):
                    for qt in qtags:
                        L = [0] * m
                        T = [0] * m
                        for li, (g, pm) in enumerate(zip(tr, perms)):
                            for r, t in zip(g, pm):
                                L[r], T[r] = li, t
                        for r, t in zip(quart, qt):
                            L[r], T[r] = nl, t
                        yield L, T


def brute(y, q, lag, m):
    ev = events(y, lag)
    nl = m // 2 if q == 2 else (m - 1) // 3 + 1
    for L, T in groupings(m, q):
        for P in itertools.product((0, 1), repeat=nl):
            for H in itertools.product(range(q), repeat=2 * nl):
                key = {}
                ok = True
                for clk, tag, sel, oth in ev:
                    v = (T[tag] - H[P[L[sel]] * nl + L[oth]]) % q
                    if key.setdefault(clk, v) != v:
                        ok = False
                        break
                if ok:
                    return True
    return False
