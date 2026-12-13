"""Upper bounds by weighted packing of connected pieces. Lower bounds by completion."""
from check import *
from audit import residues, group_list
from scipy.optimize import linprog
from tight import find,pace
from scipy.sparse import csc_matrix
import numpy as np
from itertools import product

B,C,S0=load()
@lru_cache(None)
def ok(row):
    if ok.cache_info().misses%300==0:pace()
    if len(row)>2 and not all(ok(pair) for pair in combinations(row,2)):return False
    return all(residues(w,row,2) for w in B)

def weights(c):
    return Counter(tuple(sorted(e)) for e in c if e[0]!=e[1])

def connected(c,stock=True):
    # Intersect a real pool with the match graph and split into connected pieces.
    # Every remaining piece can be used as an upper-bound column.
    cost=weights(c)
    adj=[set() for _ in range(83)]
    for x,y in cost:
        if not stock or ok((x,y)):
            adj[x].add(y);adj[y].add(x)
    rows={(x,) for x in range(83)}
    values={}
    for _ in range(4):
        more=set()
        for row in rows:
            for a in set.union(*(adj[x] for x in row)).difference(row):
                r=tuple(sorted(row+(a,)))
                if not stock or ok(r):more.add(r)
        for r in sorted(more):values[r]=sum(cost[e] for e in combinations(r,2))
        rows=more
    return values

def incidence(rows):
    x=[a for r in rows for a in r]
    return csc_matrix((np.ones(len(x)),x,np.cumsum([0]+list(map(len,rows)))),shape=(83,len(rows)))

def packing(c,stock=True):
    d=connected(c,stock)
    rows=list(d)
    vals=np.array(list(d.values()))
    a=incidence(rows)
    lp=linprog(-vals,A_ub=a,b_ub=np.ones(83),method='highs',options={'threads':1})
    assert lp.success
    scale=1000000
    y=np.maximum(0,np.rint(-scale*lp.ineqlin.marginals)).astype(int).tolist()
    for r,v in d.items():
        y[r[0]]+=max(0,scale*v-sum(y[x] for x in r))
    assert all(sum(y[x] for x in r)>=scale*v for r,v in d.items())
    ub=sum(y)//scale
    if len(c)>100:print("LP",len(rows),-lp.fun,ub,flush=True)
    x=lp.x
    if np.max(abs(x-x.round()))>1e-6:
        chosen=find(d,y,scale,ub,x)
        assert chosen is not None
    else:chosen=[r for r,z in zip(rows,x) if z>.5]
    assert len(set(chain(*chosen)))==sum(map(len,chosen))
    lb=sum(d[r] for r in chosen)
    return dict(pieces=len(rows),dual=y,scale=scale,upper=ub,packed=lb,chosen=chosen)

def pair_info(c):
    selfmatches=[]
    count=[]
    order=[]
    legal=[]
    for j,(x,y) in enumerate(c):
        if x==y:selfmatches.append(j);continue
        row=tuple(sorted((x,y)))
        if ok(row):legal.append(j);continue
        # Order-free feasibility via possible splits of first/last fragment lengths.
        bad=[i for i,w in enumerate(B) if not residues(w,row,2)]
        no=[i for i in bad if not counts(B[i].count(x),B[i].count(y))]
        i=(no or bad)[0]
        (count if no else order).append([j,i,[z for z in B[i] if z in row]])
    return dict(same=selfmatches,counts=count,order=order,legal=legal)

@lru_cache(None)
def counts(a,b):
    # Each complete deck consumes (2,2). Given cut, enumerate partial ends.
    for cut in range(4):
        h=min(4-cut,a+b)
        full,t=divmod(a+b-h,4)
        for i,j in product(range(3),repeat=2):
            if 0<=h-i<=2 and 0<=t-j<=2 and a==i+2*full+j:return True
    return False

if __name__=='__main__':
    start=time.monotonic()
    out=[]
    for i,c in enumerate(C+[list(chain(*C))],1):
        info=pair_info(c)
        r=packing(c)
        sans=packing(c,False) if i<=18 else None
        print(i,len(c),list(map(len,info.values())),r['pieces'],r['upper'],r['packed'],
              len(r['chosen']),sans and (sans['upper'],sans['packed']),flush=True)
        out.append(dict(pair=info,stock=r,size=sans))
    save('packing',out)
    print(time.monotonic()-start)
