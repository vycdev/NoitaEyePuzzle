"""W690 eye run: forced traces, family feasibility and fixed literal readings over the declared menu.
python -I run.py <workdir>"""
import json
import random
import sys
import time

import numpy as np

WD = sys.argv[1] if len(sys.argv) > 1 else "."
sys.path.insert(0, WD)
import w690lib as L  # noqa: E402

t0 = time.time()
vals = L.load_messages(WD + "/messages.json", WD + "/trigrams.csv")
km = L.key_material()
h_all, jj_all, valid = L.all_rows()
nrows = len(h_all)
ar = np.arange(nrows)
rng = random.Random(690)
TOP = 30

summary = dict(menu={}, feasibility=[], combos=[], literal={}, crosscheck={})
W_hist = {m: np.zeros(L.N + 1, dtype=np.int64) for m in ("gather", "scatter")}
best_lit = {(m, a): [] for m in ("gather", "scatter") for a in ("EN", "FI")}
complete_panels = []
lit_keys = {(m, a): set() for m in ("gather", "scatter") for a in ("EN", "FI")}
incomplete_banks = {(m, a): 0 for m in ("gather", "scatter") for a in ("EN", "FI")}
lit_settings = {(m, a): 0 for m in ("gather", "scatter") for a in ("EN", "FI")}
trace_keys = {m: set() for m in ("gather", "scatter")}
xcheck = dict(settings=0, panels=0, mismatches=0)
minW = {}

for mode in ("gather", "scatter"):
    for xname in ("D9", "D"):
        k = km[xname]
        for d, dname in ((1, "left"), (-1, "right")):
            for form in L.FORMS:
                PU, PV = L.form_perm(k["U"], form), L.form_perm(k["V"], form)
                MU, MV = L.slot_map(PU, mode), L.slot_map(PV, mode)
                # landing maps, pair legality data and fixed banks (independent of start)
                gs = {}
                tables = {}
                for alpha_name, alpha in (("EN", L.EN), ("FI", L.FI)):
                    tab = np.full((nrows, L.N), -1, dtype=np.int16)
                    ok = np.zeros(nrows, dtype=bool)
                    for r in np.nonzero(valid)[0]:
                        hh, jx = int(h_all[r]), int(jj_all[r])
                        g = gs.get(r)
                        if g is None:
                            g = gs[r] = L.landing(d, hh, jx, MU, MV)
                        bank = L.fixed_bank(alpha, hh, jx, k["U"], g)
                        if bank is None:
                            continue
                        ok[r] = True
                        tab[r, bank] = np.arange(len(alpha))
                    tables[alpha_name] = (tab, ok)
                for start in (1, 3):
                    bodies = [v[start:] for v in vals]
                    tr = L.forced_traces(bodies, k["X"], d, MU, MV, h_all, jj_all)
                    # union width
                    seen = np.zeros((nrows, L.N), dtype=bool)
                    for R in tr:
                        seen[ar[:, None], R] = True
                    seen[ar, h_all] = True
                    jv = jj_all < L.N
                    seen[np.nonzero(jv)[0], jj_all[jv]] = True
                    W = seen.sum(1)
                    Wv = W[valid]
                    W_hist[mode] += np.bincount(Wv, minlength=L.N + 1)
                    # per-panel prefixes within width A (h, j counted from the start)
                    Lp = {27: [], 30: []}
                    for R in tr:
                        s2 = np.zeros((nrows, L.N), dtype=bool)
                        s2[ar, h_all] = True
                        s2[np.nonzero(jv)[0], jj_all[jv]] = True
                        cnt = s2.sum(1)
                        l27 = np.zeros(nrows, dtype=np.int64)
                        l30 = np.zeros(nrows, dtype=np.int64)
                        for t in range(R.shape[1]):
                            col = R[:, t]
                            cnt += ~s2[ar, col]
                            s2[ar, col] = True
                            l27 += cnt <= 27
                            l30 += cnt <= 30
                        Lp[27].append(l27)
                        Lp[30].append(l30)
                    L27 = np.stack(Lp[27], 1)
                    L30 = np.stack(Lp[30], 1)
                    # feasibility on W <= 30
                    npass = {27: 0, 30: 0}
                    for r in np.nonzero(valid & (W <= 30))[0]:
                        hh, jx = int(h_all[r]), int(jj_all[r])
                        g = gs[r]
                        F = list(np.nonzero(seen[r])[0])
                        for A in (27, 30):
                            if W[r] <= A and L.extendable(F, g, A)[0]:
                                npass[A] += 1
                                summary["feasibility"].append(dict(mode=mode, deck=xname, start=start, dir=dname,
                                                                   form=form, h=hh, j=jx, A=A, W=int(W[r])))
                    # distinct traces (aliases)
                    cat = np.ascontiguousarray(np.concatenate(tr, 1)[valid])
                    for row in cat.view(np.dtype((np.void, cat.shape[1]))).ravel():
                        trace_keys[mode].add((xname, start, dname, row.tobytes()))
                    vi = np.nonzero(valid)[0]
                    imin = vi[np.argmin(W[vi])]
                    combo = dict(mode=mode, deck=xname, start=start, dir=dname, form=form,
                                 W_min=int(W[imin]), W_min_h=int(h_all[imin]),
                                 W_min_j=None if jj_all[imin] == L.N else int(jj_all[imin]),
                                 W_median=float(np.median(W[vi])), W_max=int(W[vi].max()),
                                 L27_max=int(L27[vi].max()), L30_max=int(L30[vi].max()),
                                 L27_max_panel=L.NAMES[int(np.argmax(L27[vi].max(0)))],
                                 pass27=npass[27], pass30=npass[30])
                    summary["combos"].append(combo)
                    # literal readings
                    for alpha_name, alpha in (("EN", L.EN), ("FI", L.FI)):
                        tab, ok = tables[alpha_name]
                        rows = np.nonzero(valid & ok)[0]
                        incomplete_banks[(mode, alpha_name)] += int((valid & ~ok).sum())
                        lit_settings[(mode, alpha_name)] += int(rows.size)
                        prefs = []
                        decs = []
                        for R in tr:
                            dec = tab[rows[:, None], R[rows]]
                            good = dec >= 0
                            pref = np.where(good.all(1), R.shape[1], np.argmin(good, 1))
                            prefs.append(pref)
                            decs.append(dec)
                        P = np.stack(prefs, 1)
                        for ii, r in enumerate(rows):
                            key = tuple(decs[b][ii, :P[ii, b]].tobytes() for b in range(9))
                            lit_keys[(mode, alpha_name)].add(key)
                        full = P == np.array([len(b) for b in bodies])[None, :]
                        for ii, b in zip(*np.nonzero(full)):
                            complete_panels.append(dict(mode=mode, deck=xname, start=start, dir=dname, form=form,
                                                        h=int(h_all[rows[ii]]), j=int(jj_all[rows[ii]]),
                                                        alphabet=alpha_name, panel=L.NAMES[b]))
                        mx = P.max(1)
                        tot = P.sum(1)
                        lst = best_lit[(mode, alpha_name)]
                        for ii in np.argsort(-mx)[:TOP].tolist() + np.argsort(-tot)[:TOP].tolist():
                            r = rows[ii]
                            text = ["".join(alpha[x] for x in decs[b][ii, :P[ii, b]]) for b in range(9)]
                            fail = [None if P[ii, b] == len(bodies[b]) else
                                    dict(pos=int(P[ii, b]) + start, card=int(bodies[b][P[ii, b]]),
                                         site=int(tr[b][r, P[ii, b]])) for b in range(9)]
                            lst.append(dict(mode=mode, deck=xname, start=start, dir=dname, form=form,
                                            h=int(h_all[r]), j=None if jj_all[r] == L.N else int(jj_all[r]),
                                            max_prefix=int(mx[ii]), total_prefix=int(tot[ii]),
                                            prefixes=[int(x) for x in P[ii]], text=text, first_failure=fail))
                        lst.sort(key=lambda e: (-e["max_prefix"], -e["total_prefix"]))
                        # dedupe identical outputs, keep TOP*3
                        seen_txt, kept = set(), []
                        for e in lst:
                            kk = tuple(e["text"])
                            if kk in seen_txt:
                                continue
                            seen_txt.add(kk)
                            kept.append(e)
                        best_lit[(mode, alpha_name)] = kept[:TOP * 3]
                    # trace cross-check against the physical deck on a random sample
                    for r in rng.sample(list(np.nonzero(valid)[0]), 32):
                        phys = L.physical_run(k["X"], d == 1, int(h_all[r]), int(jj_all[r]), PU, PV, mode,
                                              bodies=bodies)
                        xcheck["settings"] += 1
                        for b in range(9):
                            xcheck["panels"] += 1
                            if list(tr[b][r]) != phys[b]:
                                xcheck["mismatches"] += 1
                    print(mode, xname, dname, form, start, combo["W_min"], combo["L27_max"], combo["L30_max"],
                          npass, round(time.time() - t0, 1), flush=True)

summary["menu"] = {m: dict(settings=int(valid.sum()) * 2 * 2 * 2 * 6,
                           distinct_traces=len(trace_keys[m]),
                           W_histogram={int(w): int(c) for w, c in enumerate(W_hist[m]) if c})
                   for m in ("gather", "scatter")}
summary["literal"] = {f"{m}/{a}": dict(settings_with_complete_bank=lit_settings[(m, a)],
                                       incomplete_banks_skipped=incomplete_banks[(m, a)],
                                       distinct_outputs=len(lit_keys[(m, a)]))
                      for m in ("gather", "scatter") for a in ("EN", "FI")}
summary["complete_panels"] = complete_panels
summary["crosscheck"] = xcheck
summary["seconds"] = round(time.time() - t0, 1)
json.dump(summary, open(WD + "/summary.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump({f"{m}/{a}": v for (m, a), v in best_lit.items()}, open(WD + "/top_literal.json", "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("done", summary["seconds"], xcheck, len(complete_panels), len(summary["feasibility"]))
