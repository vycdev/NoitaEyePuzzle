"""Small stand-alone verifier for W683's first-exit proof.

Only needs data/derived/trigrams.csv and results/work/W683/robust.csv.
No generated files, experiment imports or C++ tools. Run with assertions.
"""
import csv
from functools import lru_cache
from itertools import product
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
P = 2147483647
DEAL = [50,80,36,76,63,34,27,77,33]


@lru_cache(None)
def swaps(previous, size, mode, draws):
    """Starting at absolute address previous+1, on size slots."""
    at = previous
    out = []
    for high in range(size-1,size-1-draws,-1):
        at += 1
        z = 234899046*pow(16807,at,P)%P
        if mode=='F':
            j = (high+1)*z//P
        else:
            q,rem = divmod(high*z,P)
            j = q+(2*rem>P)
        out.append((high,j))
    return out


@lru_cache(None)
def row(stop,base,mode,g,before):
    cards = list(base)
    cards.remove(g)
    q = swaps(before,82,mode,81)
    for i,j in q:
        cards[i],cards[j] = cards[j],cards[i]
    return cards


def observations(name,panels):
    n,base,mode,build,frame,update = name.split('-')
    stop = int(n)
    deck = list(range(83))
    for i,j in swaps(0,83,'R',stop):
        deck[i],deck[j] = deck[j],deck[i]
    assert deck[74:]==DEAL
    init = tuple(deck if base=='D' else range(83))
    start = {'c1':1,'sent':2,'skip':2,'c3':3}[frame]
    for m,w in enumerate(panels):
        # The first visit is found with a direct list search. Each lazy
        # row pays for the earlier distinct sources and earlier reshuffles.
        parents = w[start-1:-1]
        for g in sorted(set(parents)):
            index = parents.index(g)
            if build=='L':
                blocks = len(set(parents[:index]))
                if update=='mix':
                    blocks += index
                before = stop+81*blocks+82*(frame=='sent' and update=='mix')
            else:
                before = stop+81*(g if build=='N' else deck.index(g))
            c = start+index
            r = row(stop,init,mode,g,before).index(w[c])
            yield m,c,r


def check(cert,obs,wires):
    mask = cert['mask']
    chosen = set()
    for m,c,r in obs:
        if mask=='late' and (c<25 or any(x in DEAL for x in wires[m][c-1:c+1])):
            continue
        if mask in ('even','odd') and c%2!=(mask=='odd'):
            continue
        chosen.add((m,c,r))
    witnesses = [tuple(map(int,t.split('/'))) for t in cert['witnesses'].split()]
    count = int(cert['matching'])
    assert len(witnesses)==count and set(witnesses)<=chosen
    assert len({wires[m][c-1] for m,c,r in witnesses})==count
    assert len({r for m,c,r in witnesses})==count
    if mask in ('even','odd'):
        assert len({(m,j) for m,c,r in witnesses for j in (c-1,c)})==2*count
    sources = set(map(int,cert['cover_g'].split()))
    ranks = set(map(int,cert['cover_r'].split()))
    assert len(sources)+len(ranks)==count
    assert all(wires[m][c-1] in sources or r in ranks for m,c,r in chosen)
    return count


def main():
    before = perf_counter()
    if not __debug__:
        raise RuntimeError('Assertions required')
    names='east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    wires=[[] for _ in names]
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            v=int(record['digits_base5'],5)
            w=wires[names.index(record['message'])]
            assert v==int(record['value']) and len(w)==int(record['index'])
            w.append(v)
    assert [w[0] for w in wires]==DEAL and all(w[1:3]==[66,5] for w in wires)
    with (ROOT/'results/work/W683/robust.csv').open() as f:
        certs={(v['setting'],v['mask']):v for v in csv.DictReader(f)}
    assert len(certs)==416
    measurements={'eager':[],'lazy':[]}
    for stop,base,mode,build in product(('9','82'),'ND','RF','NDL'):
        events=list(product(('c1','sent','c3'),('keep','move','swap','mix')))+[('skip','mix')]
        for frame,op in events:
            params=(stop,base,mode,build)
            raw='-'.join((*params,frame,op))
            # Only a mixed lazy table can change allocation draw addresses.
            group=raw if build=='L' and op=='mix' else '-'.join(
                (*params,'sent' if frame=='skip' else frame,'keep'))
            obs=list(observations(raw,wires))
            sizes=[check(certs[group,tag],obs,wires) for tag in ('all','late','even','odd')]
            measurements['lazy' if build=='L' else 'eager'].append(
                [sizes[0],sizes[1],max(sizes[2:]),len(set(r for m,c,r in obs))])
    for key,rows in measurements.items():
        low=list(map(min,zip(*rows)))
        assert low[0]>37
        print(key,len(rows),'min matching, late, better parity, support',low)
    print('Verified 312 settings in',round(perf_counter()-before,3),'seconds')


if __name__=='__main__':
    main()
