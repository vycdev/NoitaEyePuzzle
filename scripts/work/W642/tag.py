"""Generate one designated recurrence under the uniform mark law."""
from primary import *
from fractions import Fraction
from itertools import permutations
from math import lcm
from verify import dec

def choose(weights,r):
    n=r.randrange(sum(weights.values()))
    for p,w in weights.items():
        if n<w: return p
        n-=w
    raise AssertionError

def matches(m,F,V):
    out=[]
    for p,a,b in F:
        for v in V:
            i=j=None
            for k in range(a,b):
                if m[k]!=v: continue
                if i is not None and j-i!=k-j:
                    d=len(set(m[i+1:j]))
                    if d==len(set(m[j+1:k])):
                        out.append((p,v,i,j,k,d,d))
                i,j=j,k
    return sorted(out)

def toy():
    # Exhaust both component spaces and compare ticket probabilities to literal tags.
    grids=[]
    for word in ('aaabbcde','aaaabbccde'):
        w=[x for x in set(permutations(word)) if prev.legal(x)]
        F=[(0,0,len(word))]
        K=word.count('a')-2
        H=Counter()
        for m in w:
            tags=matches(m,F,['a'])
            assert tags==list(filter(hit,direct([m],F)[0])) and len(tags)<=K
            for j in range(K):
                if j<len(tags): H[m,j]+=1
        assert H and max(H.values())==1
        grids.append((len(w),sum(H.values())))
    (a,b),(c,d)=grids
    prob=Fraction(b,a)/(Fraction(b,a)+Fraction(d,c))
    assert prob/b/c==(1-prob)/d/a==Fraction(1,b*c+a*d)
    return grids

def ci(n,x):
    bounds=[]
    for k,target in [(x-1,.995),(x,.005)]:
        lo,hi=0.,1.
        for _ in range(45):
            m=(lo+hi)/2
            if dec(n,k,m)>target: lo=m
            else: hi=m
        bounds.append(lo if k==x-1 else hi)
    return bounds

def main():
    start=time.perf_counter()
    result=dict(toys=toy())
    x,R=prev.load()
    B=prev.blocks(R,'M')
    rates={}
    params={}
    for p,I in B:
        c=Counter(x[p][i] for i in I)
        K=sum(max(0,n-2) for n in c.values())
        if not K: continue
        rows=json.loads((OUT/('momentM'+names[p]+'.json')).read_text())['rows']
        rates[p]=sum(Fraction(row['distinct_wait'],row['den']) for row in rows)
        params[p]=(I,[t for t in R if t[0]==p],sorted(v for v in c if c[v]>=3),K)
    d=lcm(*(q.denominator for q in rates.values()))
    W={p:int(q*d) for p,q in rates.items()}
    T=Counter()
    depths=defaultdict(Counter)
    accepted=Counter()
    attempts=Counter()
    maximum=0
    for j in range(4096):
        r=rng('tagged',j)
        p=choose(W,r)
        I,F,V,K=params[p]
        m=x[p][:]
        vals=[m[i] for i in I]
        for t in range(1,10001):
            while True:
                r.shuffle(vals)
                for i,v in zip(I,vals): m[i]=v
                if prev.legal(m): break
            u=r.randrange(K)
            H=matches(m,F,V)
            assert len(H)<=K
            if u<len(H):
                mark=H[u]
                break
        else: raise RuntimeError('ticket cap')
        y=prev.shuffle(x,[(q,L) for q,L in B if p!=q],r)
        y[p]=m
        check(x,y,B)
        hits=audit(y,R)[2]
        assert mark in hits and [h for h in hits if h[0]==p]==H
        accepted[p]+=1
        attempts[p]+=t
        maximum=max(maximum,t)
        T[len(hits)]+=1
        depths[p][mark[-1]]+=1
        if j%1024==1023: print(j+1,T,maximum,time.perf_counter()-start,flush=True)
    ref=json.loads((OUT/'audit.json').read_text())['power']
    n=ref['M1']['n']
    x1=ref['M1']['x']-ref['M2']['x']
    mu=float(sum(rates.values()))
    result.update(scores=T,panels=accepted,depths=depths,attempts=attempts,maximum=maximum,
                  direct=1-T[1]/4096,directCI=ci(4096,4096-T[1]),
                  identity=1-x1/n/mu,identityCI=[max(0,1-z/mu) for z in reversed(ci(n,x1))],
                  seconds=time.perf_counter()-start)
    print(result,flush=True)
    (OUT/'tagged.json').write_text(json.dumps(result,indent=1)+'\n')

if __name__=='__main__': main()
