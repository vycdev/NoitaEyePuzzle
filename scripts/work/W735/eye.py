"""W735 eye run: unmasked triple repeats E on the eyes, the fixed tension rule, matched nulls, independent recount."""
import json
import os
import random
import sys
import time

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w735lib as W  # noqa: E402
L = W.L

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
t0 = time.time()
wires = L.load_wires()
decks = L.decks()
NMAX = 137
MP = W.all_maps(NMAX)
MAPNAMES = list(MP)
assert len(MAPNAMES) == 13
res = {"maps": MAPNAMES}

# structural facts used by the laws
assert all(w[1] == 66 and w[2] == 5 for w in wires)
for src, parts, n in W.OPEN:
    for q in parts:
        assert wires[q][1:n + 1] == wires[src][1:n + 1]
for runs in W.RUNS.values():
    for src, dst, a, ln in runs:
        assert wires[src][a:a + ln] == wires[dst][a:a + ln] and wires[src][a - 1] != wires[dst][a - 1]


def frame_E(B, start, wr, with_pairs=False):
    fp = W.first_prev(B, start)
    ys = [W.sd_trace(B, w[start:], fp) for w in wr]
    out, pairs = {}, {}
    for name in MAPNAMES:
        Fi = MP[name][1]
        zs = [W.unmask(y, Fi) for y in ys]
        out[name] = int(W.pair_counts([z[None, :] for z in zs], 3, 82)[0])
        if with_pairs and out[name]:
            pairs[name] = sorted(W.pair_set([list(map(int, z)) for z in zs], 3))
    return out, ys, pairs


# eyes ----------------------------------------------------------------------------------------------------
eyeE, eyeMax, eyePairs, eyeYs = {}, {}, {}, {}
for bname, start in W.FRAMES:
    fk = f"{bname}/c{start}"
    E, ys, pairs = frame_E(decks[bname], start, wires, with_pairs=True)
    eyeE[fk] = E
    eyeMax[fk] = max(E.values())
    eyePairs[fk] = {k: [[[W.PANELS[p], t], [W.PANELS[q], u]] for (p, t), (q, u) in v] for k, v in pairs.items()}
    eyeYs[fk] = ys
res["eye_E"] = eyeE
res["eye_Emax"] = eyeMax
res["eye_pairs"] = eyePairs

# independent recount: physical deletion lists, independent masks, direct all-pairs comparison -----------
indep = {}
for bname, start in W.FRAMES:
    B = decks[bname]
    fk = f"{bname}/c{start}"
    ys = []
    for w in wires:
        prev = B[0] if start == 1 else w[2]
        y = []
        for g in w[start:]:
            lst = [c for c in B if c != prev]
            y.append(lst.index(g))
            prev = g
        ys.append(y)
    assert ys == eyeYs[fk]
    for sname, stop in W.STOPS:
        Q = W.shuffles_independent(stop, NMAX)
        for typ in W.TYPES:
            zs = []
            for y in ys:
                z = []
                for t, v in enumerate(y):
                    if typ == "W":      # y = Q_t[z]
                        z.append(int(np.where(Q[t] == v)[0][0]))
                    elif typ == "I":    # y = Q_t^-1[z]  ->  z = Q_t[y]
                        z.append(int(Q[t][v]))
                    else:
                        comp = np.arange(82)
                        for k in range(t + 1):
                            comp = Q[k][comp]   # comp[z] = Q_t[...Q_0[z]]
                        z.append(int(np.where(comp == v)[0][0]) if typ == "C" else int(comp[v]))
                zs.append(z)
            n = W.pair_count_direct(zs, 3)
            indep[f"{fk}/{sname}/{typ}"] = n
            assert n == eyeE[fk][f"{sname}/{typ}"], (fk, sname, typ, n)
    indep[f"{fk}/U"] = W.pair_count_direct(ys, 3)
    assert indep[f"{fk}/U"] == eyeE[fk]["U"]
res["independent_recount_agrees"] = True

# rule ----------------------------------------------------------------------------------------------------
R = json.load(open(f"{OUT}/R_full.json"))
cells, flags = {}, {}
for d in range(6):
    ps = []
    for lang in L.LANGS:
        for bname, start in W.FRAMES:
            for law in ("L1", "L2", "L3"):
                r = np.array(R[f"{lang}/c{start}/{law}/d{d}"])
                k = int((r <= eyeMax[f"{bname}/c{start}"]).sum())
                p = (1 + k) / (1 + len(r))
                cells[f"d{d}/{lang}/{bname}/c{start}/{law}"] = {"n_le": k, "p": p}
                ps.append(p)
    flags[f"d{d}"] = {"max_p": max(ps), "tension": bool(max(ps) <= .01 / 6)}
res["cells"] = cells
res["flags"] = flags
print("eye Emax", eyeMax)
print("flags", flags)

# nulls ---------------------------------------------------------------------------------------------------
ctl = L.control_decks(199, 735)
nd = {f"{b}/c{s}": [] for b, s in W.FRAMES}
ndE = {f"{b}/c{s}": [] for b, s in W.FRAMES}
for rep in ctl:
    for bname, start in W.FRAMES:
        E, _, _ = frame_E(rep[bname], start, wires)
        nd[f"{bname}/c{start}"].append(max(E.values()))
        ndE[f"{bname}/c{start}"].append(E)
rng = random.Random(735)
ns = {f"{b}/c{s}": [] for b, s in W.FRAMES}
nsE = {f"{b}/c{s}": [] for b, s in W.FRAMES}
for rep in range(199):
    for bname, start in W.FRAMES:
        B = decks[bname]
        fp = W.first_prev(B, start)
        wr = []
        for w in wires:
            body = list(w[start:])
            while True:
                rng.shuffle(body)
                if body[0] != fp and all(a != b for a, b in zip(body, body[1:])):
                    break
            wr.append(list(w[:start]) + body)
        E, _, _ = frame_E(B, start, wr)
        ns[f"{bname}/c{start}"].append(max(E.values()))
        nsE[f"{bname}/c{start}"].append(E)


def summ(v, eye):
    v = np.array(v)
    return {"min": int(v.min()), "median": float(np.median(v)), "max": int(v.max()),
            "n_ge_eye": int((v >= eye).sum()), "n_le_eye": int((v <= eye).sum()),
            "p_high": (1 + int((v >= eye).sum())) / 200, "p_low": (1 + int((v <= eye).sum())) / 200}


res["null_random_decks"] = {k: summ(v, eyeMax[k]) for k, v in nd.items()}
res["null_shuffled_positions"] = {k: summ(v, eyeMax[k]) for k, v in ns.items()}
# per-map mean E in the nulls (expected about pairs/82^3)
res["null_mean_E_per_map"] = {
    "random_decks": {k: {m: float(np.mean([e[m] for e in v])) for m in MAPNAMES} for k, v in ndE.items()},
    "shuffled_positions": {k: {m: float(np.mean([e[m] for e in v])) for m in MAPNAMES} for k, v in nsE.items()}}
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(f"{OUT}/eye.json", "w"), indent=1)
print(json.dumps({k: res[k] for k in ("eye_E", "eye_Emax", "eye_pairs", "null_random_decks",
                                       "null_shuffled_positions", "seconds")}, indent=1))
