"""Exact finite wire and conditional flag sensitivity for W530."""
from functools import lru_cache
from itertools import product, permutations, combinations
from math import comb, factorial
from screen import *
from reach import law

def hooks(w,q):
    retained=set(q)
    return {i:{w[j] for j in (i-1,i+1) if 0<=j<len(w) and j not in retained} for i in q}

def count_words(w,q,c,f):
    """Advance a multiset by remaining multiplicity, remembering the previous bucket.
    Distinguish labels that must be checked at later fixed joins. Encode hit PGF
    in a big integer with a base larger than the total number of permutations.
    """
    counts=Counter(w[i] for i in q)
    bad=hooks(w,q)
    special=sorted(set.union(*bad.values()).intersection(counts)) if len(q)>1 else []
    # The first join can be applied before merging indistinguishable labels.
    special=sorted(set().union(*(bad[i] for i in q[1:])).intersection(counts))
    def group(a): return 2+special.index(a) if a in special else int(a in c)
    groups=sorted(set(map(group,counts)))
    buckets=[(g,h) for g in groups for h in range(1,1+max(counts[a] for a in counts if group(a)==g))]
    start=[0]*len(buckets)
    for a,h in counts.items(): start[buckets.index((group(a),h))]+=1
    packed={(tuple(start),-1):1}
    width=factorial(len(q)).bit_length()
    for j,i in enumerate(q):
        forbid=Counter(buckets.index((group(a),counts[a])) for a in bad[i] if a in counts) if j==0 else {}
        options=[]
        for k,(g,h) in enumerate(buckets):
            if j and g>=2 and special[g-2] in bad[i]: continue
            shift=width if i in f and (g==1 or (g>=2 and special[g-2] in c)) else 0
            options.append((k,k-1 if h>1 else -1,shift,forbid.get(k,0)))
        same=j and i==q[j-1]+1
        new=defaultdict(int)
        for (u,last),z in packed.items():
            for k,after,shift,ban in options:
                choices=u[k]-ban-int(same and k==last)
                if choices<=0: continue
                v=list(u); v[k]-=1
                if after>=0: v[after]+=1
                new[tuple(v),after]+=(z*choices)<<shift
        packed=new
    num=sum(packed.values()); mask=(1<<width)-1
    return {j:(num>>(j*width))&mask for j in range(len(f)+1) if (num>>(j*width))&mask}

def independent_total(w,q):
    cnt=Counter(w[i] for i in q); bad=hooks(w,q)
    if max(cnt.values())>2:
        # Single open run. Glue chosen bonds between ordered equal copies;
        # count arrangements of blocks, excluding a forbidden first block.
        assert q==list(range(q[0],len(w))) and len(bad[q[0]])<=1
        poly=Counter({0:Fraction(1)})
        for a,h in cnt.items():
            if a in bad[q[0]]: continue
            nxt=Counter()
            for b in range(1,h+1):
                coef=Fraction((-1)**(h-b)*comb(h-1,b-1),factorial(b))
                for k,v in poly.items(): nxt[k+b]+=coef*v
            poly=nxt
        h=sum(cnt[a] for a in bad[q[0]])
        ans=sum(v*(-1)**(h-b)*comb(h-1,b-1)*comb(k+b-1,b)*factorial(k)
                for k,v in poly.items() for b in range(1,h+1)) if h else sum(v*factorial(k) for k,v in poly.items())
        assert ans.denominator==1
        return int(ans)
    # First seat labels that could clash with a fixed neighbor. For remaining
    # doubles, apply inclusion-exclusion on disjoint adjacent equal pairs.
    restricted=sorted(set.union(*bad.values()).intersection(cnt))
    d=sum(h==2 and a not in restricted for a,h in cnt.items())
    def place(live,j):
        if j<len(restricted):
            a=restricted[j]
            return sum(place(live-set(sub),j+1) for sub in combinations(sorted(live),cnt[a])
                       if all(a not in bad[i] for i in sub) and (len(sub)<2 or sub[1]>sub[0]+1))
        v=[1]+[0]*d; prev=v
        for i in sorted(live):
            prev,v=v,[1]+[v[k]+(prev[k-1] if i-1 in live else 0) for k in range(1,d+1)]
        return sum((-1)**k*v[k]*math.perm(d,k)*factorial(len(live)-2*k)//2**(d-k) for k in range(d+1))
    return place(set(q),0)

def small():
    for case in range(120):
        r=rng('tiny',case)
        n=r.randint(4,9)
        w=[r.randrange(5)]
        for _ in range(n-1): w.append(r.choice([a for a in range(5) if a!=w[-1]]))
        q=sorted(r.sample(range(n),r.randint(1,min(7,n))))
        c=set(r.sample(range(5),2)); f=set(r.sample(q,r.randint(1,len(q))))
        brute=Counter()
        for perm in set(permutations(w[i] for i in q)):
            v=w.copy()
            for i,a in zip(q,perm): v[i]=a
            if legal(v): brute[sum(v[i] in c for i in f)]+=1
        assert brute==count_words(w,q,c,f)
        if max(Counter(w[i] for i in q).values())<=2 or q==list(range(q[0],n)):
            assert independent_total(w,q)==sum(brute.values())

def diagnostics(laws,obs):
    dist=Counter()
    for vals in product(*(a.items() for a in laws)):
        rows=[]
        for p,(h,_) in zip(test,vals):
            m=len(F[p]); n=len(K[p])-m
            t=sum(X[p][i] in select_cached for i in K[p])
            rows.append(h*(D//m)-(t-h)*(D//n))
        dist[sum(h for h,_ in vals),sum(rows),sum(x>0 for x in rows)]+=math.prod(v for _,v in vals)
    total=sum(dist.values())
    tail={s:sum(v for (_,t,_),v in dist.items() if t>=s) for _,s,_ in dist}
    observed=sum(row[-1] for row in obs)
    hits=sum(row[0] for row in obs)
    def dose(w):
        den=eh=rep=det=low=0
        for (h,s,p),v in dist.items():
            val=v*w**h
            den+=val; eh+=val*h; low+=val*(h<=hits)
            rep+=val*(p>=3); det+=val*(p>=3 and tail[s]*20<=total)
        return [w,eh/den,rep/den,det/den,low/den]
    lo=0.; hi=1.
    while dose(hi)[-1]>.05: hi*=2
    for _ in range(60):
        mid=(lo+hi)/2
        if dose(mid)[-1]>.05: lo=mid
        else: hi=mid
    return dict(laws=laws,upper=tail[observed]/total,doses=[dose(2**j) for j in range(7)],limit=hi)

select_cached=select(X)
def main():
    start=time.monotonic()
    small()
    obs=score(X,select_cached,F)
    flag=[]; held=[]; mc=[]
    for p,row in zip(test,obs):
        m=row[1]; n=row[3]; t=row[0]+row[2]
        flag.append({(s+t*(D//n))//(D//m+D//n):v for s,v in law(p,select_cached).items()})
        w=X[p]; q=K[p]
        z=count_words(w,q,select_cached,F[p])
        den=independent_total(w,q)
        assert sum(z.values())==den
        held.append(z)
        r=rng('held-check',p)
        empirical=Counter()
        for _ in range(50000):
            y=shuffle(w,p,r)
            empirical[sum(y[i] in select_cached for i in F[p])]+=1
        err=max(abs(z.get(i,0)/den-empirical[i]/50000) for i in range(m+1))
        assert err<.015
        mc.append(dict(counts=empirical,max_error=err))
        print(names[p],err,flush=True)
    rep=dict(flag=diagnostics(flag,obs),held=diagnostics(held,obs),checks=mc,seconds=time.monotonic()-start)
    for a in ('flag','held'): print(a,rep[a]['upper'],rep[a]['limit'],rep[a]['doses'])
    (OUT/'sensitivity.json').write_text(json.dumps(rep,indent=1)+'\n')

if __name__=='__main__': main()
