"""Exact probabilities for four repeated digraphs obscured by the fixed mask."""
from dose import *
from math import comb,prod
from itertools import combinations
from functools import lru_cache

def matching(n,k,visible):
    # Use last vertex as monomer or dimer.
    empty={(0,0):1}
    before=now=empty
    for i in range(1,n):
        after=Counter(now)
        for (used,v),count in before.items():
            if used<k:
                after[used+1,v+int(i-1 in visible)]+=count
        before,now=now,after
    result={v:c for (j,v),c in now.items() if j==k}
    assert sum(result.values())==comb(n-k,k)
    return result

def law(d,j):
    k=4*d
    dist=matching(LENS[j]-24,k,{i-24 for i in EDGES[j]})
    total=comb(LENS[j]-24-k,k)
    assert sum(t*n for t,n in dist.items())==sum(
        comb(b-i,i)*comb(LENS[j]-24-b-2-(k-1-i),k-1-i)
        for b in [t-24 for t in EDGES[j]] for i in range(k)
        if b>=2*i and LENS[j]-24-b-2>=2*(k-1-i))
    # Order the k marked slots uniformly, all k! permutations. Conditional
    # on v visible slots there are v!(k-v)! assignments for any v-subset.
    from math import factorial
    result=Counter()
    for x in product(range(d+1),repeat=4):
        v=sum(x)
        ways=prod(comb(d,a) for a in x)*factorial(v)*factorial(k-v)
        result[tuple(int(a>0) for a in x)]+=ways*dist.get(v,0)
    assert sum(result.values())==total*factorial(k)
    return result

def joint(laws,cap):
    dist=Counter({(0,0,0,0):1})
    for law1 in laws:
        after=Counter()
        for state,n in dist.items():
            for bits,m in law1.items():
                after[tuple(min(cap,a+b) for a,b in zip(state,bits))]+=n*m
        dist=after
    assert sum(dist.values())==prod(sum(l.values()) for l in laws)
    return dist

def exact(d):
    laws=[law(d,j) for j in range(9)]
    l=joint(laws[:6],2)
    r=joint(laws[6:],2)
    pooled=joint(laws,4)
    total=sum(pooled.values())
    counts=Counter()
    for x,n in l.items():
        for y,m in r.items():
            counts[sum(a==b==2 for a,b in zip(x,y)),sum(a==2 and b>0 for a,b in zip(x,y))]+=n*m
    assert sum(counts.values())==total
    good=sum(n for (u,v),n in counts.items() if u>=3)
    zero=sum(n for (u,v),n in counts.items() if v==0)
    none=sum(n for x,n in pooled.items() if max(x)<4)
    return dict(total=total,events=[good,zero,none],probs=[t/total for t in (good,zero,none)],
                visible=[sum(n*x[0] for x,n in law1.items())/sum(law1.values()) for law1 in laws],
                joint=sorted(counts.items()))

def simulate(d):
    n=[0,0,0]
    for i in range(9999):
        r=rng('geom'+str(d),i)
        vis=[]
        for j,length in enumerate(LENS):
            slots=starts(r,length,4*d)
            assert min(slots)>=24 and max(slots)<length-1
            assert all(y-x>=2 for x,y in zip(slots,slots[1:]))
            r.shuffle(slots)
            vis.append([sum(k in EDGES[j] for k in slots[t:t+d]) for t in range(0,len(slots),d)])
        for k,yes in enumerate(measure(vis)): n[k]+=yes
    return n

def check():
    tests=0
    for n in range(2,10):
        for k in range(n//2+1):
            pairs=[c for c in combinations(range(n-1),k) if all(y-x>=2 for x,y in zip(c,c[1:]))]
            assert pairs==[tuple(x+i for i,x in enumerate(v)) for v in combinations(range(n-k),k)]
            for bits in product(range(2),repeat=n-1):
                assert Counter(sum(bits[i] for i in c) for c in pairs)==matching(n,k,{i for i,b in enumerate(bits) if b})
                tests+=1
    return tests

if __name__=='__main__':
    start=time.monotonic()
    info={'tiny':check()}
    for d in range(1,5):
        result=exact(d)
        result['sim']=simulate(d)
        info[d]=result
        print(d,result['probs'],result['sim'],flush=True)
    info['seconds']=time.monotonic()-start
    print(info['seconds'])
    save('geometry.json',info)
