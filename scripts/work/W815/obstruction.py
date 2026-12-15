"""Nonbranching consequences of required closures on one panel at a time."""
from collections import Counter
import json
from itertools import permutations
from functools import lru_cache
from bound import allowed
from charts import materialize, endpoints, distance, forest
from data815 import L, CORE, OUT, CELLS, packet, model
from search import cap, extract
from run import save, Timer


def rank(a,b):
    f={a[z]:b[z] for z in a.keys()&b.keys()}
    v=distance(f)
    assert v==forest(f)
    return v


def hypothesize(charts,banned,x,y):
    # Direct effects of identifying two latent names. Failure is permanent
    # because later identifications cannot erase a forced physical arrow.
    if (x,y) in banned or (y,x) in banned:
        return
    if any(x in m and y in m for m in charts):
        return
    new=[]
    for m in charts:
        v=m.copy()
        if y in v:
            v[x]=v.pop(y)
        new.append(v)
    if any(rank(a,b)>2 for a,b in zip(new[::2],new[1::2])):
        return
    pairs={(x if i==y else i,x if j==y else j) for i,j in banned}
    return new,pairs


def cardinality(n,edges):
    adj=[[] for _ in range(n)]
    for i,j in edges:
        adj[i].append(j)
    assigned={}
    def augment(i,seen):
        for j in adj[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in assigned or augment(assigned[j],seen):
                assigned[j]=i
                return True
        return False
    return sum(augment(i,set()) for i in range(n))


def cycles(n,edges):
    # Longer cycles expend at least three spare moves; they are impossible.
    opts=[set() for _ in range(n)]
    for k in (1,2,3):
        for v in permutations(range(n),k):
            if min(v)==v[0] and all((v[i-1],v[i]) in edges for i in range(k)):
                opts[v[0]].add(sum(1<<j for j in v))

    @lru_cache(None)
    def most(mask):
        if not mask:
            return 0
        j=(mask&-mask).bit_length()-1
        val=most(mask^(1<<j))
        for sub in opts[j]:
            if sub & mask==sub:
                val=max(val,1+most(mask^sub))
        return val
    return most((1<<n)-1)


def prove(state,criterion):
    charts,ineq,size=state
    banned=set(ineq)
    steps=[]
    while True:
        candidates=[]
        for r,(a,b) in enumerate(zip(charts[::2],charts[1::2])):
            paths=list(endpoints(a,b))
            n=len(paths)
            d=n+rank(a,b)-2
            if d<=0:
                continue
            edges={(i,j) for i,(x,_) in enumerate(paths) for j,(_,y) in enumerate(paths)
                   if hypothesize(charts,banned,x,y)}
            upper=criterion(n,edges)
            if upper<d:
                return True,steps,(r,n,d,sorted(edges),upper)
            for i,j in sorted(edges):
                if criterion(n,edges-{(i,j)})<d:
                    candidates.append((r,paths[i][0],paths[j][1]))
        if not candidates:
            return False,steps,None
        r,x,y=candidates[0]
        charts,banned=hypothesize(charts,banned,x,y)
        steps.append((r,x,y))
        assert len(steps)<size


def run():
    t=Timer()
    positives=[]
    for starts,cuts,_ in json.loads((OUT/'boundary.json').read_text())['cases']['39']['examples']:
        where=list(zip([p for p,c in CORE],starts))
        status,state=materialize(extract(L.EYES,where,39),tuple(cuts))
        assert status==4
        positives.append(state)
    for cell in CELLS:
        for i in range(30):
            texts,loc,cuts,k,_=packet(*cell,i)
            status,state=materialize(extract(model.encode(texts['long'],k),loc,35),cuts)
            assert status==4
            positives.append(state)
    for state in positives:
        for f in (cardinality,cycles):
            assert not prove(state,f)[0]
    stats={f.__name__:Counter() for f in (cardinality,cycles)}
    example={}
    for left in range(13):
        rows=tuple(tuple(L.EYES[p][c-left:c-left+40]) for p,c in CORE)
        for cuts in allowed(rows):
            status,state=materialize(rows,cuts)
            if status!=4:
                continue
            for f in (cardinality,cycles):
                reject,steps,last=prove(state,f)
                tag=f.__name__
                stats[tag]['steps_'+str(len(steps)) if reject else 'unresolved']+=1
                if reject and (tag not in example or len(steps)>len(example[tag]['forced'])):
                    example[tag]=dict(left=left,cuts=cuts,forced=steps,conflict=last)
    assert all(sum(x.values())==1270 for x in stats.values())
    print(stats,example,flush=True)
    save('obstruction',dict(positives=len(positives),counts=stats,example=example,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
