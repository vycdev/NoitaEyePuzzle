"""W698 follow-up 1: total depth (sum of request ranks) instead of the maximum.
Run after w698.py prep/null/plants:  python -I fu1.py   -> out/fu1.json
"""
import itertools, json, random, sys, time
sys.path.insert(0, ".")
import w698 as M

INF = 10 ** 9


def g_sum(fr, pos, want_order=False):
    n = fr.n
    pm = [0] * n
    for i, ls in enumerate(fr.labsets):
        m = 0
        for x in ls:
            m |= 1 << pos[x]
        pm[i] = m
    FULLP = (1 << len(pos)) - 1
    UM = [0] * (1 << n)
    for S in range(1, 1 << n):
        low = S & -S
        UM[S] = UM[S ^ low] | pm[low.bit_length() - 1]
    best = [INF] * (1 << n)
    arg = [-1] * (1 << n)
    best[0] = 0
    for T in range(1, 1 << n):
        cur, ca = INF, -1
        t = T
        while t:
            low = t & -t
            t ^= low
            p = low.bit_length() - 1
            S = T ^ low
            tot = best[S]
            if tot >= cur:
                continue
            un = FULLP & ~UM[S]
            ok = True
            for x in fr.NL[(S, p)]:
                q = pos[x]
                tot += (un & ((1 << q) - 1)).bit_count() + 1
                if tot >= cur:
                    ok = False
                    break
                un &= ~(1 << q)
            if ok:
                cur, ca = tot, p
        best[T], arg[T] = cur, ca
    if not want_order:
        return best[fr.full]
    order, T = [], fr.full
    while T:
        order.append(arg[T])
        T ^= 1 << arg[T]
    return best[fr.full], order[::-1]


def p_sum(fr, pos):
    FULLP = (1 << len(pos)) - 1
    tot = 0
    for p in range(fr.n):
        un = FULLP
        for x in fr.NL[(0, p)]:
            q = pos[x]
            tot += (un & ((1 << q) - 1)).bit_count() + 1
            un &= ~(1 << q)
    return tot


def np_p_sum(panels, Mx):
    import numpy as np
    tot = np.zeros(Mx.shape[0], dtype=np.int64)
    for seq in panels:
        req = M.first_uses(seq, set())
        cols = Mx[:, req].astype(np.int32)
        for j in range(len(req)):
            tot += 1 + cols[:, j] - (cols[:, :j] < cols[:, j:j + 1]).sum(1)
    return tot


def tiny():
    rng = random.Random(698004)
    n = 0
    while n < 2000:
        k = rng.randint(3, 7)
        cards = list(range(10, 10 + k))
        npan = rng.randint(2, 5)
        proc = [[rng.choice(cards) for _ in range(rng.randint(0, 9))] for _ in range(npan)]
        if not any(proc):
            continue
        pack = cards[:]
        rng.shuffle(pack)
        fr = M.Frame(proc)
        pos = M.pos_of(pack)
        bf = min(sum(r for _, _, r in fr.rank_profile(pos, o)) for o in itertools.permutations(range(npan)))
        assert g_sum(fr, pos) == bf, (proc, pack)
        # P: literal physical deletion
        tp = 0
        for seq in proc:
            rem, used = list(pack), set()
            for x in seq:
                if x in used:
                    continue
                tp += rem.index(x) + 1
                rem.remove(x)
                used.add(x)
        assert p_sum(fr, pos) == tp
        n += 1
    return n


def main():
    t0 = time.time()
    ntiny = tiny()
    prep = json.load(open("out/prep.json"))
    packs, rng = M.null_packs(prep)
    frs = {f: M.Frame(prep["frames"][f]) for f in ("F1", "F3")}
    poss = [M.pos_of(pk) for pk in packs]
    null = {}
    for f in ("F1", "F3"):
        null[f + "G"] = [g_sum(frs[f], pos) for pos in poss]
        null[f + "P"] = [p_sum(frs[f], pos) for pos in poss]
        print("null", f, round(time.time() - t0, 1), flush=True)
    Mx = M.pos_matrix(packs)
    for f in ("F1", "F3"):
        assert np_p_sum(prep["frames"][f], Mx).tolist() == null[f + "P"]
    # eye
    cells = []
    for (deck, dirn), pack in M.packs_for(prep).items():
        pos = M.pos_of(pack)
        for f in ("F1", "F3"):
            g, order = g_sum(frs[f], pos, want_order=True)
            for pol, sc in (("G", g), ("P", p_sum(frs[f], pos))):
                nd = null[f + pol]
                p = (1 + sum(1 for v in nd if v <= sc)) / (M.NNULL + 1)
                c = {"deck": deck, "dir": dirn, "frame": f, "policy": pol, "score": sc, "p": p}
                if pol == "G":
                    c["optimal_order"] = [M.NAMES[i] for i in order]
                cells.append(c)
    hp = M.holm([c["p"] for c in cells], 0.01)
    sig = unclear = False
    for c, h in zip(cells, hp):
        c["holm_pass"] = h
    for c in cells:
        if c["holm_pass"]:
            if c["deck"] == "D":
                twin = [x for x in cells if x["deck"] == "D9" and all(x[k] == c[k] for k in ("dir", "frame", "policy"))][0]
                if c["score"] < twin["score"]:
                    sig = True
                else:
                    unclear = True
            else:
                unclear = True
    verdict = "SIGNAL" if sig else ("UNCLEAR" if unclear else "NOTHING")
    nsum = {}
    for k, v in null.items():
        v = sorted(v)
        nsum[k] = {"min": v[0], "q01": v[int(.01 * (M.NNULL - 1))], "median": v[M.NNULL // 2], "max": v[-1]}
    # plants: regenerate exactly the same planted wires (same Random(698) stream continuation as w698.py plants)
    raw = json.load(open("out/plants_raw.json"))
    thr = 0.01 / 16
    plant_rows = []
    ci = 0
    for (deck, dirn), pack in M.packs_for(prep).items():
        pos = M.pos_of(pack)
        for f in ("F1", "F3"):
            for pol in ("G", "P"):
                for w in M.WIDTHS:
                    stored = raw["cells"][ci]
                    ci += 1
                    assert (stored["deck"], stored["dir"], stored["frame"], stored["policy"], stored["w"]) == (deck, dirn, f, pol, w)
                    ps, sums = [], []
                    for k in range(M.NPLANT):
                        pl, _ = M.plant(prep["frames"][f], pack, w, pol, rng, None)
                        fr = M.Frame(pl)
                        mx = fr.score_G(pos) if pol == "G" else fr.score_P(pos)
                        assert mx == stored["scores"][k], "plant regeneration mismatch"
                        if pol == "G":
                            sc = g_sum(fr, pos)
                            nd = null[f + "G"]
                            ps.append((1 + sum(1 for v in nd if v <= sc)) / (M.NNULL + 1))
                        else:
                            sc = p_sum(fr, pos)
                            ps.append((1 + int((np_p_sum(pl, Mx) <= sc).sum())) / (M.NNULL + 1))
                        sums.append(sc)
                    plant_rows.append({"deck": deck, "dir": dirn, "frame": f, "policy": pol, "w": w,
                                       "sum_range": [min(sums), max(sums)],
                                       "power_first_holm": sum(1 for p in ps if p <= thr) / len(ps)})
    out = {"tiny_checked": ntiny, "cells": cells, "verdict": verdict, "null_summary": nsum,
           "plants": plant_rows, "seconds": round(time.time() - t0, 1)}
    json.dump(out, open("out/fu1.json", "w"), indent=1)
    for c in cells:
        print(c["deck"], c["dir"], c["frame"], c["policy"], "sum", c["score"], "p", c["p"], "holm", c["holm_pass"])
    print(json.dumps(nsum))
    print("plants min power", min(r["power_first_holm"] for r in plant_rows))
    print("verdict", verdict, "seconds", out["seconds"])


if __name__ == "__main__":
    main()
