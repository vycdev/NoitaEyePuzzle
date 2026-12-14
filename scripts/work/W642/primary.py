"""Run from repository root with python -B scripts/work/W642/primary.py."""
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
import hashlib, json, random, sys, time
sys.path.insert(0,'scripts/work/W606')
import main as prev

OUT=Path('results/work/W642')
names=prev.names

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W642|{arm}|{i}'.encode()).digest(),'big'))

def direct(x,runs):
    triples=[]
    depths=[]
    for p,a,b in runs:
        m=x[p]
        where=defaultdict(list)
        for t in range(a,b):
            where[m[t]].append(t)
        for v,L in where.items():
            D=[len(set(m[i+1:j])) for i,j in zip(L,L[1:])]
            depths.extend(D)
            triples.extend((p,v,i,j,k,d,e) for i,j,k,d,e in zip(L,L[1:],L[2:],D,D[1:]))
    return sorted(triples),sorted(depths)

def stack(x,runs):
    triples=[]
    depths=[]
    for p,a,b in runs:
        deck=list(reversed(range(83)))
        last={}
        prior={}
        for k in range(a,b):
            v=x[p][k]
            d=deck.index(v)
            deck.insert(0,deck.pop(d))
            if v in last:
                depths.append(d)
                if v in prior:
                    i,e=prior[v]
                    triples.append((p,v,i,last[v],k,e,d))
                prior[v]=(last[v],d)
            last[v]=k
    return sorted(triples),sorted(depths)

def hit(t):
    p,v,i,j,k,d,e=t
    return 2*j!=i+k and d==e

def audit(x,runs):
    T,D=direct(x,runs)
    assert (T,D)==stack(x,runs)
    H=[t for t in T if hit(t)]
    assert len(H)==sum(j-i!=k-j and not (d-e) for p,v,i,j,k,d,e in T)
    return T,D,H

def check(x,y,B):
    for p,I in B:
        assert Counter(x[p])==Counter(y[p]) and prev.legal(y[p])
        assert all(m==n or i in I for i,(m,n) in enumerate(zip(x[p],y[p])))

def plant(x,runs,B,r):
    y=[m[:] for m in x]
    R=[[t for t in runs if t[0]==p] for p in range(len(x))]
    score=lambda p: sum(map(hit,direct(y,R[p])[0]))
    values=list(map(score,range(len(x))))
    base=sum(values)
    edits=[]
    for step in range(1,151):
        options=[]
        for p,I in B:
            C=Counter(y[p][i] for i in I)
            options.extend((p,i,j) for i,j in combinations(I,2) if max(C[y[p][i]],C[y[p][j]])>=3)
        best=0
        for _ in range(64):
            p,i,j=r.choice(options)
            m=y[p]
            if m[i]==m[j]: continue
            m[i],m[j]=m[j],m[i]
            if prev.legal(m):
                gain=score(p)-values[p]
                if gain>best:
                    best= gain
                    move=(p,i,j)
            m[i],m[j]=m[j],m[i]
        if best:
            p,i,j=move
            m=y[p]
            m[i],m[j]=m[j],m[i]
            values[p]+=best
            check(x,y,B)
            assert len(audit(y,runs)[2])==sum(values)
            edits.append([step,p,i,j,best])
            if sum(values)>=base+6: break
    return y,dict(start=base,gain=sum(values)-base,steps=step,edits=edits)

def summary(A):
    T,D,H=A
    return [len(H),len(T),sum(2*j!=i+k for p,v,i,j,k,d,e in T),len(D)]

def test(x,runs,B,arm,n):
    obs=audit(x,runs)
    h=len(obs[2])
    hist=Counter()
    null=[]
    for i in range(n):
        y=prev.shuffle(x,B,rng(arm+'-M',i))
        A=audit(y,runs)
        hist[len(A[2])]+=1
        if arm=='eye':
            check(x,y,B)
            null.append(A)
    out=dict(counts=summary(obs),hist=dict(sorted(hist.items())),
             tail=(1+sum(v for k,v in hist.items() if k>=h))/(n+1))
    if null:
        out.update(triples=obs[0],hits=obs[2],runs=runs)
        for label,idx,V in [('panel',0,range(9)),('rank',1,sorted(set(t[1] for t in obs[0])))]:
            out[label]={}
            for v in V:
                sub=lambda H: sum(t[idx]!=v for t in H)
                c=sub(obs[2])
                freq=Counter(sub(H) for T,D,H in null)
                out[label][v]=[c,dict(sorted(freq.items())),(1+sum(f for k,f in freq.items() if k>=c))/(n+1)]
        def profile(T,D,H):
            return [Counter(D),Counter(t[-1] for t in H),
                    Counter(abs(d-e) for p,v,i,j,k,d,e in T if 2*j!=i+k)]
        out['observed']=profile(*obs)
        out['pooled']=[dict(sorted(sum(group,Counter()).items())) for group in zip(*(profile(*A) for A in null))]
        out['joint']=sorted([list(k)+[v] for k,v in Counter(tuple(summary(A)) for A in null).items()])
    return out

def main():
    start=time.perf_counter()
    for w in product(range(3),repeat=8):
        audit([w],[(0,0,8)])
    x,runs=prev.load()
    B=prev.blocks(runs,'M')
    assert len(B)==9
    res={}
    for arm in ['pos','neg']:
        rows=[]
        for i in range(24):
            y=prev.shuffle(x,B,rng(arm,i))
            check(x,y,B)
            info={}
            if arm=='pos': y,info=plant(y,runs,B,rng('edit',i))
            rows.append(dict(**info,**test(y,runs,B,arm+str(i),199)))
        res[arm]=rows
        print(arm,sum(t['tail']<=.05 for t in rows),[t.get('gain') for t in rows],flush=True)
    res['eye']=test(x,runs,B,'eye',999)
    res['seconds']=time.perf_counter()-start
    print({k:v for k,v in res['eye'].items() if k not in ('pooled','joint')},res['seconds'])
    (OUT/'primary.json').write_text(json.dumps(res,indent=1)+'\n')

if __name__=='__main__': main()
