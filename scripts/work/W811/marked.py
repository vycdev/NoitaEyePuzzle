"""Fair-bit ceiling with the forced outside-adjacency constraint on D.SD."""
from functools import lru_cache
import itertools
from time import perf_counter
import sys
import json
import numpy as np
from shared import B, OUT, rng
from practice import Source
from forced import G,solver
from ceiling import ED,RET


@lru_cache(None)
def plan(mask,m):
    active = [j for j in range(len(ED)) if mask>>j&1]
    def prior(h,c):
        return [j for j in active if ED[j][0]==h and 1<=c-ED[j][1]<=m]
    touched = {j:frozenset(c for h,c in RET if j in prior(h,c)) for j in active}
    must=set()
    rules=[]
    for j,(h,c) in enumerate(ED):
        if j in touched:
            continue
        choices = prior(h,c)
        if not choices:
            return None
        rules.append(tuple(choices))
        must.update(frozenset.intersection(*(touched[k] for k in choices)))
    allcells=set().union(*touched.values())
    return touched,tuple(rules),must,sorted(allcells-must)


def compute(n,edges,rules,outside,verify):
    hard=[cl for cl in rules for _ in range(2)]
    # Independently count with and without the outside constraint.
    results=[]
    for row in (hard,hard+outside):
        c,a,b,_=solver['count'](n,edges,row,verify)
        if b<0:
            return None
        results.append(b/(1<<n))
    assert results[1]<=results[0]
    return np.array(results)


def event(row,matched,n,m,g,verify):
    e=[(row[0 if h==0 else 6][t],row[1 if h==0 else 8][t]) for h,t in ED]
    mask=sum(1<<j for j,(a,b) in enumerate(e) if a!=b)
    spec=plan(mask,m)
    out=np.zeros(6)
    if spec is None:
        return out
    touched,rule,must,rest=spec
    clauses=[tuple(e[j] for j in cl) for cl in rule]
    outside=G['make_clauses'](row,matched,1,m)
    marks=must.union(c for c in rest if g.randrange(82)==0)
    if verify:
        for clock in must:
            assert any(all((ED[j][0],clock) in RET and 1<=clock-ED[j][1]<=m
                           for j in cl) for cl in rule)
        for j,cells in touched.items():
            h,t=ED[j]
            assert cells==set(i for i in range(t+1,t+m+1) if (h,i) in RET)
    def score(paid):
        eq=[e[j] for j,v in touched.items() if not v<=paid]
        return compute(n,eq,clauses,outside,verify)
    prob=82.**-len(must)
    with_marks=score(marks)
    zero=np.zeros(2) if must else score(set()) if marks else with_marks
    if with_marks is None:
        out[4]=prob
    else:
        out[:2]=with_marks*prob
    if zero is None:
        out[5]=1
    else:
        out[2:4]=zero
    return out


def tiny():
    """Compare direct assignments to the exact sum over mark configurations."""
    g=rng('mark','tiny')
    checks=0
    for _ in range(100):
        n=g.randint(2,7)
        k=g.randint(1,5)
        rows=[tuple(g.sample(range(n),2)) for j in range(k)]
        clocks=[set(i for i in range(4) if g.randrange(2)) for j in rows]
        choices=[g.sample(range(k),g.randint(1,k)) for _ in range(g.randrange(4))]
        hard=[tuple(rows[j] for j in cl) for cl in choices]
        out=[tuple(g.sample(range(n),2) for _ in range(g.randrange(4))) for z in range(g.randrange(7))]
        must=set()
        for cl in choices:
            must.update(set.intersection(*(clocks[j] for j in cl)))
        direct=np.zeros(2)
        for bits in itertools.product((0,1),repeat=n):
            if G['hits_for'](hard,bits):
                continue
            affected=set().union(*(c for (i,j),c in zip(rows,clocks) if bits[i]!=bits[j]))
            assert must<=affected
            direct += np.array([1,G['hits_for'](out,bits)<=1])*82**(4-len(affected))
        exact=np.zeros(2)
        for z in range(16):
            seen={i for i in range(4) if z>>i&1}
            if must<=seen:
                eq=[row for row,c in zip(rows,clocks) if not c<=seen]
                v=compute(n,eq,hard,out,True)
                exact+=v*(1<<n)*81**(4-len(seen))
        assert np.array_equal(exact,direct)
        checks+=1
    return checks


def run(lang,n,pilot):
    t=perf_counter()
    toys=tiny()
    s=Source(lang,'word')
    key=('marked','pilot' if pilot else 'study',lang)
    gen=rng(*key,'texts')
    gs=[rng(*key,m,'marks') for m in (2,3)]
    result=np.empty((n,2,6))
    start=perf_counter()
    for lo in range(0,n,250):
        x=s.draws(gen,min(n-lo,250))
        eq=B.C['equal'](x)
        hits=eq[:,B.NEXT]&eq[:,B.NEXT+1]
        for j,row in enumerate(x.tolist(),lo):
            indices=B.NEXT[hits[j-lo]]
            for h,g in enumerate(gs):
                result[j,h]=event(row,indices,len(s.alpha),2+h,g,j<100)
        if (lo+len(x))%50000==0:
            print(lang,lo+len(x),round(perf_counter()-start,1),flush=True)
    elapsed=perf_counter()-start
    print(lang,n,round(elapsed,3),flush=True)
    data=dict(tiny=toys,n=n,draw_seconds=elapsed,seconds=perf_counter()-t,retries=s.stats)
    if not pilot:
        ref=json.loads((OUT/('joint_word_'+lang+'.json')).read_text())
        r=ref['events'].index('glyph')
        data['columns']=['ranks','ranks_F','no_mark','no_mark_F','cap','no_mark_cap']
        for j in range(2):
            comp=ref['depths'][str(j+2)]
            d,se=comp['joint'][r],comp['joint_se'][r]
            z=result[:,j]
            b=z.reshape(20,-1,z.shape[-1]).mean(1)
            mean=b.mean(0)
            err=b.std(0,ddof=1)/np.sqrt(20)
            eff=z.sum(0)**2/np.maximum((z*z).sum(0),1e-200)
            data[j+2]=dict(mean=mean,se=err,effective=eff,positive=(z>0).sum(0),
                           ratio=mean[1]/d,ratio_se=np.hypot(err[1],mean[1]*se/d)/d,
                           batches=b)
    B.dump(('pilot_marked_' if pilot else 'marked_')+lang,data)


if __name__=='__main__':
    pilot=sys.argv[2]=='pilot'
    run(sys.argv[1],1000 if pilot else int(sys.argv[2]),pilot)
