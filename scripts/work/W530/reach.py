"""Finite conditional flag distributions and selector support."""
from itertools import combinations, product
from screen import *

def law(p,c):
    totals=Counter({0:1})
    by_subsets=Counter({0:1})
    for g in G[p]:
        m=len(set(g)&F[p]); h=sum(X[p][i] in c for i in g)
        part={j:math.comb(h,j)*math.comb(len(g)-h,m-j) for j in range(m+1)}
        alt=Counter(sum(X[p][i] in c for i in sub) for sub in combinations(g,m))
        assert {k:v for k,v in part.items() if v}==alt
        tmp=Counter()
        for u,w in totals.items():
            for j,num in alt.items(): tmp[u+j]+=w*num
        totals=tmp
        inv=Counter()
        for j in range(m+1):
            for k,num in by_subsets.items():
                if part[j]: inv[k+m-j]+=part[j]*num
        by_subsets=inv
    s=len(F[p]); n=len(K[p])-s; t=sum(X[p][i] in c for i in K[p])
    assert totals==Counter({s-i:w for i,w in by_subsets.items()})
    return {i*(D//s)-(t-i)*(D//n):num for i,num in totals.items()}

def exact(c):
    laws=[law(p,c) for p in test]
    obs=sum(row[-1] for row in score(X,c,F))
    den=math.prod(sum(z.values()) for z in laws)
    tail=rep=joint=0
    dist=Counter()
    for vals in product(*(z.items() for z in laws)):
        hits=sum(v>0 for v,_ in vals)
        s=sum(v for v,_ in vals); w=math.prod(n for _,n in vals)
        dist[s]+=w
        if hits>=3: rep+=w
        if s>=obs:
            tail+=w
            if hits>=3: joint+=w
    assert sum(dist.values())==den and obs in dist
    # Second route via exact rational differences and sequential convolution.
    check=Counter({Fraction(0):1})
    for p,z in zip(test,laws):
        nx=Counter()
        m=len(F[p]); n=len(K[p])-m
        t=sum(Counter(X[p][i] for i in K[p])[a] for a in c)
        for h in range(m+1):
            q=Fraction(h,m)-Fraction(t-h,n)
            for s,w in check.items():
                if q*D in z: nx[s+q]+=w*z[q*D]
        check=nx
    assert {int(k*D):v for k,v in check.items()}==dist
    return dict(observed=score(X,c,F),laws=laws,total=den,upper=tail,replication=rep,both=joint,
                max_mass=dist[max(dist)],max_mean=max(dist)/(4*D),tail=tail/den)

def census(eligible,strict,ties,forced):
    hist=defaultdict(Counter)
    contrib={a:[r[-1] for r in score(X,(a,),F)] for a in eligible}
    positive_masks=[]
    for p in test:
        ends=Counter(X[p][i] for i in F[p])
        base=Counter(X[p][i] for i in set(K[p])-F[p])
        positive_masks.append([(ends[a],base[a]) for a in eligible])
    ids={a:i for i,a in enumerate(eligible)}
    for c in combinations(eligible,6):
        vals=list(map(sum,zip(*(contrib[a] for a in c))))
        pos=sum(t>0 for t in vals)
        check=0
        for p,m in zip(test,positive_masks):
            a,b=map(sum,zip(*(m[ids[v]] for v in c)))
            check+=a*(len(K[p])-len(F[p]))>b*len(F[p])
        assert pos==check
        hist['all'][pos]+=1
        if strict.issubset(c): hist['repeats'][pos]+=1
        if forced.issubset(c) and set(c)<=forced|ties: hist['cutoff'][pos]+=1
    assert sum(hist['all'].values())==math.comb(len(eligible),6)
    return hist

def strength(rows):
    return sum(h>d for _,_,h,d,_ in rows),sum(h-d for _,_,h,d,_ in rows)

def main():
    start=time.monotonic()
    rows=select(X,True)
    c=select(X)
    strict={a for a,_,h,d,_ in rows if h>d}
    freq=[z[0] for z in sorted(rows,key=lambda z:(-z[2],z[0]))[:6]]
    ties={a for a,_,h,d,_ in rows if [h,d]==rows[5][2:4]}
    forced=set(c)-ties
    report=dict(exact=exact(c),strict=sorted(strict),strict_rows=score(X,strict,F),
                frequency=freq,frequency_rows=score(X,freq,F),ties=sorted(ties),forced=sorted(forced),
                census=census([z[0] for z in rows],strict,ties,forced))
    ref=[Counter(),Counter()]
    r=rng('eye-N',0)
    for _ in range(999):
        w=[shuffle(x,p,r) for p,x in enumerate(X)]
        for t,h in zip(strength(select(w,True)),ref): h[t]+=1
    report.update(strength=strength(rows),reference=ref,seconds=time.monotonic()-start)
    print(report)
    (OUT/'reach.json').write_text(json.dumps(report,indent=1)+'\n')

if __name__=='__main__': main()
