"""Minimum corrections to the five-slot rule for exceptional pair-7 controls."""
from time import process_time as cpu
from collections import defaultdict,Counter
from itertools import product
from unittest.mock import patch
import numpy as np
from scipy.optimize import linear_sum_assignment
import trial,maps,rivals
from inputs import out,save
from screen640 import data
from solve import change,complete,timed,replay
from continuations import packet
from transport7 import project,PERM

def groups(p,r,rev):
    arms=[]
    for grid,m in zip((p,change(p,(0,33,16))),r['offers']):
        a,_=timed(project,grid,m,rev)
        arm=defaultdict(list)
        for bank,(deck,rows) in a.items():
            for u,(sig,slots) in rows.items():
                root={g:x for x,g in deck.items()}
                for g,x in zip(sig,slots): assert root.setdefault(g,x)==x
                arm[u,sig].append((bank,root))
        arms.append(arm)
    return arms

def correction(a,b):
    # If v must move to w, neither v nor w may be fixed. The remaining
    # open path ends can be matched to the open starts within this union.
    d={PERM.get(x,x):b[g] for g,x in a.items()}
    active={v for x,y in d.items() if x!=y for v in (x,y)}
    for v in set(range(83))-active: d[v]=v
    d.update(zip(sorted(active-d.keys()),sorted(active-set(d.values())),strict=True))
    assert len(set(d.values()))==len(d)==83
    return {x:y for x,y in d.items() if x!=y}

def lower(a,b):
    cost=np.ones((83,83),dtype=int)
    for x in range(83): cost[x,PERM.get(x,x)]=0
    for g,x in a.items():
        y=b[g]
        saved=cost[x,y]
        cost[x,:]=1000
        cost[x,y]=saved
    i,j=linear_sum_assignment(cost)
    return int(cost[i,j].sum())

def main():
    start=cpu()
    p,r=data()[6]
    active=sorted(set(sum(p['crib'],[])))
    a,b=groups(p,r,False)
    c,d=groups(p,r,True)
    cases=a.keys()&b.keys()
    assert cases==c.keys()&d.keys() and len(cases)==1682
    hist=Counter()
    records=[]
    for u,sig in sorted(cases):
        scores=[]
        for (s,x),(t,y) in product(a[u,sig],b[u,sig]):
            diff=tuple(v for v,l,h in zip(active,s,t) if l!=h)
            perm=correction(x,y)
            scores.append(((len(diff),len(perm)),diff,s,t,x,y,perm))
        best=min(z[0] for z in scores)
        hist[best]+=1
        if best==(0,0): continue
        alt=[]
        for (s,x),(t,y) in product(c[u,sig],d[u,sig]):
            diff=tuple(v for v,l,h in zip(active,s,t) if l!=h)
            alt.append(((len(diff),lower(x,y)),diff))
        assert sorted(alt)==sorted(z[:2] for z in scores)
        must=set.intersection(*(set(z[1]) for z in scores))
        _,diff,s,t,x,y,perm=min(scores,key=lambda z:z[:4])
        q=packet(change(p,(5,33,u)),sig)
        obs=sum(q['glyphs'],[])
        labels=dict(zip(sig,[g for row in q['glyphs'] for g in row[30:]]))
        wk=complete(83,27,r['offers'][0],dict(zip(active,s)),{labels.get(g,g):slot for g,slot in x.items()})
        replay(q,r['offers'][0],wk)
        deck=[None]*83
        for slot,g in enumerate(wk['deck']):
            v=PERM.get(slot,slot)
            deck[perm.get(v,v)]=g
        w2=complete(83,27,r['offers'][1],dict(zip(active,t)),{g:v for v,g in enumerate(deck)})
        replay(change(q,(0,33,16)),r['offers'][1],w2)
        records.append(dict(u=u,sig=list(sig),pairs=len(scores),best=best,must=sorted(must),
                            edits=diff,correction=perm,keys=[wk,w2]))
    assert len(records)==18 and cpu()-start<300
    print(hist,Counter(tuple(x['must']) for x in records),Counter(tuple(x['edits']) for x in records),cpu()-start)
    save('exception7.json',dict(cpu=cpu()-start,counts=[[*k,v] for k,v in sorted(hist.items())],rows=records))
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
