"""W739 eye runs: restricted menu (eyes), full books (eyes), 199-deck null on the restricted menu.
usage: python eyerun739.py restricted|full|null"""
import json
import random
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W715"))  # repository layout
sys.path.insert(0, str(Path(__file__).resolve().parent))
import w715lib as L  # noqa: E402
import w739lib as K  # noqa: E402
import indep739 as I  # noqa: E402
import replay715 as R  # noqa: E402
import run739 as RUN  # noqa: E402

_P = Path(__file__).resolve().parents
OUT = _P[1] / "out" if (_P[1] / "mirror").exists() else _P[3] / "results/work/W739"


def rejoin_flags(cell, txt, A, st):
    """E1 excerpt spaces at c36/c37 and c28/c29 (body index = c - 1 at frame c1, c - 3 at frame c3)."""
    off = 1 if cell.frame == "c1" else 3
    sp = A - 1
    f = lambda c: txt[st + c - off] == sp
    return {"c36or37": f(36) or f(37), "c28or29": f(28) or f(29)}


def i2_local(m, body, prev0, txt, st, n, A):
    e, ft = I.excerpt_eqs(m, body, prev0, txt, st, n, A)
    return (ft is None) and I.consistent(e, 82)[0]


def i2_joint(m, tabs, txt, A, a, b, n1, n4):
    e1, f1 = I.excerpt_eqs(m, tabs["E1"][1], tabs["E1"][2], txt, a, n1, A)
    e4, f4 = I.excerpt_eqs(m, tabs["E4"][1], tabs["E4"][2], txt, b, n4, A)
    return f1 is None and f4 is None and I.consistent(e1 + e4, 82)[0]


def eye_menu(which):
    t0 = time.time()
    wires = L.load(); dk = L.decks(); books = RUN.load_books()
    cells = RUN.make_cells(dk)
    out = {"which": which, "cells": []}
    rng = random.Random(739)
    sample_dis = 0; sample_n = 0; surv_dis = 0; surv_n = 0
    for cell in cells:
        m = R.Machine(cell.B, cell.stop, cell.upd, cell.zmode)
        tabs = RUN.panel_tables(cell, wires)
        r = RUN.run_cell(cell, wires, books, which)
        crec = {"cell": cell.name}
        for b, v in r.items():
            bk = books[b]; txt, A = bk["txt"], bk["A"]
            starts = bk[which]
            loc = {p: RUN.summarize_local(v["local"][p]) for p in ("E1", "E4")}
            hist = {p: v["local"][p]["hist"] for p in ("E1", "E4")}
            j = v["joint"]
            # I2 checks: every local survivor (base and its extensions), every joint pair at each tier reached
            for p in ("E1", "E4"):
                T, body, prev0 = tabs[p]
                for st, info in v["local"][p]["surv"].items():
                    for n in (RUN.BASE[p], 40, 64):
                        d2 = i2_local(m, body, prev0, txt, st, n, A)
                        surv_n += 1; surv_dis += (d2 != bool(info[n]))
            for tier in (1, 2, 3):
                for (a, bb) in j["pairs"][tier]:
                    for ti in range(1, 4):
                        n1, n4 = RUN.TIERS[ti]
                        d2 = i2_joint(m, tabs, txt, A, a, bb, n1, n4)
                        surv_n += 1; surv_dis += (d2 != (ti <= tier))
            # I2 on every restricted decision, or on a random sample of the full book
            if which == "restricted":
                chk = [(p, st) for p in ("E1", "E4") for st in starts]
            else:
                chk = [(rng.choice(("E1", "E4")), rng.choice(starts)) for _ in range(625)]
            for p, st in chk:
                T, body, prev0 = tabs[p]
                n = RUN.BASE[p]
                d2 = i2_local(m, body, prev0, txt, st, n, A)
                sample_n += 1; sample_dis += (d2 != (st in v["local"][p]["surv"]))
            pairs = {t: j["pairs"][t] for t in (1, 2, 3)}
            rj = {}
            for t in (2, 3):
                rj[t] = [rejoin_flags(cell, txt, A, a) for (a, _) in pairs[t]]
            # local E1 survivors at 40/64 rejoin flags
            l64 = [st for st, info in v["local"]["E1"]["surv"].items() if info.get(64)]
            crec[b] = {"local": loc, "hist_max": {p: max(hist[p]) if hist[p] else None for p in hist},
                       "hist": hist if which == "restricted" else
                       {p: {str(k2): c for k2, c in sorted(hist[p].items())} for p in hist},
                       "joint_best": j["best"], "joint_counts": j["counts"], "joint_trials": j["trials"],
                       "joint_capped": j["capped"], "pairs": {t: pairs[t][:50] for t in pairs},
                       "rejoin": rj, "E1_local64": l64[:50],
                       "E1_local64_rejoin": [rejoin_flags(cell, txt, A, st) for st in l64[:50]]}
        out["cells"].append(crec)
        print(cell.name, {b: (crec[b]["local"]["E1"]["base"], crec[b]["local"]["E4"]["base"],
                              crec[b]["local"]["E1"]["max_ff"], crec[b]["local"]["E4"]["max_ff"],
                              crec[b]["joint_best"], crec[b]["joint_counts"]) for b in books},
              round(time.time() - t0, 1), flush=True)
    out["I2_sample"] = [sample_n, sample_dis]
    out["I2_survivors"] = [surv_n, surv_dis]
    out["score"] = max(c[b]["joint_best"] for c in out["cells"] for b in books)
    out["sec"] = round(time.time() - t0, 1)
    (OUT / f"eye_{which}.json").write_text(json.dumps(out, default=str))
    print("DONE", which, "score", out["score"], "I2", out["I2_sample"], out["I2_survivors"], out["sec"])


_G = {}


def _init():
    _G["wires"] = L.load(); _G["dk"] = L.decks(); _G["books"] = RUN.load_books()


def null_one(args):
    r, pri = args
    dk = {n: RUN.null_deck(_G["dk"][n], pri) for n in ("D", "D9")}
    cells = RUN.make_cells(dk)
    best = 0; per = []; lmax = 0; caps = 0; nsurv = [0, 0]
    for cell in cells:
        res = RUN.run_cell(cell, _G["wires"], _G["books"], "restricted", keep_hist=False)
        for b, v in res.items():
            best = max(best, v["joint"]["best"]); caps += v["joint"]["capped"]
            lmax = max(lmax, v["local"]["E1"]["max"], v["local"]["E4"]["max"])
            nsurv[0] += len(v["local"]["E1"]["surv"]); nsurv[1] += len(v["local"]["E4"]["surv"])
            per.append(v["joint"]["best"])
    return {"r": r, "score": best, "caps": caps, "local_max_ff": lmax, "local_surv": nsurv,
            "cells_with_tier": sum(1 for x in per if x)}


def null():
    t0 = time.time()
    rng = random.Random(739)
    jobs = []
    for r in range(199):
        pri = list(range(74)); rng.shuffle(pri); jobs.append((r, pri))
    res = []
    with Pool(1, initializer=_init) as pool:
        for x in pool.imap(null_one, jobs):
            res.append(x)
            if len(res) % 10 == 0:
                print(len(res), round(time.time() - t0, 1), flush=True)
    (OUT / "null.json").write_text(json.dumps({"rows": res, "sec": round(time.time() - t0, 1)}))
    sc = [x["score"] for x in res]
    print("DONE null", {s: sc.count(s) for s in set(sc)}, round(time.time() - t0, 1))


if __name__ == "__main__":
    if sys.argv[1] in ("restricted", "starts"):
        eye_menu(sys.argv[1])
    elif sys.argv[1] == "null":
        null()
