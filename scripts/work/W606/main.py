"""Run from root with python3 -B scripts/work/W606/main.py."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path
import hashlib, json, random, sys, time
sys.path.insert(0,'scripts/work/W536')
import screen, replay

OUT = Path('results/work/W606')
names = screen.NAMES

def load():
    x,h,_ = screen.load()
    assert replay.physical()[:2] == (x,h)
    assert all(legal(m) for m in x)
    return x,list(screen.runs(x,h))

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W606|{arm}|{i}'.encode()).digest(),'big'))

def legal(m):
    return all(a!=b for a,b in zip(m,m[1:]))

def blocks(runs,law):
    groups=defaultdict(list)
    for p,a,b in runs:
        groups[p if law=='M' else (p,a)].extend(range(a,b))
    return [(g if law=='M' else g[0],I) for g,I in groups.items()]

def shuffle(x,B,r,condition=True):
    y=[m[:] for m in x]
    for p,I in B:
        vals=[x[p][i] for i in I]
        while True:
            r.shuffle(vals)
            for i,v in zip(I,vals):
                y[p][i]=v
            if not condition or legal(y[p]):
                break
    return y

def events(x,runs):
    out=[]
    for p,a,b in runs:
        where=defaultdict(list)
        for i in range(a,b):
            where[x[p][i]].append(i)
        for v,L in where.items():
            for i,j,k in zip(L,L[1:],L[2:]):
                if i+k==2*j:
                    out.append((p,v,i,j-i))
    return sorted(out)

def expand(x,runs):
    out=[]
    for p,a,b in runs:
        m=x[p]
        for j in range(a+1,b-1):
            v=m[j]
            for d in range(1,min(b-j,j-a+1)):
                if m[j-d]==v or m[j+d]==v:
                    if m[j-d]==m[j+d]:
                        out.append((p,v,j-d,d))
                    break
    return sorted(out)

def count(x,runs):
    e=events(x,runs)
    assert e==expand(x,runs)
    return len(e)

def plant(x,runs,r):
    free=dict(blocks(runs,'M'))
    choices=[(p,v) for p,I in free.items() for v,k in sorted(Counter(x[p][i] for i in I).items()) if k>=3]
    geom={p:[(i,d) for j,a,b in runs if p==j for i in range(a,b) for d in range(2,(b-i+1)//2)]
          for p,_ in choices}
    used=set()
    y=[m[:] for m in x]
    records=[]
    for attempt in range(1,10001):
        p,v=r.choice(choices)
        i,d=r.choice(geom[p])
        sites=[i,i+d,i+2*d]
        if any((p,t) in used for t in sites): continue
        need=[t for t in sites if y[p][t]!=v]
        donors=[t for t in free[p] if (p,t) not in used and t not in sites and y[p][t]==v]
        if not need or len(donors)<len(need): continue
        moves=list(zip(need,r.sample(donors,len(need))))
        trial=y[p][:]
        for u,w in moves:
            trial[u],trial[w]=trial[w],trial[u]
        if not legal(trial) or trial[i:i+2*d+1].count(v)!=3: continue
        y[p]=trial
        records.append(((p,v,i,d),moves))
        used.update((p,t) for t in sites+[w for u,w in moves])
        choices=[pair for pair in choices if pair[1]!=v]
        if len(records)==6:
            assert set(e for e,_ in records)<=set(expand(y,runs))
            assert all(Counter(m)==Counter(n) for m,n in zip(x,y))
            return y,records,attempt
    raise RuntimeError('plant cap')

def expected(n,k):
    return sum((Fraction((n-2*d)*comb(n-2*d-1,k-3),comb(n,k))
                for d in range(1,(n+1)//2)),Fraction()) if k>=3 else Fraction()

def expectation(x,runs):
    return sum((expected(b-a,k) for p,a,b in runs for k in Counter(x[p][a:b]).values()),Fraction())

def check():
    for n in range(3,13):
        for k in range(3,n+1):
            total=0
            for L in combinations(range(n),k):
                total+=count([[0 if i in L else i+1 for i in range(n)]],[(0,0,n)])
            assert Fraction(total,comb(n,k))==expected(n,k)

def test(x,runs,arm,N):
    t=count(x,runs)
    result=dict(score=t,uncond=str(expectation(x,runs)))
    tails=[]
    for law in 'MS':
        B=blocks(runs,law)
        hist=Counter(count(shuffle(x,B,rng(arm+'-'+law,j)),runs) for j in range(N))
        result[law]=dict(sorted(hist.items()))
        tails.append((1+sum(f for k,f in hist.items() if k>=t))/(N+1))
    adj=[min(1,max(2*min(tails),q)) for q in tails]
    result.update(raw=tails,holm=adj)
    return result

def main():
    start=time.perf_counter()
    check()
    x,runs=load()
    B=blocks(runs,'M')
    results={}
    for arm in ('pos','neg'):
        rows=[]
        for i in range(24):
            y=shuffle(x,B,rng(arm,i))
            if arm=='pos':
                y,edits,tries=plant(y,runs,rng('edit',i))
            row=test(y,runs,arm+str(i),199)
            if arm=='pos': row.update(edits=edits,attempts=tries)
            rows.append(row)
        results[arm]=rows
        print(arm,[sum(row['holm'][j]<=.05 for row in rows) for j in (0,1)],
              sum(max(row['holm'])<=.05 for row in rows),flush=True)
    eye=test(x,runs,'eye',999)
    eye.update(events=events(x,runs),runs=runs)
    print(eye,flush=True)
    S=blocks(runs,'S')
    hist=Counter(count(shuffle(x,S,rng('unconditioned',j),False),runs) for j in range(10000))
    print(hist)
    results.update(eye=eye,unconditional_hist=dict(sorted(hist.items())),seconds=time.perf_counter()-start)
    (OUT/'primary.json').write_text(json.dumps(results,indent=1)+'\n')

if __name__=='__main__': main()
