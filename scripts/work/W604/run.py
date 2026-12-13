from collections import Counter
import json, random, hashlib
from time import perf_counter
from common import OUT,TMP,seed,eyes,legal,shuffled,pooled
from parse import scan,tiny

def plant(i,lengths):
    rng=random.Random(seed('plant',i))
    a,b,c,d=rng.sample([x for x in range(83) if x!=66],4)
    other=sorted(set(range(83))-{a,b,c,d})
    while True:
        base=[]
        for j,n in enumerate(lengths):
            r=[]
            for _ in range(n):
                x=rng.choice(other)
                while x==(r[-1] if r else 66): x=rng.choice(other)
                r.append(x)
            base.append(r)
        # One nested pair in panel 0. Remaining panels cycle 1-3
        # disjoint pairs, with type triggered by panel parity.
        left=rng.randrange(1,lengths[0]-8)
        x,y,z=base[0][left+1:left+6:2]
        base[0][left:left+7]=[a,x,c,y,d,z,b]
        for j,r in enumerate(base[1:],1):
            o,e=(a,b) if j%2 else (c,d)
            for k in range(rng.randint(1,3)):
                s=rng.randrange(27*k,27*k+10)
                r[s]=o
                r[s+rng.randint(2,15)]=e
        versions={'valid':base}
        for name in ('cross','missing','empty'):
            r=base[0].copy()
            if name=='cross': r[left+4],r[left+6]=b,d
            if name=='missing': r[left+6]=rng.choice(other)
            if name=='empty': r[left+3],r[left+4]=d,y
            versions[name]=[r]+base[1:]
        def unique(rows):
            if not all(map(legal,rows)): return False
            v=Counter(tuple(r.count(t) for r in rows) for t in range(83))
            return (0,)*9 not in v and all(v[tuple(r.count(t) for r in rows)]==1 for t in other)
        if all(map(unique,versions.values())): break
    out={}
    for name,rows in versions.items():
        stats,hits=scan(rows)
        assert hits==([tuple(sorted(((a,b),(c,d))))] if name=='valid' else [])
        assert stats['cover']==(name!='missing')
        assert stats['balanced']==(name in ('valid','empty'))
        out[name]=stats
    return out

def summary(stats):
    return {k:dict(sorted(Counter(s[k] for s in stats).items())) for k in stats[0]}

def main():
    start=perf_counter()
    small=tiny()
    lengths=[97,101,116,100,135,122,117,118,112]
    controls=[plant(i,lengths) for i in range(24)]
    # Exercise exact pooled sampler on tiny, exhaustively countable case.
    from itertools import permutations
    expected={p for p in permutations((66,1,1,2,3)) if legal(p[:2]) and legal(p[2:])}
    test=Counter(r[0]+r[1] for _,r in pooled([[66,1],[1,2,3]],'tiny',5000))
    assert set(test)==expected
    rows,pins=eyes()
    assert list(map(len,rows))==lengths
    actual,hits=scan(rows)
    print(actual,hits,flush=True)
    data=dict(tiny=small,plants={name:summary([d[name] for d in controls]) for name in controls[0]},
              sampler={' '.join(map(str,k)):test[k] for k in sorted(expected)},
              pins=pins,lengths=lengths,eye=actual,hits=hits)
    for name in ('N','pool'):
        if name=='N':
            samples=[shuffled(rows,i) for i in range(999)]
            assert all(list(map(Counter,draw))==list(map(Counter,rows)) for draw in samples)
        else:
            bulk=(TMP/'draws.json').read_bytes()
            draws=json.loads(bulk)
            data['draws']=dict(sha256=hashlib.sha256(bulk).hexdigest(),bytes=len(bulk),
                               attempts=sum(a for a,r in draws))
            samples=[r for a,r in draws]
        assert len(samples)==999
        assert all(list(map(len,s))==lengths and all(map(legal,s)) and
                   Counter(x for r in s for x in r)==Counter(x for r in rows for x in r) for s in samples)
        stats=[scan(s)[0] for s in samples]
        data[name]=dict(hist=summary(stats),upper=(1+sum(s['hits']>=actual['hits'] for s in stats))/1000)
        print(name,data[name])
    data['seconds']=perf_counter()-start
    (OUT/'main.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data['seconds'])

if __name__=='__main__': main()
