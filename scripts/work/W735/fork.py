"""W735 addition (after the main eye run): fork/rejoin structure versus table depth d, any deck, any common mask.

Under G_d with stable deletion and a mask M_c common to both panels at clock c:
  glyph equal and preceding glyph equal  -> y equal -> z equal   (EQ clock)
  glyph unequal and preceding glyph equal -> y unequal -> z unequal (NE clock)
z_c = T(x_{c-d..c}). NE forces a letter difference inside [c-d, c] (strict: equal inputs give equal outputs).
At an EQ clock whose window [c-d, c] contains a letter difference, z can only be equal by a table collision
(two different inputs, same output). Minimise the number of collisions over all difference sets D (DP over clocks).
Context before the payload start is a common sentinel.
"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w735lib as W  # noqa: E402
L = W.L

wires = L.load_wires()
PAIRS = [(0, 1), (0, 2), (1, 2), (6, 7), (6, 8), (7, 8)]


def classes(a, b, start):
    n = min(len(a), len(b))
    eq, ne = [], []
    for c in range(start, n):
        prev_equal = True if c == start else a[c - 1] == b[c - 1]
        if not prev_equal:
            continue
        (eq if a[c] == b[c] else ne).append(c)
    return eq, ne, n


def min_collisions(eq, ne, start, n, d):
    """DP; state k = clocks since last difference (0 = difference at this clock), capped at d+1 (= none in window)."""
    INF = 10 ** 9
    EQ, NE = set(eq), set(ne)
    cap = d + 1
    cost = {cap: 0}
    arg = {cap: []}
    for c in range(start, n):
        new, nar = {}, {}
        for k, v in cost.items():
            for diff in (False, True):
                k2 = 0 if diff else min(k + 1, cap)
                inwin = k2 <= d
                if c in NE and not inwin:
                    continue
                v2 = v + (1 if (c in EQ and inwin) else 0)
                if v2 < new.get(k2, INF):
                    new[k2] = v2
                    nar[k2] = arg[k] + ([c] if diff else [])
        cost, arg = new, nar
    k = min(cost, key=cost.get)
    return cost[k], arg[k]


def min_collisions_bits(eq, ne, start, n, d):
    """Independent DP: state = bitmask of differences at the last d+1 clocks (bit 0 = this clock)."""
    INF = 10 ** 9
    EQ, NE = set(eq), set(ne)
    full = (1 << (d + 1)) - 1
    cost = {0: 0}
    for c in range(start, n):
        new = {}
        for m, v in cost.items():
            for bit in (0, 1):
                m2 = ((m << 1) | bit) & full
                if c in NE and m2 == 0:
                    continue
                v2 = v + (1 if (c in EQ and m2) else 0)
                if v2 < new.get(m2, INF):
                    new[m2] = v2
        cost = new
    return min(cost.values())


def exhaustive(eq, ne, start, n, d):
    best = None
    for mask in range(1 << (n - start)):
        D = {start + i for i in range(n - start) if mask >> i & 1}
        if not all(any(j in D for j in range(c - d, c + 1)) for c in ne):
            continue
        cst = sum(1 for c in eq if any(j in D for j in range(c - d, c + 1)))
        best = cst if best is None else min(best, cst)
    return best


out = {}
for start in (1, 3):
    for p, q in PAIRS:
        a, b = wires[p], wires[q]
        eq, ne, n = classes(a, b, start)
        key = f"c{start}/{W.PANELS[p]}-{W.PANELS[q]}"
        row = {"EQ_clocks_le_60": [c for c in eq if c <= 60], "NE_clocks_le_60": [c for c in ne if c <= 60],
               "n_EQ": len(eq), "n_NE": len(ne), "min_collisions": {}}
        for d in range(0, 8):
            v, D = min_collisions(eq, ne, start, n, d)
            row["min_collisions"][d] = {"k": v, "example_D_le_60": [c for c in D if c <= 60]}
        out[key] = row
# independent checks: bitmask DP on every pair/frame/d; exhaustive subsets on random tiny instances
import random
chk = 0
for start in (1, 3):
    for p, q in PAIRS:
        eq, ne, n = classes(wires[p], wires[q], start)
        for d in range(0, 8):
            assert min_collisions_bits(eq, ne, start, n, d) == out[f"c{start}/{W.PANELS[p]}-{W.PANELS[q]}"]["min_collisions"][d]["k"]
            chk += 1
rng = random.Random(7353)
tiny = 0
for _ in range(400):
    n = rng.randint(4, 14)
    lab = [rng.choice("EEN.") for _ in range(n)]
    eq = [c for c in range(n) if lab[c] == "E"]
    ne = [c for c in range(n) if lab[c] == "N"]
    d = rng.randint(0, 4)
    a = min_collisions(eq, ne, 0, n, d)[0]
    assert a == min_collisions_bits(eq, ne, 0, n, d) == exhaustive(eq, ne, 0, n, d)
    tiny += 1
out["_checks"] = {"bitmask_dp_agrees": chk, "tiny_exhaustive_agree": tiny}
json.dump(out, open("out/fork.json", "w"), indent=1)
for k, v in out.items():
    if k.startswith("_"):
        print(k, v)
        continue
    print(k, "EQ<=60", v["EQ_clocks_le_60"], "NE<=60", v["NE_clocks_le_60"])
    print("   min collisions d=0..7:", [v["min_collisions"][d]["k"] for d in range(8)])
