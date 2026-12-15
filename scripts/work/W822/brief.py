"""Standalone 16-cell contradiction. Standard library only, no generated inputs.

Run python3 -B scripts/work/W822/brief.py from the root. This checks sufficiency.
See certificate.py for minimality and the full runner for the free-reader test.
"""
import json
from pathlib import Path

P, G, S = 2147483647, 16807, 234899046


def chronological_orders():
    prior = Path('results/work/W718')
    grid = json.loads((prior/'grid_check.json').read_text())['rows']
    free = json.loads((prior/'simple.json').read_text())['records'][-1]
    plans = [(seed,(d,i,j),[(u+t*v)%83 for t in range(81,-1,-1)])
             for u,v,d,i,j,_,_,_,seed in grid]
    chain = list(reversed(free['backwards']))
    plans.append((chain[0]['predecessor'],free['triple'],[r['hold'] for r in chain]))
    assert len(plans)==167
    for x,(d,i,j),holds in plans:
        table = []
        for h in holds:
            pool = [z for z in range(83) if z!=h]
            first = {}
            for _ in range(4096):
                x = G*x%P
                z = ((82*d+i)*x+j*P)//(d*P)
                if z!=h:
                    first[z] = True
                if len(first)==81:
                    break
            assert len(first)==81
            first.update(dict.fromkeys(pool))
            table.append(tuple(pool.index(z) for z in first))
        assert x==S
        yield table
        yield table[::-1]


def possible(deck,wire,table,slots):
    # Every occurrence may independently choose either direction.
    live = {deck}
    for c in wire:
        after = set()
        for d in live:
            r = d.index(c)
            if r in slots:
                q = table[r-1]
                rest = d[1:r]+d[:1]+d[r+1:]
                new = [None]*82
                for a,b in enumerate(q):
                    new[b] = rest[a]
                after.add((c,)+tuple(new))
                after.add((c,)+tuple(rest[b] for b in q))
        live = after
    return bool(live)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    docs = json.loads(Path('data/derived/messages.json').read_text())['messages']
    one,four = [docs[key]['values'][1:n+1] for key,n in [('east1',5),('east4',11)]]
    x = S
    d = list(range(83))
    starts = []
    for i in range(82,0,-1):
        x = x*G%P
        k = (i*x+P//2)//P
        d[i],d[k] = d[k],d[i]
        if i in (74,1):
            starts.append((tuple(d),0))
            b = d.copy()
            k = b.index(5)
            b[k],b[0] = b[0],b[k]
            starts.append((tuple(b),2))
    n = e1 = both = 0
    for table in chronological_orders():
        for deck,skip in starts:
            for a in (27,30):
                for slots in (range(1,1+a),{1+82*j//a for j in range(a)}):
                    n += 1
                    if possible(deck,one[skip:],table,slots):
                        e1 += 1
                        both += possible(deck,four[skip:],table,slots)
    print(n,e1,both)
    assert (n,e1,both)==(5344,264,0)
