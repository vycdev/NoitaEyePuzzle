"""Independent panel shuffles conditioned on counts and no adjacent repeats."""
from collections import defaultdict
import random
import time

import numpy as np

import forks


def indexed(w):
    by_digram = defaultdict(list)
    rs = []
    for j, v in enumerate(w):
        for y in range(2, len(v)):
            key = v[y-2]*83+v[y-1]
            for i, x, u in by_digram[key]:
                if i == j or v[y] == u:
                    continue
                n = 2
                while x > n and y > n and w[i][x-1-n] == v[y-1-n]:
                    n += 1
                rs.append((i, j, x, y, n, u, v[y]))
            by_digram[key].append((j, y, v[y]))
    return rs


def stats(rs):
    summary = forks.summary(rs, forks.LABELS)
    counts = dict(exactly2=summary["2"]["forks"]-summary["3"]["forks"], long=summary["3"]["forks"])
    for k in ("2", "3"):
        counts["physical"+k] = summary[k]["physical"]
        for col in ("either", "other"):
            counts[col+k] = summary[k][col]["score"]
            counts[col+k+"_pairs"] = summary[k][col]["pairs"]
    return counts


def simulate():
    start = time.perf_counter()
    original = forks.inputs()
    rng = random.Random(6946001)
    draws = [0]*9
    obs = stats(forks.scan(original))
    values = defaultdict(list)
    replayed = 0
    for case in range(19999):
        w = []
        for i, row in enumerate(original):
            shuffled = list(row)
            while True:
                rng.shuffle(shuffled)
                draws[i] += 1
                if all(a != b for a, b in zip(shuffled, shuffled[1:])):
                    break
            w.append(shuffled)
        rs = indexed(w)
        if case % 200 == 0:
            assert sorted(rs) == forks.scan(w)
            assert all(sorted(v) == sorted(s) for v, s in zip(w, original))
            replayed += 1
        for name, count in stats(rs).items():
            values[name].append(count)
    summary = {}
    tails = {}
    for name, counts in values.items():
        v = np.array(counts)
        row = dict(observed=obs[name], hist=np.bincount(v).tolist(), mean=float(v.mean()),
                   se=float(v.std(ddof=1)/np.sqrt(len(v))),
                   q025_median_q975=np.quantile(v, [.025,.5,.975], method="inverted_cdf").tolist())
        if name in forks.COLS:
            row["ge"] = int((v >= row["observed"]).sum())
            tails[name] = row["p"] = (row["ge"]+1)/20000
        summary[name] = row
        print(name, {k: v for k, v in row.items() if k != "hist"})
    out = dict(seed=6946001, n=19999, attempts=draws, replayed=replayed, columns=summary,
               holm=forks.holm(tails), seconds=time.perf_counter()-start)
    forks.write("background.json", out)
    print(out["seconds"])


if __name__ == "__main__":
    simulate()
