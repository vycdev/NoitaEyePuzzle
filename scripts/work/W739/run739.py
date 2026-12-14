"""W739 pipeline: local excerpt scans (E1 24, E4 20), joins, extensions to 40/64 (I1), for the full book
or the restricted 512-start menu, on the eyes, plants or comparison decks."""
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W715"))  # repository layout
sys.path.insert(0, str(Path(__file__).resolve().parent))
import w715lib as L  # noqa: E402
import w739lib as K  # noqa: E402

BOOKS = {"EN": ("kalevala_english_pg5186.txt", 27), "FI": ("kalevala_finnish_pg7000.txt", 30)}
BASE = {"E1": 24, "E4": 20}
PIDX = {"E1": 0, "E4": 6}
TIERS = (None, (24, 20), (40, 40), (64, 64))
JOIN_CAP = 2_000_000
TRANS_CAP = 2_000_000


def load_books():
    out = {}
    for b, (fn, A) in BOOKS.items():
        txt = L.norm_text(L.ROOT / "data/reference_texts" / fn, A)
        n = len(txt)
        starts = [i for i in range(n) if (i == 0 or txt[i - 1] == A - 1) and txt[i] != A - 1 and i + 64 <= n]
        cen = [i for i in starts if 0.1 * n <= i < 0.9 * n]
        N = len(cen)
        restr = [cen[(i * (N - 1)) // 511] for i in range(512)]
        out[b] = {"txt": txt, "A": A, "starts": starts, "restricted": restr, "T": n, "Ncentral": N}
    return out


def null_deck(B, pri):
    fixed = {B.index(66), B.index(5)}
    free = sorted(i for i in range(74) if i not in fixed)
    order = [i for i in pri if i not in fixed]
    nb = list(B)
    for slot, src in zip(free, order):
        nb[slot] = B[src]
    assert sorted(nb) == list(range(83)) and nb[74:] == B[74:]
    assert nb.index(66) == B.index(66) and nb.index(5) == B.index(5)
    return nb


def make_cells(dk):
    out = []
    for dn in ("D", "D9"):
        for fr in ("c1", "c3"):
            for up in ("add", "mul"):
                for zm in ("gl", "sl"):
                    out.append(L.Cell(dk[dn], L.STOPS[dn], fr, up, zm, f"{dn}/{fr}/{up}/{zm}"))
    return out


def panel_tables(cell, wires):
    """per panel name -> (T table on body[:64], body, prev0)"""
    out = {}
    for p, i in PIDX.items():
        pre, body, prev0 = cell.frame_split(wires[i])
        out[p] = (K.table(cell, body, prev0), body, prev0)
    return out


def local_scan(txt, A, starts, T, nbase, keep_hist=True):
    """returns dict: survivors {start: local tier info}, histogram of first-fail index (cycle/collide),
    reasons count, max first-fail."""
    hist = {}; reasons = {}; surv = {}; mx = 0
    trans_counter = [0]
    for st in starts:
        f, why, uf = K.first_fail(txt, st, 64, T, A)
        if keep_hist:
            hist[f] = hist.get(f, 0) + 1
        if f > mx:
            mx = f
        if f < nbase:
            reasons[why] = reasons.get(why, 0) + 1
            continue
        # translation check at base (and 40, 64 if reached)
        info = {"ff": f}
        for n in (nbase, 40, 64):
            if f < n:
                info[n] = False; continue
            eqs, ft, _ = K.equations(txt, st, n, T, A)
            assert ft is None
            ok, why2, _, _ = K.system_ok([eqs], A, counter=trans_counter, cap=TRANS_CAP)
            info[n] = ok
        if info[nbase]:
            surv[st] = info
        else:
            reasons["translate"] = reasons.get("translate", 0) + 1
    return {"surv": surv, "hist": hist, "reasons": reasons, "max": mx, "trans_branches": trans_counter[0]}


def joint(txt, A, s1, s4, T1, T4, cap=JOIN_CAP, prefilter=True):
    """join E1 survivors with E4 survivors; extend at the same offsets. returns tier counts, best tier,
    tier-3 pairs, join trials, capped flag."""
    trials = 0; best = 0; counts = [0, 0, 0, 0]; pairs3 = []; tierpairs = {1: [], 2: [], 3: []}
    trans_counter = [0]
    capped = False
    eqc = {}

    def eqs(side, st, n):
        key = (side, st, n)
        if key not in eqc:
            T = T1 if side == 1 else T4
            e, ft, _ = K.equations(txt, st, n, T, A)
            eqc[key] = None if ft is not None else e
        return eqc[key]

    # exact necessary-condition prefilter on the key-digit-0 component: every symbol x tied to N_0 has a
    # fixed value X(x) + k[0]; two systems must agree on shared symbols and not give one value to two symbols.
    def n0map(side, st):
        T = T1 if side == 1 else T4
        n = TIERS[1][0] if side == 1 else TIERS[1][1]
        e = eqs(side, st, n)
        uf = K.UF(A, K.WCAP, K.M82)
        for (x, j, a) in e:
            assert uf.add(x, A + j, a) == 0
        r0, o0 = uf.find(A + 0)
        mp = {}
        for x in uf.touched:
            r, o = uf.find(x)
            if r == r0:
                mp[x] = (o - o0) % K.M82
        return mp

    probes = 0
    if prefilter and s1 and s4:
        m4 = {b: n0map(4, b) for b in s4}
        first4 = {b: txt[b] for b in s4}
        a40 = T4[0][0][0]
        bucket = {}
        for b in s4:
            assert m4[b][first4[b]] == a40
            bucket.setdefault(first4[b], []).append(b)
        cand = {}
        for a in s1:
            m1 = n0map(1, a)
            inv1 = {v: x for x, v in m1.items()}
            zs = inv1.get(a40)
            if zs is not None:
                pool = bucket.get(zs, [])
            else:
                pool = [b for y, lst in bucket.items() if y not in m1 for b in lst]
            keep = []
            for b in pool:
                probes += 1
                good = True
                for x, v in m4[b].items():
                    w = m1.get(x)
                    if w is not None and w != v:
                        good = False; break
                    s = inv1.get(v)
                    if s is not None and s != x:
                        good = False; break
                if good:
                    keep.append(b)
            cand[a] = sorted(keep)
    else:
        cand = {a: s4 for a in s1}

    try:
        for a in s1:
            for b in cand[a]:
                tier = 0
                for ti in (1, 2, 3):
                    n1, n4 = TIERS[ti]
                    e1 = eqs(1, a, n1); e4 = eqs(4, b, n4)
                    if e1 is None or e4 is None:
                        break
                    trials += 1
                    if trials > cap:
                        raise K.Cap()
                    ok, _, _, _ = K.system_ok([e1, e4], A, counter=trans_counter, cap=TRANS_CAP)
                    if not ok:
                        break
                    tier = ti
                if tier:
                    counts[tier] += 1
                    tierpairs[tier].append((a, b))
                best = max(best, tier)
    except K.Cap:
        capped = True
    return {"best": best, "counts": counts, "pairs": tierpairs, "trials": trials, "capped": capped,
            "trans_branches": trans_counter[0], "probes": probes}


def run_cell(cell, wires, books, which="restricted", keep_hist=True, prefilter=True):
    tabs = panel_tables(cell, wires)
    res = {}
    for b, bk in books.items():
        starts = bk[which] if isinstance(which, str) else which[b]
        txt, A = bk["txt"], bk["A"]
        loc = {}
        for p in ("E1", "E4"):
            loc[p] = local_scan(txt, A, starts, tabs[p][0], BASE[p], keep_hist)
        j = joint(txt, A, sorted(loc["E1"]["surv"]), sorted(loc["E4"]["surv"]), tabs["E1"][0], tabs["E4"][0],
                  prefilter=prefilter)
        res[b] = {"local": loc, "joint": j}
    return res


def summarize_local(loc):
    s = loc["surv"]
    return {"base": len(s), "loc40": sum(1 for v in s.values() if v.get(40)),
            "loc64": sum(1 for v in s.values() if v.get(64)), "max_ff": loc["max"],
            "reasons": loc["reasons"], "trans_branches": loc["trans_branches"]}


if __name__ == "__main__":
    t0 = time.time()
    books = load_books()
    print({b: (v["T"], len(v["starts"]), v["Ncentral"]) for b, v in books.items()})
    wires = L.load(); dk = L.decks()
    cells = make_cells(dk)
    c = cells[0]
    r = run_cell(c, wires, books, "restricted")
    print(c.name, {b: (summarize_local(v["local"]["E1"]), summarize_local(v["local"]["E4"]), v["joint"]["best"])
                   for b, v in r.items()}, time.time() - t0)
