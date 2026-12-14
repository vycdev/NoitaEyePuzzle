"""Diagnostic on physical exits with at least three panel-specific alternatives."""
from collections import defaultdict
from itertools import combinations, product
import time

import numpy as np

import forks


def context_groups(wires):
    contexts = defaultdict(list)
    for i, w in enumerate(wires):
        for x in range(2, len(w)):
            contexts[tuple(w[x-2:x])].append((i, x))
    found = {}
    for members in contexts.values():
        for group in combinations(members, 3):
            if len({i for i, x in group}) < 3 or len({wires[i][x] for i, x in group}) < 3:
                continue
            n = 2
            while min(x for i, x in group) > n and len({wires[i][x-n-1] for i, x in group}) == 1:
                n += 1
            found[group] = n
    return found


def cliques(rs):
    lengths = {((i, x), (j, y)): n for i, j, x, y, n, u, v in rs}
    found = {}
    for (a, b), n in lengths.items():
        for (c, d), m in lengths.items():
            if b == c and (a, d) in lengths:
                found[(a, b, d)] = min(n, m, lengths[a, d])
    return found


def brute(wires):
    found = {}
    for xyz in product(*(range(2, len(w)) for w in wires)):
        if len({w[x] for w, x in zip(wires, xyz)}) != 3:
            continue
        for n in range(2, min(xyz)+1):
            if len({w[x-n:x] for w, x in zip(wires, xyz)}) == 1:
                found[tuple(enumerate(xyz))] = n
    return found


def test(wires, labels, draws):
    groups = context_groups(wires)
    rs = forks.scan(wires)
    assert groups == cliques(rs)
    partners = defaultdict(set)
    for group in groups:
        for i, x in group:
            partners[i, x].update(j for j, _ in group if j != i)
    out = dict(groups=[dict(exits=[[forks.IDS[i], x+26, wires[i][x]] for i, x in group],
                            suffix_length=n) for group, n in groups.items()],
               n=len(groups), physical=len(partners))
    ps = {}
    for col in ["either", "other"]:
        matches = []
        support = set()
        for (i, x), js in partners.items():
            for j in js:
                if wires[i][x] == labels[j] or (col == "either" and wires[i][x] == labels[i]):
                    matches.append((i, x))
                    support.add(tuple(sorted((i, j))))
        obs = len(set(matches))
        assert obs <= forks.summary(rs, labels)["2"][col]["physical"]
        info = dict(observed=obs, pairs=len(support), hits=[[forks.IDS[i], x+26] for i, x in sorted(set(matches))])
        for kind, choices in draws.items():
            values = np.zeros(len(choices), dtype=np.int32)
            for (i, x), js in partners.items():
                candidates = js | ({i} if col == "either" else set())
                values += np.any(choices[:, sorted(candidates)] == wires[i][x], axis=1)
            if kind == "order":
                assert values[0] == obs
            ge = int((values >= obs).sum())
            extra = int(kind == "tuple")
            p = (ge+extra)/(len(values)+extra)
            ps[kind+"_"+col] = p
            info[kind] = dict(p=p, ge=ge, histogram=np.bincount(values).tolist())
        out[col] = info
    out["holm"] = forks.holm(ps)
    return out


if __name__ == "__main__":
    start = time.perf_counter()
    # Full ternary triples of length three. Also exercise overlapping and nested suffixes.
    cases = hits = 0
    for wires in product(list(product(range(3), repeat=3)), repeat=3):
        expect = brute(wires)
        assert expect == context_groups(wires)
        hits += len(expect)
        cases += 1
    for endings in product(range(3), repeat=3):
        wires = [(i, 1, 0, e, 1, 0, i, 1, 0, e) for i, e in enumerate(endings)]
        expect = brute(wires)
        assert expect == context_groups(wires) == cliques(forks.scan(wires + [()] * 6))
        hits += len(expect)
        cases += 1
    draws = forks.samples(forks.LABELS)
    plant = [[2*(i//3), 2*(i//3)+1, forks.LABELS[3*(i//3)+(i+1)%3]] for i in range(9)]
    positive = test(plant, forks.LABELS, draws)
    assert positive["n"] == 3 and positive["other"]["observed"] == positive["either"]["observed"] == 9
    result = test(forks.inputs(), forks.LABELS, draws)
    print(result)
    forks.write("triples.json", dict(tiny_cases=cases, tiny_triples=hits, positive=positive, eye=result,
                                     seconds=time.perf_counter()-start))
