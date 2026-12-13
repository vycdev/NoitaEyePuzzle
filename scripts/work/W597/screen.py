"""From root: python3 -B scripts/work/W597/screen.py"""
import sys, random, hashlib, json, statistics, time
from pathlib import Path
from itertools import permutations, product
from collections import Counter, defaultdict

sys.path.insert(0,'scripts/work/W583')
from inputs import load, shuffle, hist, clean, names, free, starts, runs, atlas, L
out=Path('results/work/W597')
pairs=list(permutations(range(9),2))
bits=[bin(i).count("1") for i in range(512)]
def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W597|{arm}|{i}'.encode()).digest(),'big'))

def hall(a,b,c):
    return (min(a,b,c)>0 and bits[a|b]>=2 and bits[a|c]>=2
            and bits[b|c]>=2 and bits[a|b|c]>=3)

def disjoint(a,b,c):
    return not (a&b or b&c or c&a)

def cycles(p):
    rows=[{} for _ in range(83)]
    for j,(v,ix) in enumerate(zip(p,starts)):
        for t in ix:
            u,x=v[t:t+2]
            rows[u][x]=rows[u].get(x,0)|(1<<j)
    hits={}
    for x,row in enumerate(rows):
        for y,a in row.items():
            if y<=x: continue
            for z,b in rows[y].items():
                if z>x and (c:=rows[z].get(x)) and hall(a,b,c):
                    hits[x,y,z]=(a,b,c)
    return hits

def replay(p):
    # Sparse multiply A_i A_j with middle rank retained. Evaluate trace
    # against nonzero entries of A_k only. Store panel triples per orbit.
    incoming=[defaultdict(set) for _ in p]
    outgoing=[defaultdict(set) for _ in p]
    close=defaultdict(set)
    for k,(v,rs) in enumerate(zip(p,runs)):
        for l,h in rs:
            for a,b in zip(v[l:h-1],v[l+1:h]):
                incoming[k][b].add(a)
                outgoing[k][a].add(b)
                close[b,a].add(k)
    match=defaultdict(set)
    for i,j in pairs:
        left,right=incoming[i],outgoing[j]
        for b in left.keys() & right.keys():
            for a in left[b]:
                for c in right[b]:
                    for k in close.get((a,c),()):
                        if k==i or k==j: continue
                        t=(a,b,c)
                        s=(i,j,k)
                        d=t.index(min(t))
                        match[t[d:]+t[:d]].add(s[d:]+s[:d])
    return match,close

def measure(p,audit=True):
    hits=cycles(p)
    if audit:
        m,close=replay(p)
        assert hits.keys()==m.keys()
        for (x,y,z),s in m.items():
            lists=close[y,x],close[z,y],close[x,z]
            assert hits[x,y,z]==tuple(sum(1<<j for j in w) for w in lists)
            assert s=={t for t in product(*lists) if len(set(t))==3}
    return len(hits),sum(disjoint(*w) for w in hits.values())

def draw(arm,i):
    q=shuffle(p,rng(arm,i))
    assert hist(q)==counts
    for v,w,f in zip(p,q,free):
        assert clean(w) and all(t in f or a==b for t,(a,b) in enumerate(zip(v,w)))
    return measure(q)

def compare(x,ref):
    n=sum(v>=x for v in ref)
    return dict(observed=x,ge=n,p=(n+1)/(len(ref)+1),mean=statistics.mean(ref),
                sd=statistics.stdev(ref),hist=sorted(Counter(ref).items()))

def geometry():
    expected=[]
    for name,n in zip(names,L):
        mask=[False]*24+[True]*(n-24)
        for t in atlas:
            for label,(l,h) in zip(t['bodies'],t['coordinates']):
                if label==name: mask[l:h]=[False]*(h-l)
        expected.append([i for i in range(n-1) if mask[i] and mask[i+1]])
    assert expected==starts
    for a,b,c in product(range(16),repeat=3):
        assert hall(a,b,c)==any(a>>i&b>>j&c>>k&1 for i,j,k in permutations(range(4),3))
    return dict(zip(names,[[len(f),len(s)] for f,s in zip(free,starts)]))

if __name__=='__main__':
    start=time.perf_counter()
    p=load()
    counts=hist(p)
    report=dict(geometry=geometry())
    for arm in ['neg','pos']:
        trials=[]
        for i in range(24):
            scores=[draw('neg',i)[0]] if arm=='neg' else [draw(f'pos-{i}',j)[0] for j in range(64)]
            ref=[draw(f'ref-{arm}-{i}',j)[0] for j in range(199)]
            trials.append(dict(**compare(max(scores),ref),index=scores.index(max(scores)),scores=scores))
        report[arm]=trials
        report[arm+'Calls']=sum(t['p']<=.05 for t in trials)
        print(arm,report[arm+'Calls'],flush=True)
    report['calibrated']=report['posCalls']>=18 and report['negCalls']<=2
    eye=measure(p)
    ref=[draw('eye',i) for i in range(999)]
    report['primary']=compare(eye[0],[r[0] for r in ref])
    report['forced']=compare(eye[1],[r[1] for r in ref])
    report['nullPairs']=ref
    hits=cycles(p)
    matches,_=replay(p)
    report['witnesses']=[]
    for t,w in sorted(hits.items()):
        sites=[[(names[j],i) for j,v in enumerate(p) for i in starts[j] if v[i:i+2]==[x,y]]
                for x,y in zip(t,t[1:]+t[:1])]
        report['witnesses'].append(dict(ranks=t,sites=sites,forced=disjoint(*w),assignments=sorted(matches[t])))
    report['loss']={}
    for j in range(9):
        lost={t for t,w in hits.items() if not hall(*(a&~(1<<j) for a in w))}
        assert lost=={t for t,s in matches.items() if all(j in triple for triple in s)}
        report['loss'][names[j]]=len(lost)
    report['seconds']=time.perf_counter()-start
    print({k:report[k] for k in ['geometry','primary','forced','loss','seconds']})
    (out/'primary.json').write_text(json.dumps(report)+'\n')
