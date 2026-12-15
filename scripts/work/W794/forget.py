"""Follow-ups 9 and 10. Exact component minima, and coupled dropout order statistics."""
import sys
import time
import json
from itertools import combinations
import numpy as np
from scipy.stats import beta
from base import (LANG, A, C, OUT, X, NCLK, NEXT, DEPTH, CP, CQ, CC, rng, gen, dump, count,
                  roundtrip, LEN)
from fresh import samples, histories, injections

EYE = np.array(json.loads((OUT/'eyes.json').read_text())['counts'])
OUTER = [(0,1,25,50),(6,8,21,43)]
P,Q,T = np.array([(p,q,c) for p,q,l,r in OUTER for c in range(l,r)]).T
STORED = json.loads((OUT/'placement.json').read_text())['masks']
PAT = np.array([[bool(z>>j&1) for z,n in zip(row,(25,22)) for j in range(n)] for row in STORED])
assert np.array_equal(PAT[:3],PAT[[0,4,5]]) and (PAT.sum(1)==EYE[:,0]+19).all()
END = NCLK  # disable orders are 1..NCLK-1. Segment lengths 0 to NCLK-1 inclusive.
CELLS = [0,1,2,3]


def joined(a,j):
    """Minimum rank equality pattern, up to 2 joins per clock, in pair order."""
    y = a.copy()
    for p,q,l,r in OUTER:
        t = T[(P==p)&~PAT[j]]
        # Equalities requested only on copied letters, thus no component can
        # ever demand one rank for two different letters.
        prev = y[:,:,t]
        y[:,:,t] = np.where(prev==y[:,q:q+1,t],y[:,p:p+1,t],prev)
    ok = ((y[:,P,T]!=y[:,Q,T])==PAT[j]).all(1)
    return y,ok


def graph_check(x,h,j):
    """Construct partial injection tables from connected components at each clock."""
    y = np.full_like(x,-1)
    groups = {c:[] for c in range(1,NCLK)}
    for p,q,c,d in zip(P,Q,T,PAT[j]):
        groups[c].append((p,q,d))
    for c in groups:
        panels = [p for p in range(9) if c<LEN[p]]
        links = {p:set() for p in panels}
        for p,q in combinations(panels,2):
            if (x[p,c],h[p,c])==(x[q,c],h[q,c]):
                links[p].add(q)
                links[q].add(p)
        for p,q,d in groups[c]:
            if not d:
                links[p].add(q)
                links[q].add(p)
        for u in panels:
            if y[u,c]!=-1:
                continue
            todo = [u]
            while todo:
                v = todo.pop()
                if y[v,c]==-1:
                    y[v,c]=u
                    todo.extend(links[v])
        if any((y[p,c]!=y[q,c])!=d for p,q,d in groups[c]):
            return None
        for p,q in combinations(panels,2):
            if h[p,c]==h[q,c]:
                assert (y[p,c]==y[q,c])==(x[p,c]==x[q,c])
    return y


def eligible_states(x,y,order,j):
    # The required rank comparison must hold either before or after each switch.
    need = (y[:,P,T]!=y[:,Q,T]) != PAT[j]
    stop = (x[:,P,T]!=x[:,Q,T]) != PAT[j]
    lo = np.where(need,order[:,T],0).max(1)
    hi = np.where(stop,order[:,T],END).min(1)
    return lo,hi


def intervals(x,y,order):
    """Each equal-rank cell holds on an interval, possibly empty. Sweep endpoints."""
    a,b = C['equal'](y),C['equal'](x)
    start = np.where(a,0,order[:,X.OC])
    stop = np.where(b,END,order[:,X.OC])
    u = np.maximum(start[:,NEXT],start[:,NEXT+1])
    v = np.minimum(stop[:,NEXT],stop[:,NEXT+1])
    i,z = np.where(v>u)
    bins = np.zeros((len(a),END+1),np.int16)
    np.add.at(bins,(i,u[i,z]),1)
    np.add.at(bins,(i,v[i,z]),-1)
    return bins.cumsum(1)[:,:END]


def scan(x,h,y,order,check=False):
    a = 32*x+h
    k,r = C['count'](C['equal'](a)).T
    # Every active or disabled table must match on identical full inputs.
    ids = np.where(r<=1)[0]
    free = np.zeros((len(x),6,3),bool)
    free[:,:,0] = r[:,None]<=EYE[:,1]
    fits = np.zeros((len(x),6),bool)
    wider = np.zeros(len(x),bool)
    sub = a[ids]
    for j in CELLS:
        if len(ids):
            z,ok = joined(sub,j)
            f = count(z)
            for s in np.flatnonzero((PAT==PAT[j]).all(1)):
                free[ids,s,1] = ok&(f[:,1]<=EYE[s,1])
                free[ids,s,2] = free[ids,s,1]&(f[:,2]<=EYE[s,2])
    if len(ids):
        x1,y1,h1,u = x[ids],y[ids],h[ids],order[ids]
        # Third-largest switch time among mismatching copied ranks.
        w = np.where(y1[:,CP,CC]!=y1[:,CQ,CC],u[:,CC],0)
        first = np.partition(w,-3,axis=1)[:,-3]
        forced = C['equal'](x1)&(C['equal'](h1)|(u[:,X.OC]<=first[:,None]))
        wider[ids] = C['count'](forced)[:,1]<=1
        for j in CELLS:
            lo,hi = eligible_states(x1,y1,u,j)
            b = np.where(lo<hi)[0]
            if len(b):
                pairs = intervals(x1[b],y1[b],u[b])
                t = np.arange(END)
                fit = ((pairs<=EYE[j,1])&(t>=lo[b,None])&(t<hi[b,None])).any(1)
                for s in np.flatnonzero((PAT==PAT[j]).all(1)):
                    fits[ids[b],s] = fit
    assert (fits<=free[:,:,1]).all()
    if check:
        # Scan the empty subset and all 136 successive prefixes on a few examples.
        for i in sorted(set(range(3))|set(ids[:4].tolist())):
            off = order[i,None,None,:]<=np.arange(END)[:,None,None]
            rank = np.where(off,x[i],y[i])
            aa = count(rank)
            differences = rank[:,P,T]!=rank[:,Q,T]
            response = (((differences[:,None,:]==PAT).all(2))&(aa[:,1,None]<=EYE[:,1])).any(0)
            assert np.array_equal(response,fits[i])
            floor = count(np.where(off,x[i],a[i]))
            assert wider[i] == ((aa[:,0]<=2)&(floor[:,1]<=1)).any()
            assert np.array_equal(intervals(x[i:i+1],y[i:i+1],order[i:i+1])[0],aa[:,1])
    return free,fits,wider


def replay(x,h):
    n = len(x)
    checks = []
    for j in CELLS:
        a,ok = joined(x*32+h,j)
        legal = []
        for i in range(n):
            y = graph_check(x[i],h[i],j)
            assert ok[i] == (y is not None)
            if ok[i]:
                assert (count(y[None])==count(a[i:i+1])).all()
                legal.append(y)
        if legal:
            roundtrip(np.array(legal),1)
        checks.append(len(legal))
    return checks


def run(lang,m,n,pilot):
    t = time.perf_counter()
    labels = ('drop','pilot' if pilot else 'study',lang,m)
    g = rng(*labels,'tx')
    bg,tg,sg = [gen(*labels,k) for k in ('bits','tables','order')]
    free = np.zeros((6,3),np.int64)
    fits = np.zeros(6,np.int64)
    union = np.zeros(2,np.int64)
    stats = [0,0]
    for lo in range(0,n,500):
        x = samples(g,lang,500,stats)
        bits = bg.integers(2,size=(len(x),A[lang]),dtype=np.int16)
        h = histories(x,bits,m)
        y = injections(tg,x,h)
        z = np.tile(np.arange(NCLK,dtype=np.int16),(len(x),1))
        z[:,1:] = sg.permuted(z[:,1:],axis=1)
        a,b,c = scan(x,h,y,z,not lo)
        if not lo and not pilot:
            checks = replay(x[:100],h[:100])
        free+=a.sum(0)
        fits+=b.sum(0)
        union += [b.any(1).sum(),c.sum()]
        if (lo+500)%200000==0:
            print(lang,m,lo+500,round(time.perf_counter()-t,1),flush=True)
    sec = time.perf_counter()-t
    print(lang,m,n,sec,union,flush=True)
    return dict(n=n,seconds=sec,stats=stats,minima=free,dropout=fits,any_and_wider=union,
                upper=beta.isf(.01/12,union+1,n-union),legal_checks=checks if not pilot else None)


if __name__ == '__main__':
    if sys.argv[1]=='pilot':
        dump('forget_pilot',{l+str(m):run(l,m,5000,True) for l in LANG for m in DEPTH})
    else:
        lang = sys.argv[1]
        for m in DEPTH:
            dump('forget_'+lang+str(m),run(lang,m,int(sys.argv[2]),False))
