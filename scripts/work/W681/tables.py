"""Follow-up 4. Fixed-length table boundaries and their physical realizations."""
import time
from itertools import product
from collections import defaultdict
import numpy as np
from common import (P, A, S, OFF, old, save, pm, nulls, predecessors,
                    shuffle, independently_shuffle)
from expanded import cover, summarize
from imports import load
from tier1_game_seeded_xgak import removal_shuffle, expand


def seeds():
    return np.unique([g[3] for g in load('origins')['groups']])


def schedule():
    programs = defaultdict(list)
    for k,m,first,remove,init in product([27,30,74,82,83],[82,83],
                                        ['none','order','aux'],[False,True],[0,1]):
        before = {'none':0, 'order':k, 'aux':83}[first]
        d = init + (before-1+remove if before else 0) + k*(m-1+remove)
        programs[d].append((k,m,first,remove,init))
    return dict(sorted(programs.items()))


def physical(seed, program):
    k,m,first,remove,init = program
    s = pm(seed) if init else seed
    game = dict(A=A,P=P,draw=old.draw)
    sizes = {'none':[], 'order':[k], 'aux':[83]}[first]+[m]*k
    cards = []
    for n in sizes:
        if remove:
            result, end = removal_shuffle(range(n),s,game)
            pool, check = list(range(n)), []
            while pool:
                s = pm(s)
                j = int(len(pool)*(s*4.656612875e-10))
                check.append(pool[j])
                pool = pool[:j]+pool[j+1:]
            assert tuple(check)==result and s==end
        else:
            result, log = shuffle(s,n)
            assert independently_shuffle(s,n)==(result,log)
            s = log[-1][0]
        assert sorted(result)==list(range(n))
        cards.append(result)
    if (k,m,first,remove,init)==(83,82,'aux',True,0):
        initial, rows, end = expand(seed,game)
        assert s==end and initial==cards[0]
        for r,row in enumerate(rows):
            assert [r]+[v+(v>=r) for v in cards[r+1]]==list(row)
    assert shuffle(s)==independently_shuffle(s)
    return s,len(sizes)


def run():
    t0 = time.perf_counter()
    starts = seeds()
    programs = schedule()
    targets = cover(starts, programs)
    x = starts.copy()
    check = []
    for d in range(1,max(programs)+1):
        y = x*A
        x = (y&P)+(y>>31)
        x = (x&P)+(x>>31)
        if d in programs:
            check.append(x)
    assert np.array_equal(np.unique(check),targets)
    plants, blocks = [], 0
    for d, group in programs.items():
        for program in group:
            seed = int(starts[(31+len(plants)*179)%len(starts)])
            t,n = physical(seed,program)
            assert t==pow(A,d,P)*seed%P and t in targets
            plants.append((program,d,seed,t))
            blocks += n
    assert len(plants)==120
    draws = np.array(nulls(),dtype=np.int64)
    score = summarize(targets,draws.astype(np.uint32))
    inverse = set()
    for d in programs:
        p = draws * pow(A,-d,P) % P
        loc = np.searchsorted(starts,p)
        inverse.update(np.flatnonzero(starts[loc % len(starts)]==p).tolist())
    assert sorted(inverse)==score['null_indices']
    pre = predecessors(S, programs)
    hits = []
    for d,s in pre.items():
        if s in starts:
            for pr in programs[d]:
                assert physical(s,pr)[0]==S
                hits.append((s,pr,d))
    assert bool(hits)==(S in targets)
    result = dict(offsets=len(programs), included_primary=sorted(set(OFF)&programs.keys()),
                  distinct_pairs=len(starts)*len(programs), programs=programs, plants=plants,
                  setup_permutations=blocks, coverage=score, predecessors=pre, hits=hits,
                  elapsed_s=time.perf_counter()-t0)
    save('tables.json',result)
    print({k:v for k,v in result.items() if k not in ('programs','plants','predecessors')})


if __name__ == '__main__':
    run()
