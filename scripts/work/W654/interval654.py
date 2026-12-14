"""Bit sets of compatible outside states plus a delayed reader name."""
from collections import Counter, defaultdict
from itertools import product, permutations
from functools import lru_cache
from common654 import data, cpu, solve, save, replace
from join654 import index, panel_signatures
from forward654 import advance
from double654 import refit
from continuations import canonical
import transport

def domain(p,r,x,rev):
    m,n=r['offers'][x-1],r['offers'][2-x]
    A=index(p,m,rev)
    B=index(p,n,rev)
    common=sorted(A.keys()&B.keys())
    states=[(a,b) for k in common for a,b in product(A[k],B[k])]
    assert all(set(s)==set(range(22))|{26} for pair in states for s,free,root in pair)
    @lru_cache(None)
    def step(root,hist,side):
        move=(m,n)[side]
        if rev:
            return bytes(root[transport.trace(move,hist,len(hist),z)] for z in range(83))
        b=root
        for t in hist: b=bytes(advance(b,move,t==26))
        return b
    def labels(leg,hist,side):
        s,free,root=leg
        d=step(root,hist,side)
        loc=defaultdict(set)
        for t,y in s.items(): loc[min(d[y],170)].add(t)
        for y in free: loc[min(d[y],170)].add(22)
        return loc
    @lru_cache(None)
    def allowed(a,b):
        match=defaultdict(int)
        for i,(l,r) in enumerate(states):
            left=labels(l,a,0)
            right=labels(r,b,1)
            for tag in left.keys()&right.keys():
                for v in product(left[tag],right[tag]): match[v]|=1<<i
        return sorted(match.items())
    return allowed,panel_signatures({k:A[k] for k in common},m,rev),panel_signatures({k:B[k] for k in common},n,rev)

def expand(a,b):
    # Restricted growth naming jointly across both strings.
    seq=a+b
    def dfs(j,out,t):
        while j<len(seq) and seq[j]!=22:
            out=out+[seq[j]]
            j+=1
        if j==len(seq): yield tuple(out[:6]),tuple(out[6:])
        else:
            for z in range(22,min(t+2,26)): yield from dfs(j+1,out+[z],max(t,z))
    yield from dfs(0,[],21)

def generate(base,prev,allowed,fixed,cost=2):
    def dfs(a,b,ha,hb,left,live):
        i=len(a)
        if i==6:
            if left: return
            for u,v in expand(a,b):
                if any(k==l for row in [u,v] for k,l in zip((prev,)+row,row)): continue
                if u[:j]+u[j+1:]!=v[:g]+v[g+1:]: continue
                yield j,g,u,v
            return
        changed=min(j,g)<=i<=max(j,g)
        for (t,u),mask in allowed(ha,hb):
            if not live&mask: continue
            if (t!=u)!=changed and not (changed and t==u==22): continue
            if fixed and ((t==26)!=(base[i]==26) or (u==26)!=(base[i]==26)): continue
            if i==0 and prev in (t,u): continue
            if i>0 and (t==a[-1]!=22 or u==b[-1]!=22): continue
            if j<i<=g and t!=b[-1]: continue
            if g<i<=j and u!=a[-1]: continue
            d=left-(t!=base[i])
            if d<0 or d>5-i: continue
            yield from dfs(a+(t,),b+(u,),ha+(26 if t==26 else 0,),hb+(26 if u==26 else 0,),d,live&mask)
    for j,g in permutations(range(6),2):
        yield from dfs((),(),(),(),cost,-1)

def run_one(p,r,x,fixed,rev,cost=2):
    q=solve.change(p,(5,33,1))
    allowed,A,B=domain(q,r,x,rev)
    base=q['crib'][0][30:]
    prev=q['crib'][0][29]
    counts=Counter()
    trials=sorted(set(generate(base,prev,allowed,fixed,cost)),key=lambda a:(len(set(a[2]+a[3])&{22,23,24,25}),a))
    counts['trials']=len(trials)
    print('candidates',x,fixed,rev,cost,len(trials),flush=True)
    A=lru_cache(40)(A)
    B=lru_cache(40)(B)
    for j,g,u,v in trials:
        joint=A(u)&B(v)
        if not joint: continue
        counts['matched']+=1
        for t in range(27):
            joint-=B(u[:j]+(t,)+u[j+1:])
            if not joint: break
        if not joint: continue
        code,vals=min(joint)
        sig=canonical(vals+code)
        h=replace(q,0,q['crib'][0][:30]+list(u))
        clean,fits=refit(h,r,sig,j+30)
        assert clean==[x] and {v for v,pos,t in fits if pos==30+j}=={x}
        return counts,dict(sig=list(sig),source=x,other=3-x,trueGap=30+j,gap=30+g,token=v[g],
                    before=u,after=v,clean=clean,support=sorted(fits),keyA=fits[x,j+30,u[j]],keyB=fits[3-x,g+30,v[g]])
    return counts,None

def run():
    start=cpu()
    p,r=data()[6]
    obj={}
    for fixed in [True,False]:
        for x in (1,2):
            try:
                a,t=solve.timed(run_one,p,r,x,fixed,False,limit=30)
                b,u=solve.timed(run_one,p,r,x,fixed,True,limit=30)
                assert a==b
                print(a[0],bool(a[1]),t,u,flush=True)
                obj[str((fixed,x))]=dict(cpu=[t,u],stats=a[0],witness=a[1])
            except TimeoutError:
                print('UNKNOWN',fixed,x,flush=True)
                obj[str((fixed,x))]=dict(status='UNKNOWN',witness=None)
            save('interval.json',dict(cpu=cpu()-start,runs=obj))
            if obj[str((fixed,x))]['witness']: return
if __name__=='__main__': run()
