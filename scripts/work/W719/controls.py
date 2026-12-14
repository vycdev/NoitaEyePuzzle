"""W719 controls (run before the eye data): exhaustive tiny books, planted bilingual encodings, faults, null.

python -I controls.py tiny|plants|null [args]
"""
import json
import random
import sys
import time
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w719lib as L  # noqa: E402
W = L.W
OUT = L.OUT
OUT.mkdir(exist_ok=True)


# ---------------------------------------------------------------- tiny exhaustive
def set_partitions(n):
    def rec(i, rgs, k):
        if i == n:
            yield list(rgs)
            return
        for c in range(k + 1):
            rgs.append(c)
            yield from rec(i + 1, rgs, max(k, c + 1))
            rgs.pop()
    yield from rec(0, [], 0)


def arc_count(Pset, a, b, N):
    return sum(1 for j in range((b - a) % N) if (a + j) % N in Pset)


def tiny_case(rng, N, sel, kind):
    part = [rng.randrange(max(1, N // 2)) for _ in range(N)]
    pools = {}
    for e, c in enumerate(part):
        pools.setdefault(c, set()).add(e)
    poolof = {e: pools[part[e]] for e in range(N)}
    ev = []
    nev = rng.randrange(N, 3 * N + 1)
    for z in range(nev):
        a, b = rng.randrange(N), rng.randrange(N)
        planted = kind == "planted" or (kind == "mixed" and z < nev - 2)
        if planted:
            Pb = poolof[b]
            m, o = len(Pb), arc_count(Pb, a, b, N)
            while True:
                par = rng.randrange(1, L.P) if sel == "draw" else rng.randrange(82)
                if L.fval(par, m, sel) == o:
                    break
        else:
            par = rng.randrange(1, L.P) if sel == "draw" else rng.randrange(82)
        ev.append((a, b, par))
    return [ev]


def tiny(ncases=300, seed=719):
    rng = random.Random(seed)
    tot = {"cases": 0, "valid_partitions": 0, "pair_checks": 0, "single_checks": 0, "cases_with_valid": 0,
           "min_pools_equal_lb": 0, "edges": 0, "forced": 0}
    t0 = time.time()
    parts_cache = {}
    for N in (6, 7, 8):
        parts_cache[N] = list(set_partitions(N))
        for sel in ("draw", "key"):
            for kind in ("planted", "random", "mixed"):
                for _ in range(ncases // 18 + 1):
                    events = tiny_case(rng, N, sel, kind)
                    res = L.analyse(events, sel, N=N, verify=True, cap=10**6)
                    cons = res["cons"]
                    vis = sorted(cons)
                    # brute single and pair decisions
                    for e in vis:
                        for m in range(2, N + 1):
                            others = [x for x in range(N) if x != e]
                            bf = any(all(arc_count(set(S) | {e}, a, e, N) == L.fval(par, m, sel) for a, par in cons[e])
                                     for S in combinations(others, m - 1))
                            assert bf == bool(res["single"][e][m]), ("tiny single", N, sel, e, m)
                            tot["single_checks"] += 1
                    for e1, e2 in combinations(vis, 2):
                        anym = False
                        for m in range(2, N + 1):
                            others = [x for x in range(N) if x not in (e1, e2)]
                            bf = any(all(arc_count(set(S) | {e1, e2}, a, e, N) == L.fval(par, m, sel)
                                         for e in (e1, e2) for a, par in cons[e])
                                     for S in combinations(others, m - 2))
                            mine = m in res["compat"].get((e1, e2), [])
                            if e1 in res["rest"] and e2 in res["rest"]:
                                assert bf == mine, ("tiny pair", N, sel, e1, e2, m)
                            else:
                                assert not bf, ("forced pair", N, sel, e1, e2, m)
                            anym |= bf
                            tot["pair_checks"] += 1
                        assert anym == (e2 not in res["adj"][e1]), ("edge", e1, e2)
                    # exhaustive partitions
                    best = None
                    nvalid = 0
                    for rgs in parts_cache[N]:
                        pools = {}
                        for e, c in enumerate(rgs):
                            pools.setdefault(c, set()).add(e)
                        ok = all(arc_count(pools[rgs[b]], a, b, N) == L.fval(par, len(pools[rgs[b]]), sel)
                                 for ev in events for a, b, par in ev)
                        if not ok:
                            continue
                        nvalid += 1
                        for e1, e2 in combinations(vis, 2):
                            if rgs[e1] == rgs[e2]:
                                assert e2 not in res["adj"][e1], "valid partition violates an edge"
                        used = len({rgs[e] for e in vis})
                        assert used >= res["lb_clique"], "bound above a valid partition"
                        best = used if best is None else min(best, used)
                    tot["cases"] += 1
                    tot["valid_partitions"] += nvalid
                    tot["cases_with_valid"] += nvalid > 0
                    tot["min_pools_equal_lb"] += best == res["lb_clique"]
                    tot["edges"] += res["edges"]
                    tot["forced"] += len(res["forced"])
    tot["seconds"] = round(time.time() - t0, 1)
    print(json.dumps(tot))
    (OUT / "controls_tiny.json").write_text(json.dumps(tot, indent=1))


# ---------------------------------------------------------------- planted encodings through W709's encoder
def encode_fault(st, letters, fault_t=None, rng=None):
    """W709 encode (book feedback) with an optional changed ordinal at event fault_t. Returns glyphs, ords, counts."""
    out, ords, counts = [], [], []
    prev = st.initial_prev()
    v = 0
    s = st.stop
    for t, x in enumerate(letters):
        Lst = [c for c in st.B if c != prev]
        shift = (st.k[t % len(st.k)] + v) % L.NB
        rb = [st.book[(i + shift) % L.NB] for i in range(L.NB)]
        copies = [i for i in range(L.NB) if rb[i] == x]
        if st.sel == "draw":
            s, q = W.draw_round(s, len(copies))
        else:
            q = st.k[t % len(st.k)] % len(copies)
        if t == fault_t:
            q = rng.choice([z for z in range(len(copies)) if z != q])
        i = copies[q]
        c = Lst[i]
        out.append(c)
        ords.append(q)
        counts.append(len(copies))
        v = (i + shift) % L.NB
        prev = c
    return out, ords, counts


def random_book(rng, lang, style):
    a = W.ALPHA[lang]
    if style == "freq":                       # Kalevala largest-remainder counts, positions shuffled
        b = list(W.allocation(lang, 82, "group"))
    else:                                     # unequal random counts with several one-copy letters
        n1 = rng.randrange(4, 10)
        ones = rng.sample(a, n1)
        rest = [c for c in a if c not in ones]
        b = list(ones) + rest
        while len(b) < 82:
            b.append(rng.choice(rest[: max(3, len(rest) // 2)] + rest))
    rng.shuffle(b)
    return "".join(b)


def plaintexts(rng, lang, lengths):
    name = ("kalevala_english_pg5186.txt", "kalevala_finnish_pg7000.txt")[lang]
    txt = W.normalize_text(W.dpath(name).read_text(encoding="utf-8"), W.ALPHA[lang])
    outs = []
    for n in lengths:
        st = rng.randrange(len(txt) - n - 1)
        outs.append(txt[st:st + n])
    return outs


def cells():
    out = []
    for deck in ("D9", "D"):
        for start in (1, 3):
            for word in L.KEYWORDS:
                for stop in L.STOPS[deck]:
                    out.append((deck, stop, start, word, "draw"))
                out.append((deck, None, start, word, "key"))
    return out


def cell_label(c):
    deck, stop, start, word, sel = c
    sl = {W.STOP9: "s9", W.STOP82: "s82", W.SINGLE: "single", None: "-"}[stop]
    return f"{deck}/{sl}/c{start}/{word}/{sel}"


def check_truth(res, book, lang):
    """Does the method's output respect the true book? Returns list of violations."""
    viol = []
    pools = {}
    for e, x in enumerate(book):
        pools.setdefault(x, set()).add(e)
    for e in res["forced"]:
        if len(pools[book[e]]) > 1:
            viol.append(("forced_but_multi", e))
    for x, Pp in pools.items():
        for e1, e2 in combinations(sorted(Pp), 2):
            if e1 in res["adj"] and e2 in res["adj"][e1]:
                viol.append(("edge_inside_pool", e1, e2))
    used = len({book[e] for e in res["cons"]})
    if res["lb_clique"] > used:
        viol.append(("bound_above_truth", res["lb_clique"], used))
    for A, (st, _) in res["colour"].items():
        if A >= len(pools) and st.startswith("excluded"):
            viol.append(("excluded_true_count", A))
    return viol


def plants(part=0, nparts=1, seed=719, faults=2):
    wires = W.load_wires()
    rng = random.Random(seed)
    allc = cells()
    rows = []
    t0 = time.time()
    for ci, c in enumerate(allc):
        if ci % nparts != part:
            continue
        deck, stop, start, word, sel = c
        for lang in (0, 1):
            for style in (("freq", "ones")[(ci + lang) % 2],):
                crng = random.Random(f"{seed}-{ci}-{lang}-{style}")
                st = W.Setting(deck, stop, start, lang, "group", word, "book", sel)
                st.book = random_book(crng, lang, style)
                lens = [len(w) - start for w in wires]
                texts = plaintexts(crng, lang, lens)
                panels = []
                wraps = singles = 0
                for txt in texts:
                    g, o, cn = encode_fault(st, txt)
                    assert g == W.encode(st, txt)       # identical to W709's own encoder
                    panels.append(g)
                    singles += sum(1 for z in cn if z == 1)
                ev = L.cell_events(st.B, st.k, sel, stop, st.initial_prev(), panels)
                for pe in ev:
                    wraps += sum(1 for a, b, _ in pe if a > b)
                # the event b's must reproduce the plaintext letters through the true book
                for pe, txt in zip(ev, texts):
                    assert "".join(st.book[b] for _, b, _ in pe) == txt
                res = L.analyse(ev, sel, verify=True)
                viol = check_truth(res, st.book, lang)
                nletters = len(set(st.book))
                row = dict(cell=cell_label(c), lang=W.LANGS[lang], style=style, letters=nletters,
                           visited=res["visited"], forced=len(res["forced"]), edges=res["edges"],
                           lb=res["lb_clique"], colour={A: v[0] for A, v in res["colour"].items()},
                           pair_instances=res["pair_instances"], wraps=wraps, singleton_events=singles,
                           violations=len(viol))
                assert not viol, (row, viol[:5])
                # faults: one changed ordinal in one panel
                flagged = 0
                for f in range(faults):
                    fr = random.Random(f"{seed}-{ci}-{lang}-{style}-f{f}")
                    pi = fr.randrange(9)
                    txt = texts[pi]
                    cand = [t for t in range(len(txt)) if st.book.count(txt[t]) > 1]
                    ft = fr.choice(cand)
                    g2, _, _ = encode_fault(st, txt, ft, fr)
                    panels2 = panels[:pi] + [g2] + panels[pi + 1:]
                    ev2 = L.cell_events(st.B, st.k, sel, stop, st.initial_prev(), panels2)
                    res2 = L.analyse(ev2, sel, verify=False)
                    flagged += bool(check_truth(res2, st.book, lang))
                row["faults_flagged"] = f"{flagged}/{faults}"
                rows.append(row)
        print(ci, cell_label(c), round(time.time() - t0, 1), rows[-1]["lb"], rows[-1]["faults_flagged"], flush=True)
    (OUT / f"controls_plants_{part}.json").write_text(json.dumps(rows, indent=0))


def null(part=0, nparts=1, seed=719, reps=2):
    wires = W.load_wires()
    rows = []
    for ci, c in enumerate(cells()):
        if ci % nparts != part:
            continue
        deck, stop, start, word, sel = c
        st = W.Setting(deck, stop, start, 0, "group", word, "book", sel)
        for r in range(reps):
            rng = random.Random(f"{seed}-null-{ci}-{r}")
            panels = []
            for w in wires:
                prev = st.initial_prev()
                g = []
                for _ in range(len(w) - start):
                    x = rng.choice([z for z in range(83) if z != prev])
                    g.append(x)
                    prev = x
                panels.append(g)
            ev = L.cell_events(st.B, st.k, sel, stop, st.initial_prev(), panels)
            res = L.analyse(ev, sel, verify=False)
            rows.append(dict(cell=cell_label(c), rep=r, visited=res["visited"], forced=len(res["forced"]),
                             lb=res["lb_clique"], colour={A: v[0] for A, v in res["colour"].items()}))
    (OUT / f"controls_null_{part}.json").write_text(json.dumps(rows, indent=0))
    print("null rows", len(rows))


if __name__ == "__main__":
    what = sys.argv[1]
    args = [int(x) for x in sys.argv[2:]]
    {"tiny": tiny, "plants": plants, "null": null}[what](*args)
