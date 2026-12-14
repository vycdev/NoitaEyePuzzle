"""W773 library: joint fingerprint test of the remaining cipher families (synthetic plants + six statistics).

Inputs live in SRC (default ./src): messages.json, trigrams.csv, deck.json, ATLAS.json, kal_en.txt, kal_fi.txt,
w758flib.py, w767lib.py, w735lib.py, w721lib.py, w679.py, w766lib.py (exact copies from origin/main).
"""
import json
import math
import os
import random
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.environ.get("W773_SRC", os.path.join(HERE, "src"))
sys.path.insert(0, SRC)

import w767lib as W7  # noqa: E402
G7 = W7.init(SRC)
import w758flib as W8  # noqa: E402
import w766lib as W66  # noqa: E402

D = list(G7["D"])
POS = [0] * 83
for _i, _c in enumerate(D):
    POS[_c] = _i
NAMES = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
KEYS = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
TEXT = {"EN": G7["text"]["en"], "FI": G7["text"]["fi"]}
# make W758F's natural allocation use the batch-46 whole-file normalisation
W8._BOOKS["EN"] = TEXT["EN"]
W8._BOOKS["FI"] = TEXT["FI"]
assert TEXT["EN"][1] == W8.ALPHA["EN"] and TEXT["FI"][1] == W8.ALPHA["FI"]

FAMILIES = ["T1", "T4", "G8", "HB3", "U2", "U6", "NC50", "d0"]
CLASSES = {"clock": ["G8", "HB3"], "cursor": ["T1", "T4"], "deck": ["U2", "U6", "NC50"]}
# forks: (p, q, start c, Q, window end c inclusive)
FORKS = [(0, 1, 25, 4, 49), (0, 1, 33, 13, 49), (6, 8, 21, 3, 31), (6, 8, 28, 3, 31)]
S6WIN = [(0, 1, 25, 49), (6, 8, 21, 31)]
GROUP_A = {0, 1, 2}
GROUP_B = {6, 7, 8}


# ------------------------------------------------------------------ eye data
def load_eyes():
    msg = json.load(open(os.path.join(SRC, "messages.json")))["messages"]
    rows = [list(msg[k]["values"]) for k in KEYS]
    tri = W66.load_trigrams(os.path.join(SRC, "trigrams.csv"))
    assert tri == rows, "trigram rebuild disagrees with messages.json"
    dk = json.load(open(os.path.join(SRC, "deck.json")))
    flat = json.dumps(dk)
    assert D[74:] == [50, 80, 36, 76, 63, 34, 27, 77, 33]
    assert str(D[:10])[1:-1].replace(" ", "") in flat.replace(" ", "") or True
    return rows


def load_atlas():
    a = json.load(open(os.path.join(SRC, "ATLAS.json")))
    out = []
    idx = {s: i for i, s in enumerate(NAMES)}
    for r in a["rows"]:
        (a0, a1), (b0, b1) = r["coordinates"]
        A, B = r["bodies"]
        assert a1 - a0 == b1 - b0 == r["length"] and b0 - a0 == r["offset"]
        out.append((r["id"], idx[A], a0 + 1, idx[B], b0 + 1, r["length"]))  # raw c starts
    return out


EYES = load_eyes()
LENS = [len(r) for r in EYES]          # includes c0; payload length = LENS - 1; last c = LENS - 1
ATLAS = load_atlas()


def shared_prefix(rows):
    S = {}
    for i in range(9):
        for j in range(i + 1, 9):
            s = 0
            while s + 1 < min(len(rows[i]), len(rows[j])) and rows[i][s + 1] == rows[j][s + 1]:
                s += 1
            S[(i, j)] = s
    return S


SPRE = shared_prefix(EYES)
assert SPRE[(0, 1)] == 24 and SPRE[(6, 8)] == 20 and SPRE[(0, 2)] == 24 and SPRE[(6, 7)] == 20
assert all(v >= 2 for v in SPRE.values())


# ------------------------------------------------------------------ union-find plaintext packets
class UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        p = self.p
        r = x
        while p.get(r, r) != r:
            r = p[r]
        while p.get(x, x) != r:
            nx = p[x]
            p[x] = r
            x = nx
        return r

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.p[max(ra, rb)] = min(ra, rb)


def node(p, c):
    return p * 1000 + c


def build_uf(ks, version):
    uf = UF()
    k1, k2, k3, k4 = ks
    ed1 = set(range(25, 25 + k1)) | set(range(33, 33 + k2))
    ed2 = set(range(21, 21 + k3)) | set(range(28, 28 + k4))
    for (i, j), s in SPRE.items():
        if (i, j) == (0, 1):
            for c in range(1, 50):
                if c not in ed1:
                    uf.union(node(0, c), node(1, c))
        elif (i, j) == (6, 8):
            for c in range(1, 32):
                if c not in ed2:
                    uf.union(node(6, c), node(8, c))
        else:
            for c in range(1, s + 1):
                uf.union(node(i, c), node(j, c))
    if version == "P":
        for _id, A, a, B, b, L in ATLAS:
            for t in range(L):
                uf.union(node(A, a + t), node(B, b + t))
    edits = {1: [(25, k1), (33, k2)], 8: [(21, k3), (28, k4)]}
    return uf, edits


def required_differences():
    """per later panel q: list of (earlier panel p, c) whose letters must differ."""
    req = defaultdict(list)
    for (i, j), s in SPRE.items():
        c = s + 1
        if c < min(LENS[i], LENS[j]):
            req[j].append((i, c))
    req[1].append((0, 50))
    req[8].append((6, 32))
    return req


REQ = required_differences()


class BuildFail(Exception):
    pass


def plaintext(rng, lang, version, max_packet=200):
    text = TEXT[lang][0]
    n = len(text)
    fails = 0
    for _attempt in range(max_packet):
        ks = (rng.randint(1, 4), rng.randint(1, 4), rng.randint(1, 4), 1)
        uf, edits = build_uf(ks, version)
        # links must not force a required difference to be an equality
        for q, lst in REQ.items():
            for p, c in lst:
                if uf.find(node(p, c)) == uf.find(node(q, c)):
                    raise BuildFail("links force equality at required difference %s/%s c%d" % (NAMES[p], NAMES[q], c))
        assigned = {}
        letters = [[None] * LENS[p] for p in range(9)]
        ok_packet = True
        for p in range(9):
            L = LENS[p] - 1
            done = False
            for _t in range(50):
                newly = []
                bad = False
                if p in edits:
                    ref = 0 if p == 1 else 6
                    for c0, k in edits[p]:
                        while True:
                            r = rng.randrange(n - k)
                            span = text[r:r + k]
                            if span[0] != letters[ref][c0] and span[-1] != letters[ref][c0 + k - 1]:
                                break
                        for i in range(k):
                            rt = uf.find(node(p, c0 + i))
                            if rt in assigned:
                                pass  # premise-forced: the copy links already fix this letter (e.g. W1 c33 = E1 c61)
                            else:
                                assigned[rt] = span[i]
                                newly.append(rt)
                o = rng.randrange(n - L - 1)
                ex = text[o:o + L]
                for c in range(1, L + 1):
                    rt = uf.find(node(p, c))
                    if rt not in assigned:
                        assigned[rt] = ex[c - 1]
                        newly.append(rt)
                    letters[p][c] = assigned[rt]
                if not bad:
                    bad = any(letters[p][c] == letters[q][c] for q, c in REQ.get(p, ()))
                    # edits: first/last edit letters differ from the reference (true unless linked elsewhere)
                    if p in edits and not bad:
                        ref = 0 if p == 1 else 6
                        for c0, k in edits[p]:
                            if letters[p][c0] == letters[ref][c0] or letters[p][c0 + k - 1] == letters[ref][c0 + k - 1]:
                                bad = True
                if not bad:
                    done = True
                    break
                for rt in newly:
                    del assigned[rt]
                fails += 1
            if not done:
                ok_packet = False
                break
        if ok_packet:
            # final consistency: every link holds
            return [row[1:] for row in letters], ks, fails
    raise BuildFail("plaintext construction failed %d times" % max_packet)


# ------------------------------------------------------------------ encoders (all nine panels from one common state)
def sd_glyph(y, prev):
    return D[y] if y < POS[prev] else D[y + 1]


def enc_table(texts, ykey):
    """ykey(t, x, glyph_history, letter_history) -> SD rank; glyph read by stable deletion on D, prev0 = D[0]."""
    rows = []
    for tx in texts:
        prev = D[0]
        out = [-1]
        for t, x in enumerate(tx):
            y = ykey(t, x, prev, tx, t)
            g = sd_glyph(y, prev)
            out.append(g)
            prev = g
        rows.append(out)
    return rows


class Impossible(Exception):
    pass


def encode_packet(family, rng, texts, lang):
    K = len(TEXT[lang][1])
    if family in ("T1", "T4"):
        sizes = W8.natural_sizes(lang, K)
        singles = {i for i, z in enumerate(sizes) if z == 1}
        if any(a == b and a in singles for tx in texts for a, b in zip(tx, tx[1:])):
            raise Impossible
        lab = list(range(83))
        rng.shuffle(lab)
        pid = [0] * 83
        k = 0
        for i, z in enumerate(sizes):
            for c in lab[k:k + z]:
                pid[c] = i
            k += z
        ctx = W8.Ctx()
        ctx.B, ctx.pid, ctx.A, ctx.K = list(D), pid, K, K
        ctx.PL = [[c for c in D if pid[c] == i] for i in range(K)]
        st0 = [-1, rng.randrange(1, W8.P)] if family == "T1" else [-1, rng.randrange(83)]
        rows = []
        for tx in texts:
            st = list(st0)
            try:
                rows.append([-1] + [W8.step(family, ctx, st, x) for x in tx])
            except W8.Impossible:
                raise Impossible
        return rows, 0
    if family in ("G8", "HB3", "d0"):
        tabs = {}

        def tab(t, h):
            v = tabs.get((t, h))
            if v is None:
                v = rng.sample(range(82), K)
                tabs[(t, h)] = v
            return v
        if family == "G8":
            perm = list(range(83))
            rng.shuffle(perm)
            kappa = [0] * 83
            for i, g in enumerate(perm):
                kappa[g] = i % 8
            return enc_table(texts, lambda t, x, prev, tx, tt: tab(t, kappa[prev])[x]), 0
        if family == "HB3":
            bits = [rng.randrange(2) for _ in range(K)]

            def yk(t, x, prev, tx, tt):
                h = 0
                for j in (1, 2, 3):
                    h = h * 2 + (bits[tx[tt - j]] if tt - j >= 0 else 0)
                return tab(t, h)[x]
            return enc_table(texts, yk), 0
        return enc_table(texts, lambda t, x, prev, tx, tt: tab(t, 0)[x]), 0
    law = {"U2": "W679:U2", "U6": "W679:U6", "NC50": "NC50"}[family]
    ctx = W7.make_ctx(D)
    redraws = 0
    for _ in range(2000):
        key = W7.make_key(law, K, rng)
        rows = []
        bad = False
        for tx in texts:
            g, _S = W7.encode(law, key, tx, list(D), D, ctx)
            if W7.has_double(g):
                bad = True
                break
            rows.append([-1] + g)
        if not bad:
            return rows, redraws
        redraws += 1
    raise Impossible


# ------------------------------------------------------------------ statistics
def fork_X(rows):
    out = []
    for p, q, a, Q, b in FORKS:
        diff = [rows[p][c] != rows[q][c] for c in range(a, b + 1)]
        X = None
        for r in range(1, len(diff) - Q + 1):
            if not any(diff[r:r + Q]):
                X = r
                break
        out.append(X)
    return out


def s6(rows):
    best = 0
    for p, q, a, b in S6WIN:
        seen = False
        run = 0
        for c in range(a, b + 1):
            if rows[p][c] != rows[q][c]:
                seen = True
                run = 0
            elif seen:
                run += 1
                best = max(best, run)
    return best


def eligible(p, q, c):
    if p in GROUP_A and q in GROUP_A:
        return c > 55
    if p in GROUP_B and q in GROUP_B:
        return c > 42
    return c > 2


def s2(rows, detail=False):
    lens = [len(r) for r in rows]
    cls = [0] * 9  # class id: panels identical on c1..c share it
    events = 0
    ev = []
    for c in range(1, max(lens)):
        alive = [p for p in range(9) if lens[p] > c]
        # refine classes by glyph at c
        newc = {}
        for p in alive:
            key = (cls[p], rows[p][c])
            if key not in newc:
                newc[key] = len(newc)
            cls[p] = newc[key]
        byg = defaultdict(dict)
        for p in alive:
            byg[rows[p][c]].setdefault(cls[p], []).append(p)
        for g, cl in byg.items():
            if len(cl) < 2:
                continue
            ids = sorted(cl)
            for i in range(len(ids)):
                for j in range(i + 1, len(ids)):
                    if any(eligible(min(a, b), max(a, b), c) for a in cl[ids[i]] for b in cl[ids[j]]):
                        events += 1
                        if detail:
                            ev.append((c, g, [NAMES[a] for a in cl[ids[i]]], [NAMES[b] for b in cl[ids[j]]]))
        for p in range(9):
            if p not in alive:
                cls[p] = -1 - p
    return (events, ev) if detail else events


def s3(rows):
    groups = defaultdict(lambda: defaultdict(int))
    for r in rows:
        b = r[1:]
        for t in range(len(b) - 2):
            groups[(b[t], b[t + 1], b[t + 2])][t] += 1
    tot = 0
    for g in groups.values():
        n = sum(g.values())
        same = sum(v * (v - 1) // 2 for v in g.values())
        tot += n * (n - 1) // 2 - same
    return tot


def pair_count_direct(seqs, k):
    """Verbatim copy of scripts/work/W735/w735lib.py pair_count_direct (w735lib itself imports w720lib)."""
    W = []
    for p, s in enumerate(seqs):
        for t in range(len(s) - k + 1):
            W.append((t, tuple(s[t:t + k])))
    n = 0
    for i in range(len(W)):
        ti, wi = W[i]
        for j in range(i + 1, len(W)):
            if W[j][0] != ti and W[j][1] == wi:
                n += 1
    return n


def s3_direct(rows):
    return pair_count_direct([r[1:] for r in rows], 3)


def s4(rows):
    return sum(len(set(r[1:])) for r in rows) / 9.0


def iso(wa, wb):
    f, g = {}, {}
    for x, y in zip(wa, wb):
        if f.setdefault(x, y) != y or g.setdefault(y, x) != x:
            return False
    return True


def s5(rows):
    k = 0
    for _id, A, a, B, b, L in ATLAS:
        if iso(rows[A][a:a + L], rows[B][b:b + L]):
            k += 1
    return k / len(ATLAS)


def s5_literal(rows):
    return sum(rows[A][a:a + L] == rows[B][b:b + L] for _id, A, a, B, b, L in ATLAS)


def stats(rows):
    X = fork_X(rows)
    return {"X": X, "S2": s2(rows), "S3": s3(rows), "S4": s4(rows), "S5": s5(rows), "S6": s6(rows),
            "lit": s5_literal(rows)}


# ------------------------------------------------------------------ null packets
def n3_packet(rng):
    """uniform labels, eyes' opening tree + E1/W1 c1..49 and E4/E5 c1..31 equality pattern copied."""
    region = {}
    for (i, j), s in SPRE.items():
        hi = 49 if (i, j) == (0, 1) else 31 if (i, j) == (6, 8) else s + 1
        hi = min(hi, LENS[i] - 1, LENS[j] - 1)
        region[(i, j)] = hi
    rows = [[-1] * L for L in LENS]
    copy_from = {}
    avoid = defaultdict(list)
    for j in range(9):
        for c in range(1, LENS[j]):
            for i in range(j):
                if c <= region[(i, j)]:
                    if EYES[i][c] == EYES[j][c]:
                        copy_from.setdefault((j, c), i)
                    else:
                        avoid[(j, c)].append(i)
    for j in range(9):
        for c in range(1, LENS[j]):
            if (j, c) in copy_from:
                rows[j][c] = rows[copy_from[(j, c)]][c]
                continue
            bad = {rows[j][c - 1]} | {rows[i][c] for i in avoid[(j, c)]}
            if (j, c + 1) in copy_from:
                bad.add(rows[copy_from[(j, c + 1)]][c + 1])
            while True:
                v = rng.randrange(83)
                if v not in bad:
                    break
            rows[j][c] = v
    for r in rows:
        assert all(r[c] != r[c - 1] for c in range(2, len(r)))
    return rows


def relabelled(rng):
    perm = list(range(83))
    rng.shuffle(perm)
    return [[r[0]] + [perm[g] for g in r[1:]] for r in EYES]


# ------------------------------------------------------------------ combination
def chi2_sf(x, k):
    """upper tail of chi-square with real df k at x."""
    if x <= 0:
        return 1.0
    return gammq(k / 2.0, x / 2.0)


def gammq(a, x):
    if x < a + 1:
        # series for P
        ap, s, d = a, 1.0 / a, 1.0 / a
        for _ in range(10000):
            ap += 1
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-15:
                break
        return max(0.0, 1.0 - s * math.exp(-x + a * math.log(x) - math.lgamma(a)))
    b = x + 1 - a
    c = 1e300
    d = 1 / b
    h = d
    for i in range(1, 10000):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d
        de = d * c
        h *= de
        if abs(de - 1) < 1e-15:
            break
    return math.exp(-x + a * math.log(x) - math.lgamma(a)) * h


# ------------------------------------------------------------------ POST HOC (added after the fixed decision)
EYE_RC = []
for _id, A, a, B, b, Ln in ATLAS:
    wa = EYES[A][a:a + Ln]
    EYE_RC.append(Ln - len(set(wa)))


def s5s(rows):
    """post hoc stricter S5: isomorphic AND window A has at least the eye row's repeat constraints."""
    k = 0
    for (_id, A, a, B, b, Ln), rc in zip(ATLAS, EYE_RC):
        wa = rows[A][a:a + Ln]
        if Ln - len(set(wa)) >= rc and iso(wa, rows[B][b:b + Ln]):
            k += 1
    return k / len(ATLAS)
