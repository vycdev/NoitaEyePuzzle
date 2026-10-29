#!/usr/bin/env python3
"""Independent triangle and exact paired arithmetic; artificial span fixtures only."""
import collections, itertools, json, math
from pathlib import Path

def triangle(bodies, spans):
    edges = collections.defaultdict(list)
    for s in spans:
        f = dict(s['arrows'])
        if len(f) != len(set(f.values())): raise ValueError('not bijective')
        edges[s['i'],s['j']].append((s['start'],s['end'],s['offset'],f))
        edges[s['j'],s['i']].append((s['other_start'],s['other_end'],-s['offset'],{v:k for k,v in f.items()}))
    cycles = opportunities = agreements = conflicts = best = 0
    for a,b,c in itertools.permutations(range(len(bodies)),3):
        for x,y,z in itertools.product(edges[a,b],edges[b,c],edges[c,a]):
            lo1,hi1,d1,f=x; lo2,hi2,d2,g=y; lo3,hi3,d3,h=z
            if d1+d2+d3: continue
            lo=max(lo1,lo2-d1,lo3-d1-d2); hi=min(hi1,hi2-d1,hi3-d1-d2)
            if lo>=hi: continue
            labels=set(bodies[a][lo:hi]); outcomes=[h[g[f[v]]]==v for v in labels]
            cycles+=1; opportunities+=len(labels); agreements+=sum(outcomes); conflicts+=len(labels)-sum(outcomes)
            if all(outcomes): best=max(best,len(labels))
    return dict(cycles=cycles,opportunities=opportunities,agreements=agreements,conflicts=conflicts,best=best,hit=best>=25 and conflicts==0)

def paired(fi,en):
    if len(fi)!=len(en): raise ValueError('unpaired')
    if any(type(x) is not bool for x in fi+en): raise ValueError('not Boolean')
    plus=sum(x and not y for x,y in zip(fi,en)); minus=sum(y and not x for x,y in zip(fi,en)); both=sum(x and y for x,y in zip(fi,en)); n=plus+minus
    return dict(fi_only=plus,en_only=minus,both=both,neither=len(fi)-n-both,discordant=n,p=sum(math.comb(n,k) for k in range(plus,n+1))/2**n)

def fixture(n):
    bodies=[[j%n for j in range(136)] for _ in range(9)]
    edges=[]
    for a,b in ((0,1),(1,2),(0,2)):
        edges.append(dict(i=a,j=b,start=0,end=n,other_start=0,other_end=n,offset=0,arrows=[(j,j) for j in range(n)]))
    return bodies,edges

def run():
    out={}
    for n in (24,25):
        b,e=fixture(n); x=triangle(b,e); assert x['cycles']==6 and x['opportunities']==6*n and x['best']==n and x['hit']==(n==25);out[str(n)]=x
    b,e=fixture(25); no=triangle(b,e[:-1]);assert no['cycles']==0 and not no['hit'];out['missing_edge']=no
    # Deliberately inconsistent supplied span metadata, so this is an arithmetic carrier,
    # not a claim that a canonical detector can emit this physical packet.
    for a,c in ((3,4),(4,5),(3,5)):
        f=[(0,1),(1,0)] if (a,c)==(3,5) else [(0,0),(1,1)]
        e.append(dict(i=a,j=c,start=0,end=2,other_start=0,other_end=2,offset=0,arrows=f))
    x=triangle(b,e);assert x['best']==25 and x['conflicts']>0 and not x['hit'];out['separate_conflict']=x
    assert paired([True,False,True,False],[False,True,True,False])==dict(fi_only=1,en_only=1,both=1,neither=1,discordant=2,p=.75)
    assert paired([False],[False])['p']==1
    for n in range(9):
        for k in range(n+1):
            brute=sum(sum(w)>=k for w in itertools.product((0,1),repeat=n))/2**n
            exact=sum(math.comb(n,j) for j in range(k,n+1))/2**n
            assert brute==exact
    out['exact_tail_cases']=45;out['scope']='Artificial span/count arithmetic only; no physical packet or canonical detector validation.'
    return out
if __name__=='__main__':
    result=run();Path(__file__).with_name('AUDIT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
