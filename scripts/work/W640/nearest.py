"""Enumerate all pair-7 controls directly and minimize actual wire changes."""
from collections import Counter,defaultdict
from time import process_time as cpu
from itertools import product
from unittest.mock import patch
import numpy as np
from scipy.optimize import linear_sum_assignment
import trial,maps,rivals
from inputs import out,save
from screen640 import data,compare
from solve import change,complete,timed,replay
from multiple import facts
from continuations import canonical,observed
from holes import test

def physical(p,m):
    short={k:[r[:30] for r in v] for k,v in p.items()}
    old=set(sum(short['crib'],[]))
    names=set(sum(p['crib'],[]))
    held=sorted(names-{26})
    packets=[]
    for bank in maps.maps(short,dict(move=m,witness_sites=list(range(27)))):
        root=list(range(83,166))
        for (_,t,d,g) in facts(short,m): root[d[bank[t]]]=g
        # Advance physical decks with arbitrary distinct fresh labels.
        panels=[]
        for r in p['crib']:
            cards=root[:]
            for j,t in enumerate(r):
                if j>=30: panels.append(cards)
                cards=cards[1:]+cards[:1]
                if t==26: cards=[cards[x] for x in m]
        for s in rivals.extensions(m,bank,old,names):
            packets.append([[d[s[u]] for u in range(27)] for d in panels])
    return packets

def direct(p,rows):
    names=set(sum(p['crib'],[]))-{26}
    orig=[t for r in p['crib'] for t in r[30:]]
    counts=Counter(sum(p['crib'],[]))
    result=[]
    hist=Counter()
    for u in sorted(names-{orig[33]}):
        text=orig[:]
        text[33]=u
        def emit(key):
            return canonical([d[t] for d,t in zip(key,text)])
        clean=[{emit(key) for key in arm} for arm in rows]
        for v in sorted(names-{orig[3]}):
            if v==orig[33] and counts[v]==1: continue
            text[3]=v
            changed=[{emit(key) for key in arm} for arm in rows]
            for sig in (clean[0]&changed[1])|(clean[1]&changed[0]):
                a,b=[sum(1<<j for j,s in enumerate(q) if sig in s) for q in (clean,changed)]
                result.append((33,u,3,v,a,b,sig))
                hist[u,v]+=1
    return sorted(result),hist

def align(p,sig):
    old=set(g for row in p['glyphs'] for g in row[:30])
    free=sorted(set(range(83))-old)
    orig=[g for row in p['glyphs'] for g in row[30:]]
    scores=np.zeros((len(free),len(free)),dtype=int)
    for x,g in zip(sig,orig):
        if x>=83 and g in free: scores[x-83,free.index(g)]+=1
    a,b=linear_sum_assignment(scores,maximize=True)
    table={83+i:free[j] for i,j in zip(a,b)}
    new=[table.get(x,x) for x in sig]
    return [[z,x,y] for z,(x,y) in enumerate(zip(orig,new)) if x!=y],new

def samekey(p,m,results):
    keys={}
    for s in maps.maps(p,dict(move=m,witness_sites=list(range(27)))):
        roots={g:d[s[t]] for c,t,d,g in facts(p,m)}
        known={x:g for g,x in roots.items()}
        for z,u,w,v,_,_,sig in results:
            q=change(p,(5,33,u))
            raw=[known.get(d[s[t]],83+d[s[t]]) for (i,j),t,d,g in facts(q,m) if j>=30]
            # Unlike the canonical signature, some known slots have fresh glyphs.
            free=set(range(83))-set(g for row in p['glyphs'] for g in row[:30])
            labels=canonical([x+200 if x in free else x for x in raw])
            if labels!=sig: continue
            wk=complete(83,27,m,dict(enumerate(s)),roots)
            replay(p,m,wk)
            obs=[[] for _ in q['crib']]
            for (i,j),t,d,g in facts(q,m): obs[i].append(wk['deck'][d[s[t]]])
            q=q|dict(glyphs=obs)
            assert observed(q)==sig
            replay(q,m,wk)
            keys[u,v,sig]=(wk,q)
    return keys

def main():
    start=cpu()
    p,r=data()[6]
    rows=[timed(physical,p,m)[0] for m in r['offers']]
    results,hist=direct(p,rows)
    (_,check),_=timed(test,p,r['offers'],[1,2],[3,33],0)
    assert results==check and len(results)==1682
    exact=timed(samekey,p,r['offers'][0],results)[0]
    distances=Counter()
    near=[]
    for z,u,w,v,a,b,sig in results:
        diff,new=align(p,sig)
        distances[len(diff)]+=1
        near.append((len(diff),(u,v,sig) not in exact,u,v,sig,diff,new))
    d,other,u,v,sig,diff,new=min(near)
    assert d>0 and all(sig!=observed(p) for *_,sig in results)
    q=change(p,(5,33,u))
    if not other:
        key,q=exact[u,v,sig]
    else:
        key=None
        q=q|dict(glyphs=[r[:30]+new[6*i:6*i+6] for i,r in enumerate(p['glyphs'])])
    assert observed(q)==sig
    changes=[[i,j,x,y] for i,row in enumerate(q['glyphs']) for j,y in enumerate(row)
             if (x:=p['glyphs'][i][j])!=y]
    assert len(changes)==d
    hits=[]
    for grid in [q,change(q,(0,33,v))]:
        winners={}
        for rank,m in enumerate(r['offers'],1):
            a,_,_=compare(grid,m,h=None)
            if a: winners[rank]=a[None]
        assert list(winners)==[len(hits)+1]
        hits.append(winners)
    assert cpu()-start<300
    obj=dict(cpu=cpu()-start,counts=[[*k,n] for k,n in sorted(hist.items())],
             distance=distances,same_key=len(exact),edits=[[5,33,13,u],[0,33,3,v]],
             wire=changes,shared=key,selected=hits)
    save('nearest.json',obj)
    print(obj['counts'],distances,len(exact),obj['edits'],changes,cpu()-start)
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
