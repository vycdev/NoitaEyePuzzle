"""Finite expectations for whole-block relocation, in exact rational arithmetic."""
from transfer import *
from fractions import Fraction as F
from functools import lru_cache
from collections import defaultdict
from itertools import product,permutations
from math import comb

def pieces(v,k):
    ordinary=[]
    runs=[[]]
    for x in v:
        if k[x]:runs[-1].append(x)
        else:
            ordinary.append(x)
            runs.append([])
    assert all(x!=y for x,y in zip(ordinary,ordinary[1:]))
    return ordinary,runs

def arrangements(v,k):
    u,r=pieces(v,k)
    b=[x for x in r[1:-1] if x]
    if not b:
        yield v
        return
    for loc in permutations(range(len(u)-1),len(b)):
        assignment=dict(zip(loc,b))
        out=r[0].copy()
        for i,x in enumerate(u):
            out.append(x)
            out+=assignment.get(i,[])
        yield out+r[-1]

def choose(n,k):
    return comb(n,k) if 0<=k<=n else 0

@lru_cache(None)
def prob(n,x,m):
    # m uniform slots selected, x targets. Return mass at 0 and 1.
    d=comb(n,m)
    return F(choose(n-x,m),d),F(x*choose(n-x,m-1),d)

@lru_cache(None)
def joint(n,x,y,f,t,c):
    # X and Y disjoint. Both-ended blocks must avoid their union.
    a,b=f-c,t-c
    den=comb(n,c)*comb(n-c,a)*comb(n-c-a,b)
    num=choose(n-x-y,c)*sum(choose(y,j)*choose(n-x-y-c,a-j)*choose(n-y-c-a+j,b)
                              for j in range(a+1))
    return F(num,den)

def local(v,k):
    # Return 0/1 count probabilities by direction, plus both zero per pair.
    u,r=pieces(v,k)
    blocks=[a for a in r[1:-1] if a]
    if blocks:
        fixed=[(x,y) for x,y in zip(v,v[1:]) if k[x] and k[y]]
        if r[0]:fixed.append((r[0][-1],u[0]))
        if r[-1]:fixed.append((u[-1],r[-1][0]))
    else:fixed=list(zip(v,v[1:]))
    a=Counter(fixed)
    pr={};both={}
    if blocks:
        n=len(u)-1
        g=Counter(zip(u,u[1:]))
        m=n-len(blocks)
        for (x,y),z in g.items():
            pr[x,y]=prob(n,z,m)
            both[min(x,y),max(x,y)]=prob(n,z+g[y,x],m)[0]
        first=Counter(b[0] for b in blocks)
        last=Counter(b[-1] for b in blocks)
        common=Counter(b[0] for b in blocks if b[0]==b[-1])
        left=Counter(u[:-1]);right=Counter(u[1:])
        for x in set(u):
            for y in set(first)|set(last):
                pr[x,y]=prob(n,left[x],first[y])
                pr[y,x]=prob(n,right[x],last[y])
                both[min(x,y),max(x,y)]=joint(n,left[x],right[x],first[y],last[y],common[y])
    for (x,y),hits in a.items():
        pr[x,y]=(0,pr.get((x,y),(1,0))[0] if hits==1 else 0)
        both[min(x,y),max(x,y)]=0
    return pr,both

def combine(a,b):
    return a[0]*b[0],a[1]*b[0]+a[0]*b[1]

def expectation(seg,k):
    # Each type contributes 1 minus masses at 0 and 1.
    parts=defaultdict(dict)
    none={}
    for j,row in seg:
        pr,both=local(row,k)
        for e,q in pr.items():
            parts[e][j]=combine(parts[e].get(j,(1,0)),q)
        for e,v in both.items():none[e]=none.get(e,1)*v
    res=[0]*9
    absent={}
    for (x,y),panels in parts.items():
        count=spread=(1,0)
        for u,v in panels.values():
            count=combine(count,(u,v))
            spread=combine(spread,(u,1-u))
        absent[x,y]=count[0]
        z=3*(k[x]+k[y])
        res[z]+=1-sum(count)
        res[z+2]+=1-sum(spread)
    for (x,y),p in none.items():
        res[3*(k[x]+k[y])+1]+=1-absent.get((x,y),1)-absent.get((y,x),1)+p
    assert min(res)>=0
    return res

def exact(seg,k):
    edges=defaultdict(list)
    for j,v in seg:
        for x,y in zip(v,v[1:]):edges[x,y].append(j)
    res=[0]*9
    for (x,y),v in edges.items():
        z=3*(k[x]+k[y])
        res[z]+=len(v)>1
        res[z+1]+=x<y and (y,x) in edges
        res[z+2]+=len(set(v))>1
    return res

def tiny():
    k=[0,0,1,1]
    cases=paths=0
    for n in range(1,9):
        for v in product(range(4),repeat=n):
            if any(x==y for x,y in zip(v,v[1:])):continue
            u=[x for x in v if not k[x]]
            if any(x==y for x,y in zip(u,u[1:])):continue
            seg=[(0,v),(0,[2,0,1]),(1,[0,3,1,2,0])]
            sums=[0]*9
            count=0
            for a,b in product(arrangements(v,k),arrangements(seg[-1][1],k)):
                vals=exact([(0,a),seg[1],(1,b)],k)
                sums=[x+y for x,y in zip(sums,vals)]
                count+=1
            assert expectation(seg,k)==[F(x,count) for x in sums],v
            cases+=1;paths+=count
    return [cases,paths]

def census():
    start=time.perf_counter()
    res={'tiny':tiny()}
    print(res,flush=True)
    with (TMP/'primary.bin').open('rb') as f:
        for lang in s.BOOK:
            e=[[0]*9 for _ in range(3)]
            obs=[[0]*9 for _ in range(3)]
            for i in range(96):
                key=f.read(83)
                for j in range(3):
                    packet=[list(f.read(n)) for n in s.L]
                    a=list(segments(packet))
                    for dst,vec in [(e,expectation(a,key)),(obs,exact(a,key))]:
                        dst[j]=[x+y for x,y in zip(dst[j],vec)]
            res[lang]=dict(obs=obs,expected=[[str(x) for x in row] for row in e])
            print(lang,obs,[[round(float(x),2) for x in row] for row in e],flush=True)
        assert f.read()==b''
    res['seconds']=time.perf_counter()-start
    (OUT/'blockExact.json').write_text(json.dumps(res)+'\n')

if __name__=='__main__':census()
