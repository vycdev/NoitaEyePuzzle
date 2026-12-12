"""Exact conditional null for the first successful application of a merge."""
from run import *
from fractions import Fraction
from functools import lru_cache
from itertools import permutations,combinations
from math import perm,prod

def legal(row,runs,banned):
    # Left/right seam restrictions apply at run endpoints. Exclude target
    # transitions only in run interiors. Keep named colors for all restrictions.
    left={}
    right={}
    free=[]
    for a,b in runs:
        left[len(free)]=row[a-1] if a else -1
        free.extend(row[a:b])
        right[len(free)-1]=row[b] if b<len(row) else -1
    counts=Counter(free)
    keys=sorted((set(left.values())|set(right.values())|set().union(*banned))&counts.keys())
    anon=Counter(n for t,n in counts.items() if t not in keys)
    init=tuple(anon[n] for n in range(1,max(counts.values())+1))

    @lru_cache(None)
    def dp(i,named,groups,prev,rem):
        if i==len(free): return 1
        if i in left:
            prev,rem=left[i],0
        total=0
        for k,t in enumerate(keys):
            if (not named[k] or t==prev or t==right.get(i)
                    or (i not in left and (prev,t) in banned)): continue
            nxt=list(named)
            nxt[k]-=1
            total+=dp(i+1,tuple(nxt),groups,t,0)
        # One anonymous color with rem copies may be the previous symbol.
        for k,g in enumerate(groups):
            choices=g-int(rem==k+1)
            if choices:
                nxt=list(groups)
                nxt[k]-=1
                if k: nxt[k-1]+=1
                total+=choices*dp(i+1,named,tuple(nxt),-1,k)
        return total
    result=dp(0,tuple(counts[t] for t in keys),init,-1,0)
    dp.cache_clear()
    return result

def embed(pattern,edges):
    # Count injective assignments of the incident vertices only.
    pattern=sorted(pattern,key=lambda e:-sum(bool(set(e)&set(f)) for f in pattern))
    used=set()
    assigned={}
    choices=defaultdict(list)
    for x,y in edges:
        for a,b in [(x,None),(None,y),(None,None),(x,y)]:
            choices[a,b].append((x,y))
    def go(k):
        if k==len(pattern): return 1
        a,b=pattern[k]
        newa=a not in assigned
        newb=b not in assigned
        result=0
        for x,y in choices[assigned.get(a),assigned.get(b)]:
            if (newa and x in used) or (newb and y in used): continue
            if newa:
                assigned[a]=x
                used.add(x)
            if newb:
                assigned[b]=y
                used.add(y)
            result+=go(k+1)
            if newa:
                del assigned[a]
                used.remove(x)
            if newb:
                del assigned[b]
                used.remove(y)
        return result
    return go(0)

def chance(edges,targets,n):
    terms=[]
    for k in range(1,len(targets)+1):
        terms.append(sum(Fraction(embed(g,edges),perm(n,len(set().union(*g))))
                         for g in combinations(targets,k)))
    return sum(v*(-1)**k for k,v in enumerate(terms)),terms

def tiny_exact():
    m=0
    for row in product(range(3),repeat=6):
        for runs in [[(0,6)],[(1,3),(4,6)],[(0,1),(2,5)]]:
            loc=[i for a,b in runs for i in range(a,b)]
            for banned in (set(),{(1,2),(2,0)}):
                n=0
                for v in set(permutations(row[i] for i in loc)):
                    q=list(row)
                    for i,t in zip(loc,v): q[i]=t
                    n+=all(no_doubles(q[max(a-1,0):b+1])
                           and all((q[i],q[i+1]) not in banned for i in range(a,b-1)) for a,b in runs)
                assert n==legal(row,runs,banned)
                m+=1
    targets={(0,1),(0,2),(3,4)}
    for row in product(range(4),repeat=5):
        e={(x,y) for x,y in zip(row,row[1:]) if x!=y}
        hit=sum(bool({(v[a],v[b]) for a,b in e}&targets) for v in permutations(range(5)))
        assert Fraction(hit,120)==chance(e,targets,5)[0]
        m+=1
    return m

def main():
    start=time.monotonic()
    info={'tiny':tiny_exact()}
    _,rows=load()
    obs=replay(packet(rows))
    targets={tuple(obs[i:i+2]) for i in range(3,len(obs),11) if max(obs[i:i+2])<83}
    assert len(targets)*11==len(obs)-3
    info['pairs']=sorted(targets)
    print(info,flush=True)
    pn=[]
    pr=[]
    info['panels']=[]
    for j in range(6,9):
        r=rows[j]
        edges={(r[i],r[i+1]) for i in EDGES[j]}
        present={r[i] for i in FREE[j]}
        feasible={w for w in targets if set(w)<=present}
        all_n=legal(r,RUNS[j],set())
        miss=legal(r,RUNS[j],feasible)
        pn.append(1-Fraction(miss,all_n))
        p,terms=chance(edges,targets,83)
        pr.append(p)
        info['panels'].append(dict(n=all_n,miss=miss,feasible=sorted(feasible),
                                   distinct=len(edges),terms=list(map(str,terms)),
                                   N=float(pn[-1]),R=float(p)))
    for arm,fn,prob in [('N',shuffle,pn),('R',rename,pr)]:
        hit=1-prod(1-p for p in prob)
        packets=[]
        counts=[0]*3
        for i in range(9999):
            q=rows[:6]+fn(rows,rng('fixed-'+arm,i))[6:]
            for k in range(3):
                j=k+6
                counts[k]+=any((q[j][a],q[j][a+1]) in targets for a in EDGES[j])
            packets.append(packet(q))
        lines=score(packets)
        assert all(l[3::11]==obs[3::11] and l[4::11]==obs[4::11] for l in lines)
        assert [sum(any(l[11+k::11]) for l in lines) for k in range(3)]==counts
        info[arm]=dict(hit=str(hit),value=float(hit),individual=counts,
                       sim=sum(l[0]>0 for l in lines))
    info['seconds']=time.monotonic()-start
    print(info)
    save('conditional.json',info)

if __name__=='__main__': main()
