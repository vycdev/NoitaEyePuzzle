"""Eye analysis: named stops, forward/reverse agreement, scalar rechecks, stages 2-3 on all kept phases."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, random, time
import w764lib as L, scanrun as S, stage2np as SN
from scan_cell import event_set

OUT = os.environ.get("W764_OUT", ".")
AS = (27, 30, 37)

def stage23(cons, dr, sampler, fq, quick=None):
    """Return per-A decision strings for one phase."""
    res = {}
    need = [A for A in AS if fq < A]
    for A in AS:
        if A not in need:
            res[A] = "stage1"
    if not need:
        return res, None
    s2 = L.stage2_multi(cons, dr, sampler, tuple(need))
    info = {}
    for A in need:
        r = s2[A]
        if quick is not None:
            assert set(quick) <= set(r["forced"]), "quick test unsound"
        info[A] = {"forced": len(r["forced"]), "frac": float(r["frac"])}
        if r["excluded"]:
            res[A] = "stage2"
            continue
        s3, _, _ = L.stage3(cons, dr, sampler, A, r, verify=True)
        info[A]["stage3"] = s3
        res[A] = "stage3_" + s3["status"]
    return res, info

def prefix_exclusion(ev, sig, sampler, A):
    """Smallest clock T' such that the events with t < T' already exclude at A by stage 2 (descriptive)."""
    T = L.tmax(ev)
    for Tp in range(1, T + 1):
        cons = L.by_entry([[x for x in e if x[0] < Tp] for e in ev])
        dr = L.draws(sig, Tp)
        if L.stage2_multi(cons, dr, sampler, (A,), verify=False)[A]["excluded"]:
            return Tp
    return None

def main(kind="eye", cells=("D9c1", "D9c3", "Dc1", "Dc3"), named=True, both_dirs=True, tag="eye"):
    rng = random.Random(76403)
    report = {"cells": {}}
    t0 = time.time()
    for cell in cells:
        ev, meta = event_set(kind, cell)
        cons = L.by_entry(ev); T = L.tmax(ev)
        rep = {"meta": {k: v for k, v in meta.items() if k not in ("B", "book")}, "T": T, "visited": len(cons),
               "distinct_constraints": sum(len(v) for v in cons.values()), "events": sum(len(e) for e in ev)}
        # ---- named stops
        if named and kind == "eye":
            deck = meta["deck"]
            nm = []
            for d, sig in L.NAMED:
                if d != deck:
                    continue
                dr = L.draws(sig, T)
                q = L.quick_forced(cons, dr)
                for samp in ("R", "F"):
                    dec, info = stage23(cons, dr, samp, len(q), q)
                    s2 = L.stage2_multi(cons, dr, samp, AS, verify=True)
                    nm.append({"stop": sig, "sampler": samp, "quick_forced": len(q),
                               "exact_forced": {A: len(s2[A]["forced"]) for A in AS},
                               "frac_bound": {A: float(s2[A]["frac"]) for A in AS},
                               "decision": dec, "info": info,
                               "prefix_clock_excluded": {A: prefix_exclusion(ev, sig, samp, A) for A in AS}})
            rep["named"] = nm
        # ---- scans
        f0 = json.load(open(os.path.join(OUT, f"scan_{kind}_{cell}_0.json")))
        if both_dirs:
            f1 = json.load(open(os.path.join(OUT, f"scan_{kind}_{cell}_1.json")))
            assert f0["hist"] == f1["hist"] and f0["kept"] == f1["kept"], "forward/reverse disagree"
            rep["reverse_secs"] = f1["secs"]
        h = f0["hist"]
        assert sum(h) == S.P - 1 and f0["overflow"] == 0
        rep.update(forward_secs=f0["secs"], phases=sum(h), min_Fq=next(i for i, c in enumerate(h) if c),
                   below={A: sum(h[:A]) for A in AS}, hist=h)
        kept = f0["kept"]
        # ---- scalar recheck of kept phases (all if <= 3000, else a random 3000)
        chk = kept if len(kept) <= 3000 else rng.sample(kept, 3000)
        for k, sig, c in chk:
            assert sig == pow(L.G, k, L.P) and S.scalar_fq(cons, sig, T=T) == c
        rep["kept_scalar_checked"] = len(chk)
        # ---- packed windows on this event set vs scalar (random places + orbit ends)
        if kind == "eye":
            nwin, bad = 0, 0
            starts = [rng.randrange(S.P - 1 - 200) for _ in range(40)] + [0, S.P - 1 - 130]
            for k0 in starts:
                for d in (0, 1):
                    r = S.run(cons, T, d, k0, k0 + 130, 83, 1 << 22)
                    for k, sig, c in r["kept"]:
                        bad += (S.scalar_fq(cons, sig, T=T) != c); nwin += 1
            assert bad == 0
            rep["window_scalar_checked"] = nwin
        # ---- stage 2 on every kept phase: two vectorized formulations (asserted equal inside run_cell)
        res, _ = SN.run_cell(cons, kept)
        dec_count, mins, survivors, near = {}, {}, [], 0
        for (samp, A), r in res.items():
            n1 = n2 = 0
            todo = []
            for j in range(len(r["k"])):
                if r["Fq"][j] >= A:
                    n1 += 1
                    continue
                fr = r["frac"][j]
                mins[f"{samp}/{A}"] = min(mins.get(f"{samp}/{A}", 99.0), fr)
                if abs(fr - A) < 1e-6:
                    near += 1
                    todo.append(j)          # decide exactly below
                elif fr > A:
                    n2 += 1
                else:
                    todo.append(j)
            n3 = {}
            for j in todo:
                sig = r["sigma"][j]; dr = L.draws(sig, T)
                s2 = L.stage2_multi(cons, dr, samp, (A,), verify=True)[A]
                if s2["excluded"]:
                    n2 += 1
                    continue
                s3, _, _ = L.stage3(cons, dr, samp, A, s2, verify=True)
                n3[s3["status"]] = n3.get(s3["status"], 0) + 1
                if "excluded" not in s3["status"]:
                    survivors.append({"k": r["k"][j], "sigma": sig, "sampler": samp, "A": A, "stage3": s3,
                                      "forced": len(s2["forced"]), "frac": float(s2["frac"])})
            dec_count[f"{samp}/{A}"] = {"stage1": n1, "stage2": n2, "stage3": n3}
        # ---- scalar stage-2 recheck on a sample of kept phases
        samp_chk = rng.sample(range(len(kept)), min(150, len(kept)))
        for j in samp_chk:
            k, sig, c = kept[j]; dr = L.draws(sig, T)
            for samp in ("R", "F"):
                s2 = L.stage2_multi(cons, dr, samp, AS, verify=True)
                for A in AS:
                    assert res[(samp, A)]["forced"][j] == len(s2[A]["forced"])
                    assert abs(res[(samp, A)]["frac"][j] - float(s2[A]["frac"])) < 1e-9
        rep.update(decisions=dec_count, min_frac_bound_on_kept=mins, survivors=survivors,
                   stage2_scalar_rechecked=len(samp_chk), near_threshold_exact=near)
        # frac-bound histogram (descriptive) on kept phases, R and F at 37
        for samp in ("R", "F"):
            fr = sorted(res[(samp, 37)]["frac"])
            rep[f"frac37_{samp}_quantiles"] = [fr[int(q * (len(fr) - 1))] for q in (0, .001, .01, .1, .5)] if fr else []
        report["cells"][cell] = rep
        print(cell, "min Fq", rep["min_Fq"], "kept", len(kept), "decisions", dec_count, "survivors", len(survivors), "minfrac", mins,
              "%.0fs" % (time.time() - t0), flush=True)
    json.dump(report, open(os.path.join(OUT, f"{tag}_cells.json"), "w"), indent=1, default=str)

if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        main()
    else:
        main(kind=a[0], cells=tuple(a[1].split(",")), named=(a[0] == "eye"), both_dirs=(a[2] == "2"), tag=a[3])
