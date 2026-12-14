"""Reversible conditional test on the retained wires and finite transition checks."""
from collections import Counter, defaultdict
from itertools import permutations, product
from math import lcm
import subprocess
import time

import numpy as np

import forks


def geometry(w):
    seen = defaultdict(list)
    for i, v in enumerate(w):
        for x, code in enumerate(zip(v, v[1:])):
            assert code[0] != code[1]
            seen[code].append((i, x))
    shared = {code: matches for code, matches in seen.items() if len({a for a, _ in matches}) > 1}
    frozen = {(a, x+d) for matches in shared.values() for a, x in matches for d in [0, 1]}
    mobile = [(i, x) for i, v in enumerate(w) for x in range(len(v)) if (i, x) not in frozen]
    return mobile, shared


def tiny():
    receipts = []
    for initial in [((0, 1, 2, 1, 3), (0, 1, 3, 0, 2)), ((0, 1, 0, 2), (1, 2, 3, 1)),
                    ((0, 1, 2, 3), (0, 1, 3, 2), (0, 1, 3, 0))]:
        mobile, shared = geometry(initial)
        rows = [[x for j, x in mobile if j == i] for i in range(len(initial))]

        def fill(i, values):
            a = list(initial[i])
            for x, u in zip(rows[i], values):
                a[x] = u
            return tuple(a)

        opts = [{fill(i, p) for p in permutations([v[x] for x in rows[i]])}
                for i, v in enumerate(initial)]
        states = sorted(w for w in product(*opts)
                        if all(a != b for v in w for a, b in zip(v, v[1:])) and geometry(w)[1] == shared)
        index = {s: i for i, s in enumerate(states)}
        M = np.zeros((len(states), len(states)), dtype=np.int64)
        unit = lcm(*(max(1, len(r)**2) for r in rows))
        for i, w in enumerate(states):
            for panel, row in enumerate(rows):
                if not row:
                    M[i, i] += unit
                for x, y in product(row, repeat=2):
                    v = list(w[panel])
                    v[x], v[y] = v[y], v[x]
                    target = w[:panel]+(tuple(v),)+w[panel+1:]
                    M[i, index.get(target, i)] += unit//(len(row)**2)
        assert np.array_equal(M, M.T)
        assert np.all(M.sum(axis=0) == len(initial)*unit)
        receipts.append(dict(states=len(states), moves=int((M>0).sum()-len(states)),
                             denominator=len(initial)*unit))
    return receipts


def score_locations(rs, mobile, w, mat):
    keys = {k: j for j, k in enumerate(mobile)}
    vals = np.zeros((len(mat), 4), dtype=int)
    movable = Counter()
    for cut in (2, 3):
        places = set()
        for i, x, j, val in forks.sides(rs, cut):
            if (i, x) in keys:
                places.add((i, x))
                movable["incidences"+str(cut)] += 1
                movable["hits"+str(cut)] += int(val in [forks.LABELS[i], forks.LABELS[j]])
                u = mat[:, keys[i, x]]
            else:
                u = np.full(len(mat), w[i][x])
            partner = u == forks.LABELS[j]
            vals[:, 2*(cut-2)] += partner | (u == forks.LABELS[i])
            vals[:, 2*(cut-2)+1] += partner
        movable["physical"+str(cut)] = len(places)
    return vals, movable


def distribution(w, rs, length, seed):
    mobile, shared = geometry(w)
    original = np.array([w[i][x] for i, x in mobile], dtype=np.int16)
    packet = "".join(" ".join(map(str, [len(row)]+row))+"\n" for row in w).encode()
    binary = forks.ROOT / "generated/work_W694/conditional"
    result = subprocess.run([binary, str(length), str(seed)], input=packet, stdout=subprocess.PIPE, check=True)
    table = np.fromstring(result.stdout, dtype=np.int16, sep=" ").reshape(20000, len(mobile)+1)
    hub = table[0, 1:].copy()
    accepted = table[:, 0]
    mat = table[:, 1:]
    mat[0] = original
    scores, counts = score_locations(rs, mobile, w, mat)
    # Check every output's margins, adjacency and exact cross-panel digram locations.
    all_rows = []
    for i, row in enumerate(w):
        v = np.tile(np.array(row, dtype=np.int16), (len(mat), 1))
        cols = [k for k, (p, x) in enumerate(mobile) if p == i]
        pos = [mobile[k][1] for k in cols]
        v[:, pos] = mat[:, cols]
        assert np.all(np.sort(v, axis=1) == np.sort(row))
        assert np.all(v[:, :-1] != v[:, 1:])
        all_rows.append(v)
    # Compare every cross-panel match via a per-sample panel bit mask.
    for lo in range(0, len(mat), 500):
        rows = np.arange(500)[:, None]
        mask = np.zeros((500, 83**2), dtype=np.int16)
        digrams = []
        for i, panel in enumerate(all_rows):
            curr = panel[lo:lo+500]
            code = curr[:, :-1]*83+curr[:, 1:]
            mask[rows, code] |= 1 << i
            digrams.append(code)
        for i, code in enumerate(digrams):
            common = mask[rows, code] != 1 << i
            expect = [(u, v) in shared for u, v in zip(w[i], w[i][1:])]
            assert np.all(common == expect)
            assert np.all(code[:, expect] == np.array([83*u+v for u, v in zip(w[i], w[i][1:])
                                                        if (u, v) in shared]))
    # Independent fork-by-fork rescans, including coordinates and actual scores.
    for k in range(0, len(mat), 250):
        sample = [v[k].tolist() for v in all_rows]
        assert geometry(sample) == (mobile, shared)
        found = forks.scan(sample)
        assert [f[:5] for f in found] == [f[:5] for f in rs]
        chk = forks.summary(found, forks.LABELS)
        assert scores[k].tolist() == [chk[c[-1]][c[:-1]]["score"] for c in forks.COLS]
    rows = {}
    for c, v in zip(forks.COLS, scores.T):
        ge = int((v[1:] >= v[0]).sum())
        rows[c] = dict(hist=np.bincount(v[1:]).tolist(), observed=int(v[0]), mean=float(v[1:].mean()),
                       ge=ge, p=(ge+1)/len(v))
    return dict(seed=seed, length=length, scores=rows, movable=counts, shared_digrams=len(shared),
                mobile=len(mobile), accepted_fraction=float(accepted[1:].mean()/length),
                hub_accepted=int(accepted[0]), hub_distance=int((hub!=original).sum()),
                mean_distance=float((mat[1:]!=original).sum(axis=1).mean()),
                mean_from_hub=float((mat[1:]!=hub).sum(axis=1).mean()),
                changed_at_least_once=int((mat[1:]!=original).any(axis=0).sum()),
                slow_checks=length*4, geometry_checks=len(mat), rescans=len(range(0, len(mat), 250)))


if __name__ == "__main__":
    start = time.perf_counter()
    out = dict(finite_checks=tiny())
    w = forks.inputs()
    rs = forks.scan(w)
    tails = {}
    for length, seed in [(8192, 6943001), (512, 6943002)]:
        obj = distribution(w, rs, length, seed)
        out[str(length)] = obj
        tails.update({str(length)+"_"+c: d["p"] for c, d in obj["scores"].items()})
    out["holm"] = forks.holm(tails)
    out["seconds"] = time.perf_counter()-start
    print(out)
    forks.write("conditional.json", out)
