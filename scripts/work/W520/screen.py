"""W520 frozen two-null test. Run from repository root with python3 -B."""
import csv, hashlib, itertools, json, random, sys, time
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, 'scripts')
import corpus

OUT = Path('results/work/W520')
ATLAS = Path('results/eye_passage_context_atlas_20261029/ATLAS.json')
P = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
L = dict(zip(P,[98,102,117,101,136,123,118,119,113]))
A = json.loads(ATLAS.read_text())['rows']


def rng(arm, case):
    return random.Random(int.from_bytes(hashlib.sha256(f'W520|{arm}|{case}'.encode()).digest(),'big'))


def inputs():
    js = corpus.load()
    rows = iter(csv.reader(open('data/derived/trigrams.csv')))
    next(rows)
    b = {}
    for p,n in zip(P,corpus.NAMES):
        m = js[n]
        t = corpus.triangles(m['rows'])
        assert t == m['trigrams']
        for d in t:
            assert next(rows) == [n,str(d['index']),str(d['row_pair']),d['type'],
                                  ''.join(map(str,d['digits'])),str(d['value'])]
        v = [d['value'] for d in t]
        assert v == m['values'] and v[1]==66 and len(v)==L[p]+1
        b[p]=v[1:]
        assert legal(b[p])
    assert next(rows,None) is None and len(set(sum(b.values(),[])))==83
    return b


def legal(x):
    return all(a!=b for a,b in zip(x,x[1:]))


def design(b):
    mask = {p:set(range(24)) for p in P}
    for r in A:
        for p,(i,j) in zip(r['bodies'],r['coordinates']):
            assert 24<=i<j<=L[p]
            mask[p].update(range(i,j))
    assert len(A)==18 and sum(len(s)-24 for s in mask.values())==363
    free = {p:[i for i in range(L[p]) if i not in mask[p]] for p in P}
    seen, dup, sides = {}, {}, {}
    for r in A:
        x,y = [b[p][i:j] for p,(i,j) in zip(r['bodies'],r['coordinates'])]
        f = dict(zip(x,y))
        assert len(x)==len(y) and len(f)==len(set(y))==r['distinct']
        assert list(map(f.get,x))==y and f==dict(r['forward_map'])
        for side in 'LR':
            k = r['id']+side
            legs=[]
            for p,(i,j) in zip(r['bodies'],r['coordinates']):
                idx=[]
                for u in (range(i-1,i-21,-1) if side=='L' else range(j,j+20)):
                    if u not in free[p]: break
                    idx.append(u)
                legs.append((p,tuple(idx)))
            key=tuple(sorted((p,tuple(sorted(v))) for p,v in legs))
            if key in seen:
                dup[k]=seen[key]
            else:
                seen[key]=k
                sides[k]=(legs,f,{v:v for v in f.values()})
    return free,sides,dup


def filters(b,s):
    legs,*maps=s
    return [[(i,m[b[p][i]]) for i in idx if b[p][i] in m]
            for (p,idx),m in zip(legs,maps)]


def score(x,y):
    # Sparse matching grid. Longest increasing chain and diagonal streak.
    from bisect import bisect_left
    ends=[]
    prev={}
    sub=0
    for a in x:
        cur={}
        for j in range(len(y)-1,-1,-1):
            if a!=y[j]: continue
            h=bisect_left(ends,j)
            if h==len(ends): ends.append(j)
            else: ends[h]=j
            cur[j]=prev.get(j-1,0)+1
            sub=max(sub,cur[j])
        prev=cur
    return len(ends),sub


def replicate(keys,sides):
    return any(len({p for k in pair for p,_ in sides[k][0]})==4
               for pair in itertools.combinations(keys,2))


def total(b,sides):
    gains={}
    for k,s in sides.items():
        x,y=filters(b,s)
        if min(len(x),len(y))>=3:
            a,d=score([v for _,v in x],[v for _,v in y])
            gains[k]=a-d
    return sum(gains.values()),gains


def shuffle_N(b,free,g):
    z={}
    for p in P:
        x=b[p][:]
        v=[x[i] for i in free[p]]
        while True:
            g.shuffle(v)
            for i,a in zip(free[p],v): x[i]=a
            if legal(x): break
        z[p]=x
    return z


def strata(b,sides):
    groups=defaultdict(list)
    for p in P:
        for i,v in enumerate(b[p]):
            sig=tuple((k,v in m) for k,(legs,f,h) in sides.items()
                      for (q,idx),m in zip(legs,[f,h]) if p==q and i in idx)
            if any(ok for k,ok in sig): groups[p,sig].append(i)
    return [(p,idx) for (p,_),idx in groups.items()]


def order(b,groups,g):
    z={p:v[:] for p,v in b.items()}
    for p,idx in groups:
        v=[b[p][i] for i in idx]
        g.shuffle(v)
        for i,a in zip(idx,v): z[p][i]=a
    return z


def test(b,free,sides,prefix=''):
    obs,gains=total(b,sides)
    eligible=replicate(gains,sides)
    rep=replicate([k for k,v in gains.items() if v],sides)
    groups=strata(b,sides)
    hist={}
    for a in ['N','order']:
        c=Counter()
        for i in range(999):
            g=rng(prefix+a,i)
            z=shuffle_N(b,free,g) if a=='N' else order(b,groups,g)
            c[total(z,sides)[0]]+=1
        hist[a]=dict(sorted(c.items()))
    tails=[(1+sum(v for k,v in c.items() if k>=obs))/1000 for c in hist.values()]
    return dict(obs=obs,gains=gains,eligible=eligible,rep=rep,hist=hist,tails=tails,
                hit=rep and min(tails)<=.025 and max(tails)<=.05)


def choose(sides):
    caps={k:min(14,len(f),*(len(v) for p,v in legs)) for k,(legs,f,h) in sides.items()}
    keys=[k for k in caps if caps[k]>=6]
    opts=[]
    for n in range(1,5):
        for ks in itertools.combinations(keys,n):
            if len({p for k in ks for p,_ in sides[k][0]})==2*n:
                opts.append((-sum(caps[k] for k in ks),ks))
    return {k:caps[k] for k in min(opts)[1]}


def plant(b,free,sides,chosen,kind,i):
    g=rng(kind,i)
    z=shuffle_N(b,free,g)
    if kind=='background': return z
    for k,n in chosen.items():
        legs,f,h=sides[k]
        while True:
            vals=g.sample(sorted(f),n)
            for t,(p,idx) in enumerate(legs):
                seq=[f[a] if t else a for j,a in enumerate(vals) if j%4!=1+2*t]
                if kind.endswith('random'): g.shuffle(seq)
                for j,v in zip(idx,seq): z[p][j]=v
            if all(legal(z[p]) for p,_ in legs): break
    return z


if __name__=='__main__':
    start=time.monotonic()
    b=inputs()
    free,sides,dup=design(b)
    chosen=choose(sides)
    active=sides
    if 'controls' in sys.argv:
        rows={}
        for kind in ['copy','random','background']:
            rows[kind]=[test(plant(b,free,sides,chosen,kind,i),free,active,f'{kind}|{i}|')
                        for i in range(24)]
            print(kind,sum(r['hit'] for r in rows[kind]),flush=True)
        name='controls'
    else:
        rows=test(b,free,active)
        rows.update(chosen=chosen,dup=dup,flanks={k:[s[0],filters(b,s)] for k,s in sides.items()},
                    groups=strata(b,active))
        print(rows)
        name='screen'
    print(time.monotonic()-start)
    (OUT/(name+'.json')).write_text(json.dumps(rows,indent=1)+'\n')
