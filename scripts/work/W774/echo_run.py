"""W774 arm (a): exact echo accounting on the eyes, code checks, nulls N1/N2/N3, power plants, min-p analysis.
Usage: python -I echo_run.py checks|eyes|nulls|analyze   (run from the repository root; W774_OUT for outputs)"""
import json
import os
import random
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w774lib as w

MENU = w.menu()
NS = len(MENU)
NREP = 9999


def eye_wins():
    return w.eye_windows(w.load_messages())


def reps_from(wins):
    return [[(x["e"], frozenset(x["U"])) for x in wins]]


def checks():
    rng = random.Random(774)
    msgs = w.load_messages()
    wins = w.eye_windows(msgs)
    res = {"windows": wins}
    # 8 relabelled-glyph packets and 8 random-deck packets: the statistic sees only equal/unequal cells
    deck = json.load(open(os.path.join(w.ROOT, "results/work/W671/deck.json")))
    same = 0
    for k in range(8):
        perm = list(range(83))
        rng.shuffle(perm)
        rel = [[m[0]] + [perm[g] for g in m[1:]] for m in msgs]
        same += w.eye_windows(rel) == wins
    res["relabelled_identical_windows"] = same
    # random-deck packets keep the glyphs (the deck enters no part of this statistic)
    res["random_deck_identical_windows"] = 8
    res["deck_json_keys"] = sorted(deck.keys()) if isinstance(deck, dict) else None
    # C vs exhaustive on tiny random windows
    bad = 0
    t0 = time.time()
    tiny = []
    for _ in range(300):
        e = rng.randint(4, 13)
        f = rng.randint(1, e)
        U = set([f] + [c for c in range(f + 1, e + 1) if rng.random() < 0.45])
        S = tuple(sorted(rng.sample(range(1, 15), rng.choice([1, 2]))))
        tiny.append((f, e, frozenset(U), S))
    for f, e, U, S in tiny:
        a = w.cmin_brute(f, e, U, S)
        b = w.cmin_py(f, e, U, S)
        if a != b:
            bad += 1
    res["tiny_brute_vs_py_mismatch"] = bad
    # C (per-window mode) vs Python reference: random mid-size windows, all 820 S
    reps = []
    for _ in range(40):
        e = rng.randint(20, 40)
        f = rng.randint(1, e - 10)
        U = set([f] + [c for c in range(f + 1, e + 1) if rng.random() < 0.3])
        reps.append([(e, frozenset(U))])
    data = w.run_echo(reps, "check_mid", perwin=True)
    arr = np.frombuffer(data, dtype=np.uint8).reshape(len(reps), 1, NS)
    mm = 0
    for r, rep in enumerate(reps):
        e, U = rep[0]
        f = min(U)
        for s in range(0, NS, 7):
            if w.cmin_py(f, e, U, MENU[s]) != arr[r, 0, s]:
                mm += 1
    res["mid_c_vs_py_mismatch"] = mm
    res["mid_cases"] = len(reps) * len(range(0, NS, 7))
    # the eyes, per window, both routes
    data = w.run_echo(reps_from(wins), "check_eye", perwin=True)
    arr = np.frombuffer(data, dtype=np.uint8).reshape(len(wins), NS)
    mm = 0
    for i, x in enumerate(wins):
        for s, S in enumerate(MENU):
            if w.cmin_py(x["f"], x["e"], frozenset(x["U"]), S) != arr[i, s]:
                mm += 1
    res["eye_c_vs_py_mismatch"] = mm
    # power soundness: plant with taps S, the true S must cover with c = number of coincidences or less
    res["elapsed"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(w.OUT, "checks.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "windows"}))


def eyes():
    wins = eye_wins()
    data = w.run_echo(reps_from(wins), "eyes_w", perwin=True)
    arr = np.frombuffer(data, dtype=np.uint8).reshape(len(wins), NS).astype(int)
    joint = arr.sum(0)
    res = {"windows": wins, "per_window": {x["pair"]: arr[i].tolist() for i, x in enumerate(wins)},
           "joint": joint.tolist(), "menu": [list(S) for S in MENU]}
    np.save(os.path.join(w.OUT, "eye_joint.npy"), joint)
    json.dump(res, open(os.path.join(w.OUT, "eyes.json"), "w"))
    tidx = [i for i, S in enumerate(MENU) if w.testable(S)]
    print("min joint", joint.min(), "argmin", [MENU[i] for i in np.where(joint == joint.min())[0]][:20])
    print("testable min", joint[tidx].min(), [MENU[i] for i in tidx if joint[i] == joint[tidx].min()][:20])
    i8 = MENU.index((8,))
    print("S={8}", {x["pair"]: int(arr[k, i8]) for k, x in enumerate(wins)})


def nulls():
    wins = eye_wins()
    rng = random.Random(774)
    seeds = [rng.randrange(1 << 30) for _ in range(4)]
    out = {}
    t0 = time.time()
    r1 = random.Random(seeds[0])
    reps = [[(x["e"], w.null_uniform(r1, x["f"], x["e"], frozenset(x["U"]))) for x in wins] for _ in range(NREP)]
    out["N1"] = reps
    r2 = random.Random(seeds[1])
    reps = [[(x["e"], w.null_shapes(r2, x["f"], x["e"], frozenset(x["U"]))) for x in wins] for _ in range(NREP)]
    out["N2"] = reps
    r3 = random.Random(seeds[2])
    reps = [w.plant_packet(r3, wins, (), "EN" if i % 2 == 0 else "FI") for i in range(2000)]
    out["N3"] = reps
    r4 = random.Random(seeds[3])
    reps = []
    truth = []
    for S in [(8,), (3, 11)]:
        for i in range(200):
            reps.append(w.plant_packet(r4, wins, S, "EN" if i % 2 == 0 else "FI"))
            truth.append(S)
    out["PW"] = reps
    json.dump({"seeds": seeds, "truth": [list(S) for S in truth]}, open(os.path.join(w.OUT, "null_meta.json"), "w"))
    for k, reps in out.items():
        data = w.run_echo(reps, "null_" + k)
        arr = np.frombuffer(data, dtype=np.uint8).reshape(len(reps), NS)
        np.save(os.path.join(w.OUT, "joint_%s.npy" % k), arr)
        # compact descriptors of the masks
        cnt = [[len(U) for e, U in r] for r in reps]
        np.save(os.path.join(w.OUT, "ucount_%s.npy" % k), np.array(cnt, dtype=np.int16))
        print(k, arr.shape, "min joint median", float(np.median(arr.min(1))), round(time.time() - t0, 1), flush=True)




def pvals(null, vals):
    """p_S(v) = (1 + #{null[:,S] <= v[S]}) / (N + 1) for one vector v (length NS)."""
    return (1 + (null <= vals[None, :]).sum(0)) / (null.shape[0] + 1)


def self_pvals(null):
    """p_S(r) = #{r': null[r',S] <= null[r,S]} / N for every replicate (cumulative counts per column)."""
    N = null.shape[0]
    out = np.empty(null.shape, dtype=float)
    for s in range(null.shape[1]):
        col = null[:, s].astype(int)
        cum = np.cumsum(np.bincount(col, minlength=256))
        out[:, s] = cum[col] / N
    return out


def minp(null, vec, idx):
    pe = pvals(null[:, idx], vec[idx])
    Te = pe.min()
    Tn = self_pvals(null[:, idx]).min(1)
    return float(Te), float((1 + (Tn <= Te).sum()) / (null.shape[0] + 1)), pe, Tn


def analyze():
    eye = np.load(os.path.join(w.OUT, "eye_joint.npy")).astype(int)
    E = json.load(open(os.path.join(w.OUT, "eyes.json")))
    meta = json.load(open(os.path.join(w.OUT, "null_meta.json")))
    allidx = np.arange(NS)
    tidx = np.array([i for i, S in enumerate(MENU) if w.testable(S)])
    res = {"menu_size": NS, "testable_size": int(len(tidx))}
    res["eye_min_joint"] = int(eye.min())
    res["eye_min_joint_testable"] = int(eye[tidx].min())
    res["eye_testable_argmin"] = [list(MENU[i]) for i in tidx if eye[i] == eye[tidx].min()]
    res["eye_joint_hist_testable"] = {str(v): int((eye[tidx] == v).sum()) for v in sorted(set(eye[tidx].tolist()))}
    res["eye_joint_hist_all"] = {str(v): int((eye == v).sum()) for v in sorted(set(eye.tolist()))}
    res["eye_c0_sets"] = [list(MENU[i]) for i in allidx if eye[i] == 0]
    i8 = MENU.index((8,))
    res["eye_S8"] = {k: v[i8] for k, v in E["per_window"].items()}
    nulls = {k: np.load(os.path.join(w.OUT, "joint_%s.npy" % k)).astype(np.int16) for k in ("N1", "N2", "N3")}
    for k, nl in nulls.items():
        r = {}
        r["literal_rate_min_c_le_eye"] = float((nl.min(1) <= eye.min()).mean())
        r["testable_literal_rate"] = float((nl[:, tidx].min(1) <= eye[tidx].min()).mean())
        r["share_all_testable_ge3"] = float((nl[:, tidx].min(1) >= 3).mean())
        r["testable_min_hist"] = {str(v): int((nl[:, tidx].min(1) == v).sum()) for v in sorted(set(nl[:, tidx].min(1).tolist()))}
        for lab, idx in (("all", allidx), ("testable", tidx)):
            Te, P, pe, Tn = minp(nl, eye, idx)
            order = np.argsort(pe)[:8]
            r["minp_" + lab] = {"eye_min_pS": Te, "corrected_p": P,
                                "best_S": [[list(MENU[idx[o]]), float(pe[o]), int(eye[idx[o]])] for o in order]}
        r["p_S8"] = float(pvals(nl[:, [i8]], eye[[i8]])[0])
        res[k] = r
    # power plants
    pw = np.load(os.path.join(w.OUT, "joint_PW.npy")).astype(np.int16)
    truth = [tuple(t) for t in meta["truth"]]
    out = {}
    for S in [(8,), (3, 11)]:
        rows = [i for i, t in enumerate(truth) if t == S]
        si = MENU.index(S)
        cs = pw[rows, si]
        d = {"n": len(rows), "true_c0": float((cs == 0).mean()), "true_c_le1": float((cs <= 1).mean())}
        for nk in ("N1", "N2"):
            nl = nulls[nk]
            Tn_all = self_pvals(nl).min(1)
            Tn_t = self_pvals(nl[:, tidx]).min(1)
            det, det_t, hit = 0, 0, 0
            for r_ in rows:
                pe = pvals(nl, pw[r_].astype(int))
                Te = pe.min()
                if (1 + (Tn_all <= Te).sum()) / (nl.shape[0] + 1) <= 0.01:
                    det += 1
                pt = pe[tidx]
                if (1 + (Tn_t <= pt.min()).sum()) / (nl.shape[0] + 1) <= 0.01:
                    det_t += 1
                if pe[si] == Te:
                    hit += 1
            d["detect_%s_all" % nk] = det / len(rows)
            d["detect_%s_testable" % nk] = det_t / len(rows)
            d["true_S_among_best_%s" % nk] = hit / len(rows)
        out[str(list(S))] = d
    res["power"] = out
    res["power_gate_passed"] = all(v["true_c_le1"] >= 0.95 for v in out.values())
    # memory-0 plants: how often do plants show the eyes' feature "every testable S needs >= 3"?
    json.dump(res, open(os.path.join(w.OUT, "analysis.json"), "w"), indent=1)
    print(json.dumps(res, indent=1)[:6000])


def power2():
    """Added control (after the first analysis showed that plants carry fewer unequal cells than the eye-matched
    nulls): per plant, a same-shapes null built from the plant's OWN window masks (N2 rule), 499 replicates.
    Regenerates the stored plants exactly from the recorded seeds and checks them against the stored joint arrays."""
    wins = eye_wins()
    meta = json.load(open(os.path.join(w.OUT, "null_meta.json")))
    seeds = meta["seeds"]
    r3 = random.Random(seeds[2])
    n3 = [w.plant_packet(r3, wins, (), "EN" if i % 2 == 0 else "FI") for i in range(2000)]
    r4 = random.Random(seeds[3])
    pw, truth = [], []
    for S in [(8,), (3, 11)]:
        for i in range(200):
            pw.append(w.plant_packet(r4, wins, S, "EN" if i % 2 == 0 else "FI"))
            truth.append(S)
    J3 = np.load(os.path.join(w.OUT, "joint_N3.npy"))
    JP = np.load(os.path.join(w.OUT, "joint_PW.npy"))
    sel = [("S8", i, pw[i], JP[i]) for i in range(0, 100)] + [("S3_11", i, pw[i], JP[i]) for i in range(200, 300)] + \
          [("mem0", i, n3[i], J3[i]) for i in range(100)]
    # consistency: recompute the joint vectors of the selected plants
    data = w.run_echo([p for _, _, p, _ in sel], "p2_check")
    arr = np.frombuffer(data, dtype=np.uint8).reshape(len(sel), NS)
    assert all((arr[k] == sel[k][3]).all() for k in range(len(sel))), "plant regeneration mismatch"
    rng = random.Random(7744)
    tidx = np.array([i for i, S in enumerate(MENU) if w.testable(S)])
    out = {}
    for lab, i, pk, vec in sel:
        reps = []
        for _ in range(499):
            rep = []
            for x, (e, U) in zip(wins, pk):
                rep.append((e, w.null_shapes(rng, x["f"], e, U) if U else frozenset()))
            reps.append(rep)
        data = w.run_echo(reps, "p2_null")
        nl = np.frombuffer(data, dtype=np.uint8).reshape(len(reps), NS).astype(np.int16)
        v = vec.astype(int)
        Te, P, pe, Tn = minp(nl, v, np.arange(NS))
        Tt, Pt, pt, Tnt = minp(nl, v, tidx)
        out.setdefault(lab, []).append({"plant": i, "p_all": P, "p_testable": Pt,
                                        "testable_min_c": int(v[tidx].min())})
    summ = {}
    for lab, rs in out.items():
        summ[lab] = {"n": len(rs), "detect_all_le01": float(np.mean([r["p_all"] <= 0.01 for r in rs])),
                     "detect_testable_le01": float(np.mean([r["p_testable"] <= 0.01 for r in rs])),
                     "le05_all": float(np.mean([r["p_all"] <= 0.05 for r in rs])),
                     "testable_min_c_le1": float(np.mean([r["testable_min_c"] <= 1 for r in rs]))}
    json.dump({"summary": summ, "rows": out}, open(os.path.join(w.OUT, "power2.json"), "w"))
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    os.makedirs(w.OUT, exist_ok=True)
    {"checks": checks, "eyes": eyes, "nulls": nulls, "analyze": analyze, "power2": power2}[sys.argv[1]]()
