"""Follow-up 1. Sample from W771 N1 by factored rejection, with no mixing assumption."""
import itertools
from collections import Counter
import time

import numpy as np
from common import N, E, TMP, READ, rng, score, output, LEN, NCLK
from decision import calibrated, decide
from nulls import validate


def factor(S):
    edges = [(i, int(j)) for i in range(S.ns) for j in S.NB[i] if i < j < S.ns]
    internal = [[] for _ in S.units]
    outer = []
    for i, j in edges:
        u, v = S.unit_of[i], S.unit_of[j]
        if u == v and u >= 0:
            internal[u].append((S.pos_in[i], S.pos_in[j]))
        else:
            outer.append((i, j))
    assert len(outer) + sum(map(len, internal)) == S.nmust
    return internal, outer


def permitted(v, edges):
    if not edges:
        return np.ones(len(v), bool)
    a, b = np.array(edges).T
    return np.all(v[:, a] != v[:, b], axis=1)


def toy():
    # fixed head, shared prefix and shared window, repeated values in a private unit
    s = N.Structure([[6,0,1,2,3,2,1,0],[7,0,1,3,2,1,2,0]], windows={(0,1):(5,7)},
                    fixed_upto=0, start=lambda p,q: 0, maxlag=0)
    inside, outside = factor(s)
    choices = [np.array(list(itertools.permutations(s.val[u]))) for u in s.units]
    def collect(perms, test):
        values = Counter()
        for x in itertools.product(*perms):
            v = s.val.copy()
            for u, y in zip(s.units, x):
                v[u] = y
            if test(v):
                values[tuple(v)] += 1
        return values
    a = collect(choices, lambda v:N.valid(s,v))
    b = collect([v[permitted(v, rules)] for v, rules in zip(choices, inside)],
                lambda v:permitted(v[None], outside)[0])
    assert len(a) > 1 and a == b and len(set(a.values())) == 1
    return dict(arrangements=len(a), accepted=sum(a.values()), total=int(np.prod(list(map(len,choices)))))


def draw(s, n, seed):
    g = np.random.default_rng(rng(seed).getrandbits(128))
    internal, outer = factor(s)
    tried = np.zeros(len(internal), int)
    total = keep = 0
    while keep < n:
        m = 512
        v = np.tile(s.val, (m,1))
        for j, (u, ed) in enumerate(zip(s.units, internal)):
            need = m
            while need:
                # Geometric rejection on internal edges, in independent vector batches.
                k = max(need, 128)
                a = g.permuted(np.tile(s.val[u], (k,1)), axis=1)
                tried[j] += k
                b = a[permitted(a, ed)][:need]
                v[m-need:m-need+len(b), u] = b
                need -= len(b)
        total += m
        good = v[permitted(v, outer)]
        if len(good):
            yield good[:n-keep]
            keep += len(good)
    print('full attempted', total, 'valid', keep, flush=True)
    draw.info = dict(full=total, valid=keep, unit_draws=tried.tolist(),
                     internal=list(map(len, internal)), outer=len(outer))


def breakdown(a, table):
    d = decide(a, table)
    single = d['reader_flags'][:,:,1]
    # For the observed calibration, Hb2 is the only flag possible and the first Holm threshold is binding.
    assert not d['flags'][:,[0,2,3]].any()
    assert np.array_equal(single.all(1), d['flags'][:,1])
    groups = {'RF':[0], 'SD':[1,2,7,8], 'U0':[3,5,9,11], 'U1':[4,6,10,12]}
    yes = {g:single[:, idx].all(1) for g,idx in groups.items()}
    keys = ['+'.join(g for g in groups if not yes[g][j]) or 'pass' for j in range(len(a))]
    return dict(n=len(a), failures=Counter(keys), per_reader=single.sum(0).tolist(),
                Rmax=np.bincount(a[:,:,1].max(1)).tolist())


def main():
    t0 = time.perf_counter()
    check = toy()
    table = calibrated()
    S = N.Structure(E, maxlag=0)
    arr = []
    for x in draw(S, 9999, 'exact'):
        assert not N.violations(S, x).any()
        v = np.full((len(x),9,NCLK),-1,np.int16)
        for i, slots in enumerate(S.slot):
            v[:,i,:LEN[i]] = x[:, slots]
        for pack in v.tolist():
            validate([row[:n] for row,n in zip(pack,LEN)], True)
        arr.append(score(v, audit=1))
    a = np.concatenate(arr)
    assert a.shape == (9999,13,2) and (a>=0).all()
    np.save(TMP/'exact.npy',a)
    res = {k:breakdown(b,table) for k,b in np.load(TMP/'nulls.npz').items() if k != 'N773'}
    res['exact'] = breakdown(a, table)
    joint = {name:[[x,y,v] for (x,y),v in sorted(Counter(map(tuple,a[:,j].tolist())).items())]
             for j,name in enumerate(READ)}
    print(res)
    output('exact', dict(counts=res, toy=check, sampler=draw.info, joint=joint, seconds=time.perf_counter()-t0))


if __name__ == '__main__':
    main()
