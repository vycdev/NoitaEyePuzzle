"""Minimum independent segments by conflict intervals and by direct segmentation."""
from guide import OUT,load,rng,H,S
from replay import layout,matrix
from itertools import combinations
from collections import Counter
import json,time

def stab(t,v,p,allowed):
    b=matrix(v)
    a=matrix(t,max(p,1))
    errors=b^a if p else b-a
    proof=[]
    last=0
    for i,j in sorted(errors,key=lambda q:q[::-1]):
        if last<=i:
            best=max((u for u in allowed if u<=j),default=0)
            if best<=i: return None,[i,j]
            last=best
            proof.append([i,j,last])
    return len(proof),proof

def shortest(t,v,p,allowed):
    n=len(t)
    cost=[n+1]*(n+1)
    cost[0]=-1
    for l in range(n):
        if cost[l]==n+1:continue
        pos=Counter()
        prev={}
        tokens=set()
        for j in range(l,n):
            c=t[j]
            token=(c,pos[c]%max(p,1))
            pos[c]+=1
            if v[j] in prev:
                if prev[v[j]]!=token:break
            elif p and token in tokens:break
            prev[v[j]]=token
            tokens.add(token)
            if j+1==n or j+1 in allowed:
                cost[j+1]=min(cost[j+1],cost[l]+1)
    return cost[n] if cost[n]<=n else None

def exhaustive(t,v,p,allowed):
    for k in range(len(allowed)+1):
        for cuts in combinations(allowed,k):
            for l,r in zip((0,)+cuts,cuts+(len(t),)):
                a=matrix(t[l:r],max(p,1))
                b=matrix(v[l:r])
                if b-a or (p and a-b):break
            else:return k

def seams(x,y):
    if ' ' in y:
        return {i for i in range(1,len(x+y)) if ' ' in (x+y)[i-1:i+1] or i==len(x)}
    z=(H.split() if x else [])+S.split()
    assert x+y==''.join(z)
    return {sum(map(len,z[:i])) for i in range(1,len(z))}

def main():
    start=time.monotonic()
    for i in range(400):
        g=rng('cuts',i)
        n=g.randint(2,11)
        t=''.join(g.choices('ABCD',k=n))
        v=g.choices(range(5),k=n)
        a={j for j in range(1,n) if g.randrange(4)}
        for p in (0,1,2):
            assert stab(t,v,p,a)[0]==shortest(t,v,p,a)==exhaustive(t,v,p,a)
    out=[]
    for k,x,y,site,v in layout(load()):
        for p in (0,1,2):
            for word,a in enumerate((set(range(1,len(v))),seams(x,y))):
                num,cert=stab(x+y,v,p,a)
                assert num==shortest(x+y,v,p,a)
                out.append([k,site,p,word,num,cert])
    elapsed=time.monotonic()-start
    for name in sorted(set(r[0] for r in out)):
        for p in (0,1,2):
            fr=[n for k,s,q,w,n,c in out if name==k and q==p and not w]
            wr=[n for k,s,q,w,n,c in out if name==k and q==p and w and n is not None]
            print(name,p,min(fr),max(fr),len(wr),min(wr,default=None))
    print(elapsed)
    (OUT/'resets.json').write_text(json.dumps(dict(rows=out,seconds=elapsed))+'\n')
if __name__=='__main__':main()
