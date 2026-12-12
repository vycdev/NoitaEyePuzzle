"""Maximal feasible boxes yield stronger lower-bound clauses."""
from functools import lru_cache
from time import process_time
from unittest.mock import patch
import maps
from neighbors import faster
from minimum import (G,R,read,write,utc,cut,check_lower,graph,bounded,
                     lengths,backward,test)


def minimum(clauses):
    # A stronger clause has greater matching lengths in every coordinate.
    unique=set(map(tuple,clauses))
    cs=[c for c in unique if not any(d!=c and all(a<=b for a,b in zip(c,d)) for d in unique)]
    masks=[[sum(1<<j for j,c in enumerate(cs) if c[i]>=v) for v in range(7)] for i in range(9)]
    @lru_cache(None)
    def visit(i,pending):
        if not pending:
            return (0,)*(9-i)
        if i==9:
            return (100,)
        return min(((v,)+visit(i+1,pending&m) for v,m in enumerate(masks[i])
                    if not v or m!=masks[i][v-1]),key=sum)
    return visit(0,(1<<len(cs))-1)


def run():
    start=process_time()
    tasks={}
    for i,r in read(R/'scores.json')['rows'].items():
        packet,moves=read(G/'filter'/r['pair']/'in.json')
        for m in moves:
            tasks[f"{i}.{m['index']}"]=(packet,m,m['index'] in r['keep'])
    clauses=[]
    for proof in read(R/'minimum.json')['proofs']:
        p,m,_=tasks[proof['tag']]
        assert proof['matches']==lengths(p,m,proof['witness'])
        clauses.append(proof['matches'])
    proofs=[]
    calls=0
    exact=False
    def solve(x):
        nonlocal calls
        calls+=1
        status,_,w=bounded(graph,cut(p,x),m)
        if status=='UNKNOWN' or process_time()-start>=180:
            raise TimeoutError
        return w
    with patch.object(maps,'components',faster()):
        try:
            while True:
                levels=minimum(clauses)
                for tag,(p,m,keep) in tasks.items():
                    if keep:
                        continue
                    w=solve(levels)
                    if not w:
                        continue
                    x=list(levels)
                    for i in range(9):
                        high=7
                        while x[i]+1<high:
                            j=(high+x[i])//2
                            trial=x[:]
                            trial[i]=j
                            alt=solve(trial)
                            if alt:
                                x,w=trial,alt
                            else:
                                high=j
                    assert x==lengths(p,m,w)
                    clauses.append(x)
                    proofs.append(dict(tag=tag,trial=levels,matches=x,witness=w))
                    break
                else:
                    exact=True
                    break
        except TimeoutError:
            pass
    levels=minimum(clauses)
    check_lower(clauses,sum(levels))
    best=levels if exact else [6]*9
    final={}
    for tag,(p,m,keep) in tasks.items():
        out=test(cut(p,best),m)
        assert all(r['verdict']==('SAT' if keep else 'UNSAT') for r in out.values())
        final[tag]=out
    write(R/'refit.json',dict(utc=utc(),cpu=process_time()-start,lower=sum(levels),upper=sum(best),
          best=best,exact=exact,proofs=proofs,final=final,calls=calls))
    print('refit',best,sum(levels),len(proofs),calls)


if __name__=='__main__':
    run()
