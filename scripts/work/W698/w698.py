"""W698 - does the deck predict when new labels first appear?  (Claude Opus agent)

Main engine (Python, standard library only).  Usage, from a folder holding messages.json, trigrams.csv, deck_W671.json:
    python -I w698.py prep      # data + decks + frames -> prep.json
    python -I w698.py tiny      # exhaustive tiny instances: DP vs all orders vs literal buffer simulation
    python -I w698.py plants    # planted packets: bound check + power inputs
    python -I w698.py null F1|F3  # 9,999 null packs scored under G and P for one frame
    python -I w698.py eye       # the 16 eye cells, p-values, Holm, decision
"""
import csv, itertools, json, random, sys, time

P = 2147483647
A = 16807
S0 = 234899046
ORDER = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
NAMES = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
NNULL = 9999
WIDTHS = (1, 4, 16)
NPLANT = 32


def load_wire():
    m = json.load(open("messages.json"))["messages"]
    wire = [list(map(int, m[k]["values"])) for k in ORDER]
    rows = {}
    with open("trigrams.csv", newline="") as fh:
        for r in csv.DictReader(fh):
            rows.setdefault(r["message"], {})[int(r["index"])] = int(r["value"])
    for k, w in zip(ORDER, wire):
        d = rows[k]
        assert sorted(d) == list(range(len(d))) and [d[i] for i in range(len(d))] == w, k
    return wire


def decks():
    s = S0
    deck = list(range(83))
    d9 = None
    for i in range(82, 0, -1):
        s = A * s % P
        j = (i * s + P // 2) // P
        deck[i], deck[j] = deck[j], deck[i]
        if i == 74:
            d9 = list(deck)
    return d9, deck, s


def frames(wire, dealt):
    ds = set(dealt)
    out = {}
    for name, start in (("F1", 1), ("F3", 3)):
        out[name] = [[x for x in w[start:] if x not in ds] for w in wire]
    return out


# ---------------------------------------------------------------- core cost / DP
def first_uses(seq, used):
    """labels of seq not in `used` (a set), in first-appearance order"""
    seen = set(used)
    out = []
    for x in seq:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


class Frame:
    """Pack-independent precomputation for one frame: new-label lists NL(S,p)."""

    def __init__(self, panels):
        self.panels = panels
        n = len(panels)
        self.n = n
        self.full = (1 << n) - 1
        self.labsets = [set(p) for p in panels]
        U = [set() for _ in range(1 << n)]
        for S in range(1, 1 << n):
            low = S & -S
            i = low.bit_length() - 1
            U[S] = U[S ^ low] | self.labsets[i]
        self.U = U
        self.NL = {}
        for S in range(1 << n):
            for p in range(n):
                if not S >> p & 1:
                    self.NL[(S, p)] = first_uses(panels[p], U[S])
        self.all_labels = sorted(set().union(*self.labsets))

    def score_G(self, pos, want_order=False):
        """exact min over serial orders of the max rank; pos: label -> pack index (labels in pack only)"""
        n = self.n
        pm = [0] * n
        for i, ls in enumerate(self.labsets):
            m = 0
            for x in ls:
                m |= 1 << pos[x]
            pm[i] = m
        npk = len(pos)
        FULLP = (1 << npk) - 1
        UM = [0] * (1 << n)
        for S in range(1, 1 << n):
            low = S & -S
            UM[S] = UM[S ^ low] | pm[low.bit_length() - 1]
        INF = 10 ** 9
        best = [INF] * (1 << n)
        arg = [-1] * (1 << n)
        best[0] = 0
        NL = self.NL
        for T in range(1, 1 << n):
            cur = INF
            ca = -1
            t = T
            while t:
                low = t & -t
                t ^= low
                p = low.bit_length() - 1
                S = T ^ low
                b = best[S]
                if b >= cur:
                    continue
                un = FULLP & ~UM[S]
                mx = b
                ok = True
                for x in NL[(S, p)]:
                    q = pos[x]
                    r = (un & ((1 << q) - 1)).bit_count() + 1
                    if r > mx:
                        mx = r
                        if mx >= cur:
                            ok = False
                            break
                    un &= ~(1 << q)
                if ok and mx < cur:
                    cur = mx
                    ca = p
            best[T] = cur
            arg[T] = ca
        if not want_order:
            return best[self.full]
        order = []
        T = self.full
        while T:
            p = arg[T]
            order.append(p)
            T ^= 1 << p
        return best[self.full], order[::-1]

    def panel_costs_P(self, pos):
        npk = len(pos)
        FULLP = (1 << npk) - 1
        out = []
        for p in range(self.n):
            un = FULLP
            mx = 0
            for x in self.NL[(0, p)]:
                q = pos[x]
                r = (un & ((1 << q) - 1)).bit_count() + 1
                if r > mx:
                    mx = r
                un &= ~(1 << q)
            out.append(mx)
        return out

    def score_P(self, pos):
        return max(self.panel_costs_P(pos))

    def rank_profile(self, pos, order):
        """ranks of every request along a given serial order (diagnostic)"""
        npk = len(pos)
        un = (1 << npk) - 1
        used = set()
        prof = []
        for p in order:
            for x in first_uses(self.panels[p], used):
                q = pos[x]
                prof.append((p, x, (un & ((1 << q) - 1)).bit_count() + 1))
                un &= ~(1 << q)
                used.add(x)
        return prof


def pos_of(pack):
    return {c: i for i, c in enumerate(pack)}


# ---------------------------------------------------------------- reference (brute force) for tiny tests
def literal_buffer_ok(seq_panels, order, pack, b, fresh):
    """literal buffer encoder: every new label must be among the first b remaining cards."""
    remaining = list(pack)
    used = set()
    for p in order:
        if fresh:
            remaining = list(pack)
            used = set()
        for x in seq_panels[p]:
            if x in used:
                continue
            if x not in remaining[:b]:
                return False
            remaining.remove(x)
            used.add(x)
    return True


def brute_min_b(seq_panels, pack, fresh):
    n = len(seq_panels)
    for b in range(1, len(pack) + 1):
        if fresh:
            if literal_buffer_ok(seq_panels, list(range(n)), pack, b, True):
                return b
        else:
            for order in itertools.permutations(range(n)):
                if literal_buffer_ok(seq_panels, order, pack, b, False):
                    return b
    return len(pack) + 1


def cmd_tiny():
    rng = random.Random(698001)
    nchk = 0
    for trial in range(3000):
        k = rng.randint(3, 7)
        cards = list(range(10, 10 + k))
        dealt = [1, 2]
        npan = rng.randint(2, 5)
        panels = []
        for _ in range(npan):
            L = rng.randint(0, 9)
            panels.append([rng.choice(cards + dealt) for _ in range(L)])
        pack = cards[:]
        rng.shuffle(pack)
        proc = [[x for x in p if x not in dealt] for p in panels]
        if not any(proc):
            continue
        fr = Frame(proc)
        pos = pos_of(pack)
        g = fr.score_G(pos)
        pp = fr.score_P(pos)
        bg = brute_min_b(proc, pack, False)
        bp = brute_min_b(proc, pack, True)
        # empty request lists: DP gives 0, literal gives 1 -> normalise (no requests means any b works)
        g1 = max(g, 1)
        p1 = max(pp, 1)
        assert g1 == bg, (trial, proc, pack, g, bg)
        assert p1 == bp, (trial, proc, pack, pp, bp)
        # DP vs explicit min over all orders using rank_profile
        mn = min(max([r for _, _, r in fr.rank_profile(pos, o)] or [0]) for o in itertools.permutations(range(npan)))
        assert mn == g, (trial, mn, g)
        nchk += 1
    print(json.dumps({"tiny_instances_checked": nchk, "all_agree": True}))
    json.dump({"tiny_instances_checked": nchk, "all_agree": True, "seed": 698001},
              open("out/tiny.json", "w"), indent=1)


def cmd_prep():
    wire = load_wire()
    d9, d, s = decks()
    ref = json.load(open("deck_W671.json"))
    dealt = [w[0] for w in wire]
    assert dealt == [50, 80, 36, 76, 63, 34, 27, 77, 33]
    assert d == ref["deck"] and s == 278659395 == ref["state_after_shuffle"]
    assert d9[74:] == dealt and d[74:] == dealt
    assert sorted(d9[:74]) == sorted(d[:74]) == sorted(set(range(83)) - set(dealt))
    fr = frames(wire, dealt)
    prep = {"dealt": dealt, "D9": d9, "D": d, "frames": fr,
            "lengths": [len(w) for w in wire]}
    json.dump(prep, open("out/prep.json", "w"))
    print("prep ok; D9 head", d9[:20], "D head", d[:20])
    for k, v in fr.items():
        print(k, "processed lengths", [len(x) for x in v], "distinct", [len(set(x)) for x in v],
              "union", len(set().union(*map(set, v))))


def packs_for(prep):
    out = {}
    for deck in ("D9", "D"):
        B = prep[deck][:74]
        out[(deck, "fwd")] = B
        out[(deck, "bwd")] = B[::-1]
    return out


def null_packs(prep):
    rng = random.Random(698)
    lst = sorted(prep["D"][:74])
    packs = []
    for _ in range(NNULL):
        rng.shuffle(lst)
        packs.append(list(lst))
    return packs, rng


def cmd_null(fname):
    prep = json.load(open("out/prep.json"))
    packs, _ = null_packs(prep)
    fr = Frame(prep["frames"][fname])
    t0 = time.time()
    G, Pp = [], []
    for i, pk in enumerate(packs):
        pos = pos_of(pk)
        G.append(fr.score_G(pos))
        Pp.append(fr.score_P(pos))
        if i % 1000 == 0:
            print(fname, i, round(time.time() - t0, 1), flush=True)
    json.dump({"frame": fname, "G": G, "P": Pp, "seconds": round(time.time() - t0, 1)},
              open(f"out/null_{fname}.json", "w"))
    print("done", fname, round(time.time() - t0, 1))


def plant(fr_panels, pack, w, policy, rng, nprocess):
    """relabel the wire's undealt labels: new labels get a card uniformly from the first min(w, rem) remaining cards"""
    n = len(fr_panels)
    out = [list(p) for p in fr_panels]
    if policy == "G":
        order = list(range(n))
        rng.shuffle(order)
        remaining = list(pack)
        mapping = {}
        for p in order:
            for i, x in enumerate(fr_panels[p]):
                if x not in mapping:
                    k = rng.randrange(min(w, len(remaining)))
                    mapping[x] = remaining.pop(k)
                out[p][i] = mapping[x]
        return out, order
    for p in range(n):
        remaining = list(pack)
        mapping = {}
        for i, x in enumerate(fr_panels[p]):
            if x not in mapping:
                k = rng.randrange(min(w, len(remaining)))
                mapping[x] = remaining.pop(k)
            out[p][i] = mapping[x]
    return out, None


def cmd_plants():
    prep = json.load(open("out/prep.json"))
    packs, rng = null_packs(prep)  # plants continue the same Random(698) stream after the null draws
    res = []
    t0 = time.time()
    viol = 0
    for (deck, dirn), pack in packs_for(prep).items():
        for fname in ("F1", "F3"):
            for policy in ("G", "P"):
                for w in WIDTHS:
                    scores = []
                    for k in range(NPLANT):
                        pl, order = plant(prep["frames"][fname], pack, w, policy, rng, None)
                        fr = Frame(pl)
                        pos = pos_of(pack)
                        sc = fr.score_G(pos) if policy == "G" else fr.score_P(pos)
                        other = fr.score_P(pos) if policy == "G" else fr.score_G(pos)
                        if sc > w:
                            viol += 1
                        scores.append({"score": sc, "other_policy_score": other, "order": order,
                                       "wire": pl if (policy == "P") else None})
                    res.append({"deck": deck, "dir": dirn, "frame": fname, "policy": policy, "w": w,
                                "scores": [s["score"] for s in scores],
                                "other_policy_scores": [s["other_policy_score"] for s in scores],
                                "_P_wires": [s["wire"] for s in scores] if policy == "P" else None,
                                "pack": pack})
    print("plants done", round(time.time() - t0, 1), "bound violations", viol)
    json.dump({"bound_violations": viol, "cells": res}, open("out/plants_raw.json", "w"))



def pos_matrix(packs):
    import numpy as np
    M = np.full((len(packs), 83), -1, dtype=np.int16)
    for r, pk in enumerate(packs):
        for i, c in enumerate(pk):
            M[r, c] = i
    return M


def np_score_P(panels, M):
    """vectorised P score over many packs: rank_j = 1 + pos(l_j) - #{i<j: pos(l_i) < pos(l_j)}"""
    import numpy as np
    best = np.zeros(M.shape[0], dtype=np.int32)
    for seq in panels:
        req = first_uses(seq, set())
        cols = M[:, req].astype(np.int32)
        for j in range(len(req)):
            r = 1 + cols[:, j] - (cols[:, :j] < cols[:, j:j + 1]).sum(1)
            np.maximum(best, r, out=best)
    return best


def cmd_plants_power():
    """P plants scored against the 9,999 null packs themselves; G plants use the eye (frame,G) null (exact invariance)."""
    prep = json.load(open("out/prep.json"))
    packs, _ = null_packs(prep)
    raw = json.load(open("out/plants_raw.json"))
    nulls = {f: json.load(open(f"out/null_{f}.json")) for f in ("F1", "F3")}
    thr = 0.01 / 16
    summary = []
    t0 = time.time()
    POSM = pos_matrix(packs)
    # cross-check: numpy P cost on the eye wire must equal the bitmask P null exactly
    for f in ("F1", "F3"):
        v = np_score_P(prep["frames"][f], POSM)
        assert v.tolist() == nulls[f]["P"], f
    for cell in raw["cells"]:
        ps = []
        if cell["policy"] == "G":
            nd = nulls[cell["frame"]]["G"]
            for sc in cell["scores"]:
                ps.append((1 + sum(1 for v in nd if v <= sc)) / (NNULL + 1))
        else:
            for sc, wire in zip(cell["scores"], cell["_P_wires"]):
                v = np_score_P(wire, POSM)
                ps.append((1 + int((v <= sc).sum())) / (NNULL + 1))
        summary.append({k: cell[k] for k in ("deck", "dir", "frame", "policy", "w")} |
                       {"max_score": max(cell["scores"]), "min_score": min(cell["scores"]),
                        "bound_ok": max(cell["scores"]) <= cell["w"],
                        "power_first_holm": sum(1 for p in ps if p <= thr) / len(ps),
                        "max_p": max(ps),
                        "other_policy_score_range": [min(cell["other_policy_scores"]), max(cell["other_policy_scores"])]})
    print("power done", round(time.time() - t0, 1))
    json.dump({"bound_violations": raw["bound_violations"], "cells": summary}, open("out/plants.json", "w"), indent=1)


def cmd_invariance():
    """empirical check of the G-null invariance on four G plants with their own 999-pack nulls"""
    prep = json.load(open("out/prep.json"))
    raw = json.load(open("out/plants_raw.json"))
    rng = random.Random(698002)
    lst = sorted(prep["D"][:74])
    own = []
    for _ in range(999):
        rng.shuffle(lst)
        own.append(pos_of(lst))
    out = []
    picked = [c for c in raw["cells"] if c["policy"] == "G" and c["w"] == 4][:4]
    # rebuild the G plant wires deterministically is not stored; instead re-plant 4 fresh wires
    for c in picked:
        pl, order = plant(prep["frames"][c["frame"]], c["pack"], c["w"], "G", rng, None)
        fr = Frame(pl)
        vals = sorted(fr.score_G(pos) for pos in own)
        out.append({"frame": c["frame"], "deck": c["deck"], "dir": c["dir"],
                    "own_null_quantiles": [vals[int(q * 998)] for q in (0, .01, .05, .25, .5, .75, .95, 1)]})
    eye = {}
    for f in ("F1", "F3"):
        v = sorted(json.load(open(f"out/null_{f}.json"))["G"])
        eye[f] = [v[int(q * (NNULL - 1))] for q in (0, .01, .05, .25, .5, .75, .95, 1)]
    json.dump({"plants_own_null": out, "eye_null_quantiles": eye}, open("out/invariance.json", "w"), indent=1)
    print(json.dumps({"plants_own_null": out, "eye_null_quantiles": eye}, indent=0))


def holm(pvals, alpha):
    idx = sorted(range(len(pvals)), key=lambda i: pvals[i])
    m = len(pvals)
    passed = [False] * m
    for k, i in enumerate(idx):
        if pvals[i] <= alpha / (m - k):
            passed[i] = True
        else:
            break
    return passed


def cmd_eye():
    prep = json.load(open("out/prep.json"))
    nulls = {f: json.load(open(f"out/null_{f}.json")) for f in ("F1", "F3")}
    cells = []
    for (deck, dirn), pack in packs_for(prep).items():
        pos = pos_of(pack)
        for fname in ("F1", "F3"):
            fr = Frame(prep["frames"][fname])
            g, order = fr.score_G(pos, want_order=True)
            pc = fr.panel_costs_P(pos)
            for policy, sc in (("G", g), ("P", max(pc))):
                nd = nulls[fname][policy]
                p = (1 + sum(1 for v in nd if v <= sc)) / (NNULL + 1)
                c = {"deck": deck, "dir": dirn, "frame": fname, "policy": policy, "score": sc, "p": p}
                if policy == "G":
                    c["optimal_order"] = [NAMES[i] for i in order]
                    prof = fr.rank_profile(pos, order)
                    c["rank_profile"] = [r for _, _, r in prof]
                else:
                    c["panel_costs"] = dict(zip(NAMES, pc))
                cells.append(c)
    ps = [c["p"] for c in cells]
    hp = holm(ps, 0.01)
    for c, h in zip(cells, hp):
        c["holm_pass"] = h
    # decision
    sig = False
    unclear = False
    for c in cells:
        if not c["holm_pass"]:
            continue
        if c["deck"] == "D":
            twin = [x for x in cells if x["deck"] == "D9" and x["dir"] == c["dir"] and x["frame"] == c["frame"]
                    and x["policy"] == c["policy"]][0]
            if c["score"] < twin["score"]:
                sig = True
            else:
                unclear = True
        else:
            unclear = True
    verdict = "SIGNAL" if sig else ("UNCLEAR" if unclear else "NOTHING")
    nullsum = {}
    for f in ("F1", "F3"):
        for pol in ("G", "P"):
            v = sorted(nulls[f][pol])
            nullsum[f + pol] = {"min": v[0], "q01": v[int(.01 * (NNULL - 1))], "q05": v[int(.05 * (NNULL - 1))],
                                "median": v[NNULL // 2], "max": v[-1],
                                "mean": round(sum(v) / len(v), 3)}
    out = {"cells": cells, "verdict": verdict, "null_summary": nullsum, "menu": 16}
    json.dump(out, open("out/eye.json", "w"), indent=1)
    for c in cells:
        print(c["deck"], c["dir"], c["frame"], c["policy"], "score", c["score"], "p", c["p"], "holm", c["holm_pass"])
    print("null", json.dumps(nullsum))
    print("verdict", verdict)


if __name__ == "__main__":
    import os
    os.makedirs("out", exist_ok=True)
    cmd = sys.argv[1]
    {"prep": cmd_prep, "tiny": cmd_tiny, "plants": cmd_plants, "power": cmd_plants_power,
     "invariance": cmd_invariance, "eye": cmd_eye}.get(cmd, lambda: cmd_null(sys.argv[2]))()
