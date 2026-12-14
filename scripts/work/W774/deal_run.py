"""W774 arm (c): plaintext-fed linear autokey y = x + sum_{j in S} g_j x[t-j] + k_t (mod 82) on W721's rank rules,
decks, copy hypotheses and nulls. Inside a copy, at pairs whose taps (max tap m) all fall inside the copy,
y_A - y_B = k_A - k_B for any g. Statistic m* = smallest m in 0..40 with consistent interior equations.
Usage: python -I deal_run.py soundness|eyes|decks|shuffle|analyze  (run from the export root; W721 scripts on path)."""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.join(os.environ.get("W774_ROOT", "."), "scripts/work/W721"))
os.environ.setdefault("W721_ROOT", os.environ.get("W774_ROOT", "."))
import w721lib as w  # noqa: E402
from controls import shuffled_pairs  # noqa: E402

OUT = os.environ.get("W774_OUT", "generated/work_W774")
MMAX = 40
MOD = 82
OPEN_E1W1 = 24  # E1/W1 shared opening c1..24 counts as copy for the literal runs (same clock)


def norm(p):
    a, b = p
    return (a, b) if a <= b else (b, a)


def back_extent(pairs):
    """For each pair, the largest m <= MMAX such that the pairs at c-1..c-m are also copies."""
    PS = set(norm(p) for p in pairs)
    out = []
    for (pa, ca), (pb, cb) in pairs:
        m = 0
        while m < MMAX:
            j = m + 1
            qa, qb = (pa, ca - j), (pb, cb - j)
            ok = norm((qa, qb)) in PS
            if not ok and {pa, pb} == {0, 1} and ca == cb and ca - j <= OPEN_E1W1 and ca - j >= 1:
                ok = True
            if not ok:
                break
            m = j
        out.append(m)
    return out


class WUF:
    """Weighted union-find mod 82: val[x] = k[x] - k[root]."""

    def __init__(self):
        self.p, self.d = {}, {}

    def find(self, x):
        if x not in self.p:
            self.p[x], self.d[x] = x, 0
            return x, 0
        path = []
        while self.p[x] != x:
            path.append(x)
            x = self.p[x]
        root = x
        acc = 0
        for y in reversed(path):
            acc = (acc + self.d[y]) % MOD
            self.d[y] = acc
            self.p[y] = root
        return root, (self.d[path[0]] if path else 0)

    def union(self, a, b, w_):
        """Impose k[a] - k[b] = w_. Returns False on contradiction."""
        ra, da = self.find(a)
        rb, db = self.find(b)
        if ra == rb:
            return (da - db - w_) % MOD == 0
        # k[a] = k[ra] + da, k[b] = k[rb] + db -> k[ra] - k[rb] = w_ - da + db
        self.p[ra] = rb
        self.d[ra] = (w_ - da + db) % MOD
        return True


def decide(edges, kmode):
    """edges: list of (ta, tb, ya, yb, evA, evB). Returns (consistent, checks)."""
    if not edges:
        return True, 0
    # event classes via spanning trees (removes redundant comparisons)
    ev = WUF()
    span = []
    for ta, tb, ya, yb, A, B in edges:
        ra, _ = ev.find(A)
        rb, _ = ev.find(B)
        if ra != rb:
            ev.union(A, B, 0)
            span.append((ta, tb, ya, yb))
    if kmode == "const":
        ok = all((ya - yb) % MOD == 0 for ta, tb, ya, yb in span)
        return ok, len(span)
    ck = WUF()
    ok = True
    nodes = set()
    for ta, tb, ya, yb in span:
        nodes.update((ta, tb))
        if not ck.union(ta, tb, (ya - yb) % MOD):
            ok = False
    comps = len({ck.find(n)[0] for n in nodes})
    return ok, len(span) - (len(nodes) - comps)


def cell(pairs, ext, start, ys, fails, kmode):
    """Return dict(status, mstar, checks_at_mstar, checks_m0)."""
    rows = []
    for ((pa, ca), (pb, cb)), m in zip(pairs, ext):
        ta, tb = ca - start, cb - start
        if ta < 0 or tb < 0:
            return {"status": "range"}
        for pn, tt in ((pa, ta), (pb, tb)):
            if fails[pn] is not None and tt >= fails[pn]:
                return {"status": "topread"}
            if tt >= len(ys[pn]):
                return {"status": "range"}
        rows.append((m, ta, tb, ys[pa][ta], ys[pb][tb], (pa, ca), (pb, cb)))

    def at(m):
        return decide([r[1:] for r in rows if r[0] >= m], kmode)

    ok0, ch0 = at(0)
    lo, hi = 0, MMAX + 1  # find smallest m with consistent; at(MMAX+1) is empty -> consistent
    while lo < hi:
        mid = (lo + hi) // 2
        if at(mid)[0]:
            hi = mid
        else:
            lo = mid + 1
    ms = lo
    okm, chm = at(ms) if ms <= MMAX else (True, 0)
    return {"status": "ok", "mstar": ms, "checks": chm, "checks_m0": ch0}


def rules_streams(B, msgs):
    out = {}
    for rule in w.YRULES:
        out[rule] = w.y_streams(B, msgs, rule)
    return out


def run_eyes():
    msgs = w.load_messages()
    assert w.load_trigrams() == msgs
    H = w.hypotheses(w.atlas_pairs())
    EXT = {h: back_extent(p) for h, p in H.items()}
    res = {}
    for dname, B in w.decks().items():
        st = rules_streams(B, msgs)
        for rule in w.YRULES:
            start = w.start_of(*rule)
            ys, fails = st[rule]
            for kmode in ("const", "clock"):
                for hy, pairs in H.items():
                    res["%s|%s/%s|%s|%s" % (dname, rule[0], rule[1], kmode, hy)] = cell(pairs, EXT[hy], start, ys, fails, kmode)
    ext_summary = {h: {"pairs": len(p), "max_ext": max(EXT[h]), "ext_hist": [sum(1 for e in EXT[h] if e >= m) for m in (0, 1, 2, 4, 8, 11, 16, 24)]}
                   for h, p in H.items()}
    json.dump({"cells": res, "extents": ext_summary}, open(os.path.join(OUT, "deal_eyes.json"), "w"), indent=0)
    print("eye cells", len(res))


def run_decks():
    msgs = w.load_messages()
    H = w.hypotheses(w.atlas_pairs())
    EXT = {h: back_extent(p) for h, p in H.items()}
    rand = w.random_head_decks(w.decks()["D"], 99, 721)
    res = {}
    t0 = time.time()
    for di, B in enumerate(rand):
        st = rules_streams(B, msgs)
        for rule in w.YRULES:
            start = w.start_of(*rule)
            ys, fails = st[rule]
            for kmode in ("const", "clock"):
                for hy, pairs in H.items():
                    r = cell(pairs, EXT[hy], start, ys, fails, kmode)
                    res.setdefault("%s/%s|%s|%s" % (rule[0], rule[1], kmode, hy), []).append(
                        r.get("mstar", r["status"]))
        if di % 20 == 0:
            print("deck", di, round(time.time() - t0, 1), flush=True)
    json.dump(res, open(os.path.join(OUT, "deal_null_decks.json"), "w"))


def run_shuffle():
    msgs = w.load_messages()
    lengths = [len(m) for m in msgs]
    H = w.hypotheses(w.atlas_pairs())
    res = {}
    t0 = time.time()
    for dname, B in w.decks().items():
        st = rules_streams(B, msgs)
        for rule in w.YRULES:
            start = w.start_of(*rule)
            ys, fails = st[rule]
            for hy, pairs in H.items():
                rng = random.Random("7210|%s|%s/%s|%s" % (dname, rule[0], rule[1], hy))
                shuf = [shuffled_pairs(pairs, lengths, start, rng) for _ in range(99)]
                exts = [back_extent(sp) for sp in shuf]
                for kmode in ("const", "clock"):
                    res["%s|%s/%s|%s|%s" % (dname, rule[0], rule[1], kmode, hy)] = [
                        cell(sp, ex, start, ys, fails, kmode).get("mstar", "x") for sp, ex in zip(shuf, exts)]
            print(dname, rule, round(time.time() - t0, 1), flush=True)
    json.dump(res, open(os.path.join(OUT, "deal_null_shuffle.json"), "w"))


def soundness():
    """Synthetic rank streams satisfying a planted copy at m_true must give m* <= m_true; random streams are reported."""
    rng = random.Random(774)
    H = w.hypotheses(w.atlas_pairs())
    msgs = w.load_messages()
    lengths = [len(m) for m in msgs]
    fails = [None] * 9
    bad = 0
    tot = 0
    rand_m = []
    for hy in ["R13+R4", "P01-05", "P09-17", "P06-17+R", "P11"]:
        pairs = H[hy]
        ext = back_extent(pairs)
        for kmode in ("const", "clock"):
            for mtrue in (0, 1, 3, 8):
                for _ in range(10):
                    # plaintext letters: equal along copy classes; key per clock (or constant)
                    x = [[rng.randrange(27) for _ in range(L)] for L in lengths]
                    opening = [((0, c), (1, c)) for c in range(0, OPEN_E1W1 + 1)]  # E1/W1 common opening
                    for cl in w.classes(list(pairs) + opening):  # one letter per copy class
                        v = rng.randrange(27)
                        for p, c in cl:
                            x[p][c] = v
                    g = [rng.randrange(MOD) for _ in range(mtrue + 1)]
                    k = [rng.randrange(MOD) if kmode == "clock" else 5 for _ in range(200)]
                    ys = []
                    for p in range(9):
                        row = []
                        for c in range(1, lengths[p]):
                            v = x[p][c] + k[c - 1]
                            for j in range(1, mtrue + 1):
                                if c - j >= 0:
                                    v += g[j] * x[p][c - j]
                            row.append(v % MOD)
                        ys.append(row)
                    r = cell(pairs, ext, 1, ys, fails, kmode)
                    tot += 1
                    if r["mstar"] > mtrue:
                        # allowed only if copies were broken by chained imposition (checked by recomputation)
                        bad += 1
                    rys = [[rng.randrange(MOD) for _ in range(L - 1)] for L in lengths]
                    rand_m.append(cell(pairs, ext, 1, rys, fails, kmode)["mstar"])
    out = {"planted_cases": tot, "planted_mstar_above_true": bad, "random_streams_mstar_hist":
           {str(m): rand_m.count(m) for m in sorted(set(rand_m))}}
    json.dump(out, open(os.path.join(OUT, "deal_soundness.json"), "w"))
    print(out)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    {"eyes": run_eyes, "decks": run_decks, "shuffle": run_shuffle, "soundness": soundness}[sys.argv[1]]()
