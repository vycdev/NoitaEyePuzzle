"""Exact assignment distributions and maximum attainable rejection counts for W694."""
from collections import Counter
from itertools import permutations
from math import perm
import random
import time

import numpy as np

import forks


def assignment_hist(w):
    # Iterate labels, assigning to at most one panel. Descending masks mean
    # states constructed with this label are never used as sources this step.
    n, m = w.shape
    poly = [Counter() for _ in range(1 << n)]
    poly[0][0] = 1
    for label, column in enumerate(w.T.tolist()):
        for mask in range((1 << n)-2, -1, -1):
            if not poly[mask]:
                continue
            for i, inc in enumerate(column):
                if mask & (1 << i):
                    continue
                target = poly[mask | (1 << i)]
                for v, c in poly[mask].items():
                    target[v+inc] += c
    hist = [poly[-1][i] for i in range(max(poly[-1])+1)]
    assert sum(hist) == perm(m, n)
    assert sum(k*c for k, c in enumerate(hist))*m == sum(hist)*int(w.sum())
    return hist


def rook_hist(table):
    # Expand z^score as product over panels of 1+(z^w-1).
    # Assign only positive cells. An injection on r specified panels
    # extends to (m-r)_(n-r) ordered draws for every remaining term.
    n = len(table)
    m = len(table[0])
    states = {(0, 0): 1}
    for j in range(m):
        active = [(1 << i, row[j]) for i, row in enumerate(table) if row[j]]
        if not active:
            continue
        additions = Counter()
        for (used, degree), coeff in states.items():
            for bit, val in active:
                if not used & bit:
                    additions[used ^ bit, degree+val] += coeff
                    additions[used ^ bit, degree] -= coeff
        for key, coeff in additions.items():
            states[key] = states.get(key, 0)+coeff
    answer = Counter()
    for (used, degree), coeff in states.items():
        r = used.bit_count()
        answer[degree] += coeff*perm(m-r, n-r)
    return [answer[i] for i in range(max(answer)+1)]


def tiny():
    rng = random.Random(69401)
    total = 0
    for m in range(1, 8):
        for n in range(1, m+1):
            for _ in range(6):
                a = [[rng.randrange(4) for _ in range(m)] for _ in range(n)]
                hist = Counter(sum(a[i][j] for i, j in enumerate(ids))
                               for ids in permutations(range(m), n))
                assert [hist[i] for i in range(max(hist)+1)] == assignment_hist(np.array(a)) == rook_hist(a)
                total += 1
    return total


def tail(hist, x, add=0):
    return (add+sum(hist[x:]))/(sum(hist)+add)


def critical(hist, add=0):
    # At len(hist) the observed score would exceed every simulated value.
    return {str(alpha): next((x for x in range(len(hist)+add) if tail(hist, x, add) <= alpha), None)
            for alpha in (.01, .01/8)}


def count_decisions(observed, broad, narrow, extra, pair_counts):
    # Costs are tiny if evaluated per unique joint score vector.
    profiles, counts = np.unique(observed, axis=0, return_counts=True)
    by_column = {c: 0 for c in forks.COLS}
    total = 0
    table = []
    for profile, count in zip(profiles.tolist(), counts.tolist()):
        raw = {}
        for j, x in enumerate(profile):
            raw["order"+str(j)] = tail(narrow[j], x)
            raw["tuple"+str(j)] = tail(broad[j], x, extra)
        adj = forks.holm(raw)
        both = [j for j in range(4) if max(adj["order"+str(j)], adj["tuple"+str(j)]) <= .01]
        supports = pair_counts[np.all(observed == profile, axis=1)]
        for j in both:
            by_column[forks.COLS[j]] += int(sum(supports[:, j] >= 3))
        passed = int(np.any(supports[:, both] >= 3, axis=1).sum())
        table.append(dict(profile=profile, n=count, max_pairs=supports.max(axis=0).tolist(),
                          both_holm=both, with_support=passed))
        total += passed
    return dict(passed=total, n=len(observed), by_column=by_column, profiles=table)


def run():
    start = time.perf_counter()
    out = dict(tiny=tiny())
    rs = forks.scan(forks.inputs())
    draws = forks.samples(forks.LABELS)
    primary = forks.test(rs, forks.LABELS, draws)
    w = forks.weights(rs)
    order_scores = forks.score(w, draws["order"])
    support = np.zeros_like(order_scores)
    for i, j in forks.PAIRS:
        subset = [r for r in rs if r[:2] == (i, j)]
        if subset:
            support += (forks.score(forks.weights(subset), draws["order"]) > 0)
    narrow, exact, simulated = [], [], []
    for j, c in enumerate(forks.COLS):
        narrow.append(assignment_hist(w[:, forks.LABELS, j]))
        assert narrow[j] == primary["nulls"]["order"][c]["histogram_from_zero"]
        assert narrow[j] == rook_hist(w[:, forks.LABELS, j].tolist())
        exact.append(assignment_hist(w[:, :, j]))
        assert exact[j] == rook_hist(w[:, :, j].tolist())
        simulated.append(primary["nulls"]["tuple"][c]["histogram_from_zero"])
        maximum = len(narrow[j])-1
        obs = int(order_scores[0, j])
        out[c] = dict(exact_hist=exact[j], exact_total=sum(exact[j]), exact_ge=sum(exact[j][obs:]),
                      exact_p=tail(exact[j], obs), exact_mean=int(w[:, :, j].sum())/83,
                      order_critical=critical(narrow[j]), simulation_critical=critical(simulated[j], 1),
                      exact_critical=critical(exact[j]), dealt_max=maximum, max_pairs=int(support[:, j].max()),
                      order_p_at_max=tail(narrow[j], maximum),
                      tuple_p_at_max=tail(simulated[j], maximum, 1),
                      exact_p_at_max=tail(exact[j], maximum))
        print(c, {k: v for k, v in out[c].items() if k != "exact_hist"})
    out["fixed_simulation"] = count_decisions(order_scores, simulated, narrow, 1, support)
    out["fixed_exact"] = count_decisions(order_scores, exact, narrow, 0, support)
    out["seconds"] = time.perf_counter()-start
    print(out["seconds"], out["fixed_simulation"]["passed"], out["fixed_exact"]["passed"])
    forks.write("attainability.json", out)


if __name__ == "__main__":
    run()
