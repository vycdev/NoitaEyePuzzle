"""Supplied synthetic controls. Tiny exhaustive encryption uses physical decks."""
import itertools
from collections import Counter
import random
import time
from inputs import SEED, Cell, books, cells, save
from search import Budget,Index,Position,test,combine


def encode(cell,text,key):
    d = list(cell.deck)
    out = []
    for c in text:
        r,a = key[c]
        assert r
        out.append(d[r])
        d[r],d[0] = d[0],d[r]
        d = [d[s] for s in cell.q[a]]
    return bytes(out)


def toy_cell(rng,m):
    def perm(n):
        return rng.sample(range(n),n)
    return Cell('tiny',1,bytes(perm(m)),tuple(bytes([0]+rng.sample(range(1,m),m-1))
                                            for _ in range(2)))


def assignments(m,n):
    for sites in itertools.permutations(range(1,m),n):
        for bits in itertools.product(range(2),repeat=n):
            yield dict(enumerate(zip(sites,bits)))


def exhaustive(rng):
    totals = Counter()
    tiers = ((3,2),(4,4),(6,6))
    for m,n in [(4,3),(5,3),(6,4)]:
        keys = list(assignments(m,n))
        for t in range(36):
            cell = toy_cell(rng,m)
            source = bytes(rng.choices(range(n),k=10))
            starts = list(range(5))
            idx = Index(source,starts,3)
            key = rng.choice(keys)
            wire = [encode(cell,source[i:i+6],key) for i in rng.choices(starts,k=2)]
            if t%3==0:
                wire[1] = bytes(rng.choices(range(m),k=6))
            if t%3==1:
                wire[0] = encode(cell,source[:6],rng.choice(keys))
            observed = test(cell,idx,wire,tiers)
            expect = [Counter() for _ in tiers]
            for k in keys:
                msgs = [encode(cell,source[i:i+6],k) for i in starts]
                totals['injections_x_bits'] += 1
                for a,(u,v) in enumerate(tiers):
                    xs = [i for i in starts if msgs[i][:u]==wire[0][:u]]
                    ys = [j for j in starts if msgs[j][:v]==wire[1][:v]]
                    expect[a].update(itertools.product(xs,ys))
            assert observed['cap'] is None
            assert observed['pairs']==list(map(len,expect))
            for a,(u,v) in enumerate(tiers):
                # Full-table multiplicity divided by unobserved completions.
                ways = 0
                for (i,j),vfull in expect[a].items():
                    used = len(set(source[i:i+u]+source[j:j+v]))
                    factor = 1
                    for missing in range(used,n):
                        factor *= 2*(m-1-missing)
                    assert vfull%factor==0
                    ways += vfull//factor
                assert ways==observed['path_pairs'][a]
                totals['nonempty_tiers'] += int(ways>0)
                totals['tiers'] += 1
            totals['packets'] += 1
    return totals


def planted_key(rng,n,m=83):
    slots = rng.sample(range(38,m),n)
    bits = [0,0,1]+rng.choices(range(2),k=n-3)
    return dict(enumerate(zip(slots,bits)))


def plants(rng):
    totals = Counter()
    for lang,source,starts,_ in books():
        n = max(source)+1
        idx = Index(source,starts[:512])
        for nr,cell in enumerate(cells()):
            for same in (False,True):
                i,j = rng.sample(starts[:512],2)
                if same:
                    j = i
                key = planted_key(rng,n)
                texts = [source[k:k+64] for k in (i,j)]
                assert len(set(texts[0]+texts[1]))>2
                assert len({key[c][1] for c in texts[0]+texts[1]})==2
                wire = [encode(cell,p,key) for p in texts]
                assert all(x!=y for w in wire for x,y in zip(w,w[1:]))
                result = test(cell,idx,wire)
                assert result['score']==64 and result['cap'] is None
                totals[lang+'_pairs'] += 1
                totals['same' if same else 'distinct'] += 1
                totals['payload_chars'] += 128
                totals['max_visits'] = max(totals['max_visits'],result['visits'])
                for msg,w in zip(texts,wire):
                    pos = Position(cell,Budget())
                    assert len(list(pos.extend(w,msg,0,0,64,pos.start,key)))==1
    return totals


def conflict(rng):
    totals = Counter()
    for cell in cells():
        key = planted_key(rng,3)
        idx = Index(b'\0\1\0\2'*16,[0])
        x = encode(cell,idx.text,key)
        assert test(cell,idx,[x,x],budget=Budget(1))['cap']=='visits'
        assert test(cell,idx,[x,x],budget=Budget(joins=0))['cap']=='joins'
        for change in ['reader','action','zero']:
            bad = key.copy()
            if change=='reader':
                bad[0],bad[1] = key[1],key[0]
            if change=='action':
                bad[0] = key[0][0],1-key[0][1]
            y = encode(cell,idx.text,bad)
            if change=='zero':
                y = bytes([cell.deck[0]]) + y[1:]
            assert x!=y
            got = test(cell,idx,[x,y])
            if change!='zero':
                assert all(row['hits'] for row in got['local'])
            assert got['score']==0 and got['cap'] is None
            totals[change] += 1
        totals['caps'] += 2
    assert combine({0:(2,1)},{1:(2,1)})[1]=='collision'
    assert combine({0:(2,1)},{0:(2,0)})[1]=='binding'
    assert combine({0:(2,1)},{0:(3,1)})[1]=='binding'
    return totals


if __name__=='__main__':
    start = time.perf_counter()
    rng = random.Random(SEED)
    result = dict(tiny=exhaustive(rng),plants=plants(rng),faults=conflict(rng))
    result['seconds'] = time.perf_counter()-start
    print(result)
    save('controls',result)
