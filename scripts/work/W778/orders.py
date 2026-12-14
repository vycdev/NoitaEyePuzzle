"""Follow-up 9: enumerate all tail orders conditional on the same nine-card set."""
import itertools
from collections import Counter
import math
import time

import numpy as np
from common import DK, E, SPEC, ref_trace, output, rng
from geometry import physical, tail
from ordered_deal import lineage


def layouts():
    labels = sorted(DK['D9'][74:])
    # The only movable cards are the nine dealt and the undealt tail complement.
    vacant = sorted(set(labels)-set(range(74,83)))
    free = sorted(set(range(74,83))-set(labels))
    positions = vacant+list(range(74,83))
    base = np.arange(83,dtype=np.int16)
    perm = np.array(list(itertools.permutations(labels)),np.int16)
    cards = np.tile(base,(len(perm),1))
    u = np.arange(len(perm))
    for j in range(8,-1,-1):
        wanted = perm[:,j]
        where = np.argmax(cards[:,positions]==wanted[:,None],axis=1)
        k = np.asarray(positions)[where]
        assert np.all(k<=74+j)
        cards[u,k],cards[:,74+j] = cards[:,74+j].copy(),cards[u,k]
    assert np.array_equal(cards[:,74:],perm)
    assert np.all(np.sort(cards[:,vacant],axis=1)==np.array(free))
    observed = np.flatnonzero((perm==DK['D9'][74:]).all(1))
    assert len(observed)==1 and cards[observed[0]].tolist()==DK['D9']
    assert np.all(np.sort(cards,axis=1)==base)
    return cards,positions,vacant,free,int(observed[0])


def shifted(pos,a,b):
    # All three differences of tail positions must coincide (zero is allowed).
    dx = (pos[a[0]]-pos[b[0]])%82
    test = (pos[a[1]]-pos[b[1]])%82==dx
    if isinstance(test,np.ndarray):
        if not test.any():
            return False
    elif not test:
        return False
    return test & ((pos[a[2]]-pos[b[2]])%82==dx)


def calculate(cards,positions,groups,frame):
    perm = np.argsort(cards[:,positions],axis=1)
    # Map each tag to its actual physical slot, using scalar positions where fixed.
    pos = list(range(83))
    for j,tag in enumerate(positions):
        pos[tag] = np.asarray(positions,np.int16)[perm[:,j]]
    assert 5 not in positions and 66 not in positions and 0 not in positions
    if frame==2:
        pos[0],pos[5] = 5,0
    else:
        pos[0],pos[66],pos[5] = 66,5,0
    tally = np.zeros((len(cards),2),np.int16)
    # Filter by necessary residue intersections before checking all orders.
    possible = {k:set(positions) if k in positions else {v} for k,v in enumerate(pos)}
    diff = {(i,j):({0} if i==j else {(u-v)%82 for u in possible[i] for v in possible[j] if u!=v})
            for i in range(83) for j in range(83)}
    detail = []
    for (c,a,b),pairs in groups.items():
        if not set.intersection(*(diff[x,y] for x,y in zip(a,b))):
            continue
        hit = np.broadcast_to(shifted(pos,a,b),(len(cards),))
        tally[:,0] += hit*len(pairs)
        tally[:,1] += hit
        if hit.any():
            detail.append(dict(c=c,tags=[list(a),list(b)],pairs=pairs,n=int(hit.sum())))
        if (c,a,b)==(13,(19,48,67),(66,13,32)) and frame==2:
            assert hit.all()
        if (c,a,b)==(40,(66,47,44),(81,17,14)) and frame==2:
            assert np.array_equal(hit,cards[:,36]==81)
            assert hit.sum()==math.factorial(9)//6
    return tally,detail


def main():
    t0 = time.perf_counter()
    cards,positions,vacant,free,obs = layouts()
    groups = lineage()
    u = ref_trace(E,SPEC['D9.F2U0'])
    basis = tail(DK['D9'],2)
    result = {}
    counts = []
    for f in (2,3):
        data,detail = calculate(cards,positions,groups,f)
        print(f,detail,flush=True)
        for i in [obs]+rng('orders',f).sample(range(len(cards)),100):
            assert physical(cards[i],f,u,basis)==tuple(data[i])
        result[f'F{f}'] = detail
        counts.append(data)
    full = np.column_stack(counts)
    dist = Counter(map(tuple,full.tolist()))
    multiplicities = Counter(Counter(map(tuple,cards[:,vacant].tolist())).values())
    assert multiplicities=={504:720}
    assert full[obs].tolist()==[5,2,0,0]
    result.update(n=len(cards),order_id=obs,vacant=vacant,complement=free,
                  occupancy=[int(np.sum(cards[:,k]==81)) for k in vacant],
                  head_multiplicity=sorted(multiplicities.items()),F2_F3_joint=[[*k,v] for k,v in sorted(dist.items())],
                  raw_max_ge5=int((full[:,[0,2]].max(1)>=5).sum()),
                  grouped_max_ge2=int((full[:,[1,3]].max(1)>=2).sum()),
                  seconds=time.perf_counter()-t0)
    print(result['F2_F3_joint'],result['seconds'])
    output('orders',result)


if __name__ == '__main__':
    main()
