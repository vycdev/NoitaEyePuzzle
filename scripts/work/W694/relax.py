"""Audit the margin-preserving sampler with a fixed equality pattern."""
import time
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product, permutations, combinations
from math import comb, prod
import subprocess

import numpy as np

import conditional
import forks


def components(w):
    free, common = conditional.geometry(w)
    blocks = []
    for occurrences in common.values():
        for off in [0, 1]:
            group = {(a, x+off) for a, x in occurrences}
            for other in list(blocks):
                if group & other:
                    group |= other
                    blocks.remove(other)
            blocks.append(group)
    return free, sorted(sorted(b) for b in blocks)


def relation(w):
    return sorted(sorted(occ) for occ in conditional.geometry(w)[1].values())


def moves(w, free, block):
    # All genuine changes using this one class and singleton donors.
    a, x = block[0]
    u = w[a][x]
    m = Counter(i for i, j in block)
    choices = set.intersection(*(set(w[i]) for i in m))
    d = {v: prod(comb(w[i].count(v), k) for i, k in m.items()) for v in choices}
    for v in sorted(choices-{u}):
        options = [list(combinations([(i, y) for i, y in free if i == panel and w[i][y] == v], k))
                   for panel, k in m.items()]
        for selection in product(*options):
            duplicate = [list(row) for row in w]
            for i, y in block:
                duplicate[i][y] = v
            for subset in selection:
                for i, y in subset:
                    duplicate[i][y] = u
            proposal = tuple(map(tuple, duplicate))
            prob = Fraction(1, max(d[u], d[v])*sum(count > 0 for count in d.values()))
            yield proposal, v, prob


def valid(w, geom):
    return all(a != b for row in w for a, b in zip(row, row[1:])) and relation(w) == geom


def tiny():
    cases = []
    for initial in [((0, 1, 2, 1), (0, 1, 3, 2)), ((0, 1, 0, 1, 2, 3, 2), (0, 1, 3, 2)),
                    ((0, 1, 2, 3, 2), (0, 1, 3, 2, 3))]:
        target = relation(initial)
        free, groups = components(initial)
        states = {w for w in product(*(sorted(set(permutations(row))) for row in initial))
                  if valid(w, target)}
        graph = defaultdict(Fraction)
        for w in states:
            remaining = Fraction(1)
            for group in groups:
                for v, _, p in moves(w, free, group):
                    if v in states:
                        graph[w, v] += p/len(groups)
                        remaining -= p/len(groups)
            assert remaining >= 0
            graph[w, w] += remaining
        for (u, v), p in list(graph.items()):
            assert graph[v, u] == p and p > 0
        cases.append(dict(states=len(states), moves=len(graph)-len(states)))
    assert sum(c["moves"] for c in cases) > 0
    return cases


def single_steps(w, free, groups):
    a, x = 7, 89-26
    b, y = 1, 101-26
    geom = relation(w)
    block = next(g for g in groups if (a, x) in g)
    assert (b, y) in free
    info = {}
    for name, cells in [("W4_c89", block), ("W1_c101", [(b, y)])]:
        attempts = 0
        success = Counter()
        for v, z, _ in moves(w, free, cells):
            attempts += 1
            if valid(v, geom):
                success[z] += 1
        info[name] = dict(group=[[forks.IDS[i], j+26] for i, j in cells],
                          proposed=attempts, legal=sum(success.values()), alternatives=dict(success))
    return info


def validate(samples, w):
    rows = []
    offset = 0
    for v in w:
        chunk = samples[:, offset:offset+len(v)]
        assert np.all(np.sort(chunk, axis=1) == np.sort(v))
        assert np.all(chunk[:, 1:] != chunk[:, :-1])
        rows.append(chunk)
        offset += len(v)
    # All original cross edges retained AND total edge count unchanged.
    common = relation(w)
    old_count = sum(sum(i != j for (i, x), (j, y) in combinations(occ, 2)) for occ in common)
    for start in range(0, len(samples), 500):
        hist = np.zeros((500, 83**2), dtype=np.int16)
        ix = np.arange(500)[:, None]
        count = np.zeros(500, dtype=int)
        codes = []
        for mat in rows:
            piece = mat[start:start+500]
            dig = 83*piece[:, :-1]+piece[:, 1:]
            codes.append(dig)
            count += hist[ix, dig].sum(axis=1)
            np.add.at(hist, (ix, dig), 1)
        assert np.all(count == old_count)
        for occ in common:
            a, x = occ[0]
            for b, y in occ[1:]:
                assert np.array_equal(codes[a][:, x], codes[b][:, y])
    return rows, old_count


def run():
    t0 = time.perf_counter()
    w = forks.inputs()
    free, groups = components(w)
    out = dict(tiny=tiny(), local=single_steps(w, free, groups))
    print(out, flush=True)
    pack = [str(n) for row in w for n in [len(row), *row]]
    pack.append(str(len(groups)))
    for group in groups:
        pack.append(str(len(group)))
        pack.extend(str(v) for cell in group for v in cell)
    raw = subprocess.run([forks.ROOT / "generated/work_W694/relax"],
                         input=" ".join(pack).encode(), stdout=subprocess.PIPE, check=True).stdout
    t1 = time.perf_counter()
    block, checked, other = raw.rstrip().rsplit(b"\n", 2)
    samples = np.fromstring(block, dtype=np.int16, sep=" ").reshape(20000, -1)
    orig = np.array(sum(w, []))
    out["hub_distance"] = int((samples[0] != orig).sum())
    tables, out["cross_pairs"] = validate(samples, w)
    out["endpoints_and_hub_checked"] = len(samples)
    hdr = ["proposals", "singleton_moves", "class_proposals", "class_legality_checks", "class_moves"]
    for k, line in [("slow_audit", checked), ("rest", other)]:
        out[k] = dict(zip(hdr, map(int, line.split()), strict=True))
    samples[0] = orig
    sites = [(i, x) for i, v in enumerate(w) for x in range(len(v))]
    rs = forks.scan(w)
    scores, _ = conditional.score_locations(rs, sites, w, samples)
    out["changed_counts"] = {f"{forks.IDS[i]}_c{x+26}": int((tables[i][:, x] != w[i][x]).sum())
                             for i, x, j, v in forks.sides(rs, 2) if v in (forks.LABELS[i], forks.LABELS[j])}
    out["changed_at_least_once"] = int(np.any(samples != orig, axis=0).sum())
    out["mean_distance"] = float((samples[1:] != orig).sum(axis=1).mean())
    out["scores"] = {}
    for c, v in zip(forks.COLS, scores.T):
        ge = int((v[1:] >= v[0]).sum())
        out["scores"][c] = dict(observed=int(v[0]), mean=float(v[1:].mean()), ge=ge,
                                p=(ge+1)/len(v), hist=np.bincount(v[1:]).tolist())
    out["holm"] = forks.holm({k: v["p"] for k, v in out["scores"].items()})
    for k in range(0, len(samples), 250):
        sample = [v[k].tolist() for v in tables]
        recs = forks.scan(sample)
        assert [f[:5] for f in recs] == [f[:5] for f in rs]
        direct = forks.summary(recs, forks.LABELS)
        assert scores[k].tolist() == [direct[c[-1]][c[:-1]]["score"] for c in forks.COLS]
    out["seconds"] = dict(through_simulation=t1-t0, audit=time.perf_counter()-t1)
    print(out)
    forks.write("relax.json", out)


if __name__ == "__main__":
    run()
