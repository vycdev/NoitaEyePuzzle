"""Count equiprobable legal label strings using exchangeable remaining inventories."""
from collections import Counter, defaultdict
from itertools import permutations, product
from math import factorial, prod, sqrt
from fractions import Fraction
import time
from main import OUT, FREE, P, save, eyes, json

def count(w,free,low):
    freq=Counter(w)
    cells=sorted(i for i in free if not low or freq[w[i]]<4)
    remaining=Counter(w[t] for t in cells)
    space=factorial(len(cells))//prod(factorial(k) for k in remaining.values())
    width=space.bit_length()+1
    # Mask one bit for each future position where label would conflict with fixed neighbor.
    banned=Counter()
    for j,i in enumerate(cells):
        for k in (i-1,i+1):
            if k not in cells and 0<=k<len(w):
                banned[w[k]] |= 1<<j
    classes=Counter((k,int(freq[x]==1),banned[x]) for x,k in remaining.items())
    # prev is the post-use class of the preceding label, including exhausted marks.
    states={(tuple(sorted(classes.items())),None):1}
    work=0
    peak=1
    for j,i in enumerate(cells):
        nd=defaultdict(int)
        linked=j+1<len(cells) and cells[j+1]==i+1
        for (inventory,prev),poly in states.items():
            base=Counter()
            for (k,s,b),m in inventory:
                base[k,s,b>>1]+=m
            for key,m in inventory:
                k,s,b=key
                m-=int(key==prev)
                if not m or b&1: continue
                work+=1
                after=(k-1,s,b>>1)
                new=base.copy()
                x=(k,s,b>>1)
                new[x]-=1
                if not new[x]: del new[x]
                if k>1: new[after]+=1
                e=int(bool(prev and prev[1] and s))
                nd[tuple(sorted(new.items())),after if linked else None]+=(poly*m)<<(e*width)
        states=nd
        peak=max(peak,len(states))
    value=sum(states.values())
    hist=[]
    while value:
        hist.append(value% (1<<width))
        value >>= width
    assert sum(hist)<=space
    return hist,space,work,peak

def brute(w,f,low):
    m=[i for i in f if not low or w.count(w[i])<=3]
    counts=Counter()
    candidates=set(permutations(w[i] for i in m))
    for perm in candidates:
        b=list(w)
        for i,x in zip(m,perm): b[i]=x
        if any(a==c for a,c in zip(b,b[1:])): continue
        rare={i for i in f if b.count(b[i])==1}
        counts[sum(i-1 in rare for i in rare)]+=1
    return [counts[i] for i in range(max(counts,default=-1)+1)],len(candidates)

def checks():
    n=0
    for w in ['abacbd','abacadab','abcdce','abccba','abacda','aabbcd','abcde','aaaa']:
        for mask in product([0,1],repeat=len(w)):
            f=[i for i,v in enumerate(mask) if v]
            if any(w[i]==w[i+1] and i not in f and i+1 not in f for i in range(len(w)-1)): continue
            for low in [False,True]:
                fixed=set(range(len(w)))-{i for i in f if not low or w.count(w[i])<=3}
                if any(i+1 in fixed and w[i]==w[i+1] for i in fixed): continue
                assert count(w,f,low)[:2]==brute(w,f,low),(w,f,low)
                n+=1
    return n

def mean(h):
    return Fraction(sum(i*n for i,n in enumerate(h)),sum(h))

def tail(h,s):
    return Fraction(sum(h[s:]),sum(h))

def combine(hists,means):
    d={(0,0):1}
    for h,mu in zip(hists,means):
        after=defaultdict(int)
        for (s,b),n in d.items():
            for i,k in enumerate(h):
                if k: after[s+i,b+(i>mu)]+=n*k
        d=after
    h=[sum(d[s,b] for b in range(10)) for s in range(max(s for s,b in d)+1)]
    assert sum(h)==prod(map(sum,hists))
    return h,d

def first_cross(fn,target):
    lo,hi=0.,1.
    while fn(hi)<target:
        hi*=2
        if hi>1e6: return None
    for _ in range(60):
        x=(lo+hi)/2
        if fn(x)<target: lo=x
        else: hi=x
    return hi

def report():
    start=time.perf_counter()
    res={'tiny':checks()}
    wires=eyes()
    mc=json.loads((OUT/'eye.json').read_text())
    score=mc['total']
    pooled=[]
    for arm in ['N','low']:
        tables=[]
        for j,(w,f) in enumerate(zip(wires,FREE)):
            h,space,work,peak=count(w,f,arm=='low')
            p=sum(h)/space
            trials=mc[arm]['panels'][j]['tries']
            tables.append(dict(hist=h,mean=float(mean(h)),space=space,accept=p,
                               observed=999/trials,work=work,peak=peak))
            print(P[j],arm,work,peak,p,flush=True)
        hs=[t['hist'] for t in tables]
        if arm=='N':
            means=list(map(mean,hs))
        h,d=combine(hs,means)
        pooled.append(h)
        res[arm]=dict(panels=tables,hist=h,mean=float(mean(h)),p=float(tail(h,score)),
                      sd=sqrt(sum((i-float(mean(h)))**2*(n/sum(h)) for i,n in enumerate(h))))
    def pass_tail(s):
        a,b=sorted(tail(h,s) for h in pooled)
        return a*40<=1 and b*20<=1
    cut=next(i for i in range(max(map(len,pooled))+1) if pass_tail(i))
    breadth=sum(x>mu for x,mu in zip(mc['obs'],means))
    res.update(cut=cut,breadth=breadth,call=pass_tail(score) and breadth>=5)
    def prob(r,cond):
        norm=sum(h)
        return sum((n/norm)*r**i for (i,b),n in d.items() if cond(i,b))/sum((n/norm)*r**i for i,n in enumerate(h))
    power=lambda r:prob(r,lambda s,b:s>=cut and b>=5)
    res.update(power={str(r):power(r) for r in (1,1.25,1.5,2,3,4,8)},
               r80=first_cross(power,.8), upper=first_cross(lambda r:prob(r,lambda s,b:s>score),.95),
               seconds=time.perf_counter()-start)
    save('exact',res)
    print({k:v for k,v in res.items() if k not in ('N','low')})
if __name__=='__main__': report()
