"""Exact invariant under all orderings of the original contiguous slots."""
from collections import Counter
import json,time
from functools import lru_cache
from screen import inputs,menu,OUT,rng,plants


def profile(d):
    return tuple(sorted(d.values(),reverse=True))


def threshold(t):
    return [sum(c>=k for c in t) for k in range(1,1+max(t))]


def local(xs,s):
    t = profile(Counter(s))
    a = threshold(t)
    rows = []
    for p,x in enumerate(xs):
        for i in range(1,len(x)-len(s)+1):
            d = Counter(x[i:i+len(s)])
            z = profile(d)
            cost = len(s)-sum(min(u,v) for u,v in zip(t,z))
            assert cost==len(s)-sum(min(u,v) for u,v in zip(a,threshold(z)))
            assert (cost==0)==(t==z)
            rows.append((cost,p,i,d))
    return sorted(rows,key=lambda y:y[:3])


def joint(a,b):
    return tuple(sorted((a[v],b[v]) for v in a.keys()|b.keys()))


@lru_cache(None)
def distance(t,z):
    # Match the paired source counts to the available paired wire counts.
    # Pad the wire with unused ranks where necessary.
    if len(z)<len(t):
        z=z+((0,0),)*(len(t)-len(z))
    mat=[[min(a,c)+min(b,d) for c,d in z] for a,b in t]
    n,m=len(t),len(z)
    u=[max(row) for row in mat]
    v=[0]*m
    owner=[-1]*m
    for new in range(n):
        S={new}
        T=set()
        parent={}
        while True:
            d,i,j=min((u[i]+v[j]-mat[i][j],i,j) for i in S for j in range(m) if j not in T)
            assert d>=0
            for a in S:
                u[a]-=d
            for b in T:
                v[b]+=d
            parent[j]=i
            if owner[j]<0:
                while i!=new:
                    old=owner.index(i)
                    owner[j]=i
                    j=old
                    i=parent[j]
                owner[j]=new
                break
            T.add(j)
            S.add(owner[j])
    assert min(u+v)>=0 and all(u[i]+v[j]>=w for i,row in enumerate(mat) for j,w in enumerate(row))
    assert sorted(i for i in owner if i>=0)==list(range(n))
    weight=sum(mat[i][j] for j,i in enumerate(owner) if i>=0)
    assert weight==sum(u)+sum(v)
    return sum(a+b for a,b in t)-weight


def bestpair(left,right,a,b):
    t=joint(Counter(a),Counter(b))
    best=100
    ties=0
    at=None
    checked=0
    for ca,p,i,u in left:
        for cb,q,j,v in right:
            if ca+cb>best:
                break
            if p==q:
                continue
            z=joint(u,v)
            d=distance(t,z)
            assert d>=ca+cb and (d==0)==(z==t)
            checked+=1
            if d<best:
                best=d
                ties=0
                at=(p,i,q,j)
            if d==best:
                ties+=1
    return dict(minimum=best,at=at,ties=ties,examined=checked)


def summary(rows):
    return dict(hist=Counter(c for c,*_ in rows),first=rows[0][:3])


def main():
    start=time.monotonic()
    xs=inputs()
    packets=[]
    plants(xs,packets)
    for k,y in enumerate(packets):
        key,a,b,h=list(menu())[k%4]
        p,i,q,j=json.loads((OUT/'screen.json').read_text())['plants'][k][1]
        r=rng('route',k+1)
        s=a+b[h:] if h else a
        u=list(y[p][i:i+len(s)])
        r.shuffle(u)
        assert profile(Counter(s))==profile(Counter(u))
        if not h:
            v=list(y[q][j:j+len(b)])
            r.shuffle(v)
            t=joint(Counter(a),Counter(b))
            z=joint(Counter(u),Counter(v))
            assert t==z and distance(t,z)==0
    out={}
    for key,a,b,h in menu():
        if h:
            out[key]=summary(local(xs,a+b[h:]))
        else:
            left,right=local(xs,a),local(xs,b)
            out[key]=dict(A=summary(left),B=summary(right),full=bestpair(left,right,a,b))
        print(key,out[key],distance.cache_info(),flush=True)
    out['elapsed']=time.monotonic()-start
    print(out['elapsed'])
    (OUT/'routes.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
