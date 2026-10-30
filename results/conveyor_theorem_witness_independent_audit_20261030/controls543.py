#!/usr/bin/env python3
"""Development checks: exact relative-state recursion and independent deck replay."""
from fractions import Fraction as F
from collections import defaultdict
from itertools import product
import json

def comp(a,b): return tuple(a[i] for i in b)
def inv(p): return tuple(p.index(i) for i in range(len(p)))
def legal(u,r):
    return len(set(r)) == len(r) and all(u[a][r[b]] not in r for a in range(len(r)) for b in range(len(r)))
def phase(u,r,weights,k):
    n=len(u[0]); identity=tuple(range(n)); dist={identity:F(1)}; curves=[]
    neq=1-sum(w*w for w in weights)
    for t in range(9):
        unequal=t<k
        choices=[(a,b,weights[a]*weights[b]/neq) for a in range(len(r)) for b in range(len(r)) if a!=b] if unequal else [(a,a,weights[a]) for a in range(len(r))]
        val=sum(v*w for d,v in dist.items() for a,b,w in choices if d[r[b]]==r[a])
        if t: curves.append(val)
        nxt=defaultdict(F)
        for d,v in dist.items():
            for a,b,w in choices: nxt[comp(comp(inv(u[a]),d),u[b])]+=v*w
        dist=nxt
    return curves

def physical(u,r,weights,k):
    n=len(u[0]); ident=tuple(range(n)); neq=1-sum(w*w for w in weights); states={(ident,ident):F(1)}; out=[]
    for t in range(9):
        choices=[(a,b,weights[a]*weights[b]/neq) for a in range(len(r)) for b in range(len(r)) if a!=b] if t<k else [(a,a,weights[a]) for a in range(len(r))]
        v=sum(p*w for (d,e),p in states.items() for a,b,w in choices if d[r[a]]==e[r[b]])
        if t:out.append(v)
        nxt=defaultdict(F)
        for (d,e),p in states.items():
            for a,b,w in choices:nxt[(comp(d,u[a]),comp(e,u[b]))]+=p*w
        states=nxt
    return out

def deterministic(u,r):
    a,b=u; d=comp(inv(a),b); x=r[0]; out=[]
    for i in range(8):out.append(int(d[x]==x));x=a[x]
    return out

def main():
    u=((1,2,3,4,5,6,7,0),(2,3,4,1,5,6,7,0));r=(0,4)
    assert legal(u,r) and not legal(u,(0,0))
    assert deterministic(u,r)==[0,0,0,0,1,1,1,1]
    assert deterministic((u[0],u[0]),r)==[1]*8
    w=(F(1,3),F(2,3)); results={}
    for k in (1,4,8,9):
        a=phase(u,r,w,k);b=physical(u,r,w,k);assert a==b
        results[str(k)]=[str(x) for x in a]
    print(json.dumps({'witness':'00001111','legal':True,'nonconveyor':'11111111','K_curves':results,'note':'Exact recursion and physical deck aggregation, not full source-word enumeration.'},indent=2))
if __name__=='__main__':main()
