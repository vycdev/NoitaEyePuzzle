"""Descriptive control with the same opening, frequencies and no doubles."""
from collections import Counter
import itertools
import json
import sys
from random import Random
from time import perf_counter
import frames
import lags
import run


def main():
    start = perf_counter()
    msgs = frames.inputs()
    bases = frames.decks()
    rng = Random(713)
    labels = [run.key(machine)+'_'+str(q)+'_'+arm for machine in frames.MACHINES
              for q in (2,3) for arm in ('start','late')]
    stats = Counter()
    data = []
    summaries = []
    previous = 0
    if '--resume' in sys.argv:
        saved = json.loads((frames.OUT/'late_null.json').read_text())
        assert saved['labels']==labels
        data,summaries = saved['cells'],saved['depth']
        stats = Counter(saved['stats'])
        previous = saved['seconds']
    extended = []
    for i in range(1,100):
        v = lags.clean_null(msgs,rng)
        assert all(Counter(a)==Counter(b) and a[:25]==b[:25] for a,b in zip(v,msgs))
        # Only c1..c24 are locked. The first randomized column can
        # happen to extend a length-24 match and must not be redrawn.
        extra = [[a,b] for a,b in itertools.combinations(range(3),2) if v[a][25]==v[b][25]]
        if extra:
            extended.append([i,extra])
        if i<=len(data):
            continue
        packet = []
        depth = [10,10]
        for name,f,u in frames.MACHINES:
            y,bad = frames.packet(bases[name],f,u,v,check=False)
            for a,b in itertools.combinations(range(9),2):
                n = frames.opening(a,b)-(2 if f=='F2' else 0)
                assert y[a][:n]==y[b][:n] and (y[a][n]==y[b][n])==([a,b] in extra)
            assert not bad
            for q,arm in itertools.product((2,3),(0,1)):
                cells = []
                for L in range(1,11):
                    s = (22 if f=='F2' else 24) if arm else L
                    z,_ = lags.one(y,L,s,q)
                    stats[z['status']] += 1
                    stats['tried'] += z['tried']
                    cells.append([z['dim'],z['largest'],z['status']])
                    if z['dim']>1:
                        depth[arm] = min(depth[arm],L-1)
                assert [r[0] for r in cells]==sorted(r[0] for r in cells)
                packet.append(cells)
        summaries.append(depth)
        data.append(packet)
        if i%5==0 or i in (1,99):
            print(i,depth,stats,round(perf_counter()-start,3),flush=True)
            frames.save('late_null.json',dict(labels=labels,depth=summaries,stats=stats,
                        fields=['dim','largest','status'],cells=data,extended=extended,seconds=round(previous+perf_counter()-start,3)))


if __name__=='__main__':
    main()
