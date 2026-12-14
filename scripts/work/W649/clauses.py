"""Path and cycle certificates for the translation-only relaxation."""
from collections import defaultdict
from functools import lru_cache
from capacity import rng_for
from robust import build,independent,geometry,OUT,eyes,it,json,time


def clauses(edges):
    adj=defaultdict(list)
    for i,(a,b,w,_,_) in enumerate(edges):
        adj[a].append((b,w,i))
        adj[b].append((a,-w,i))
    evidence=set()

    def extend(a,total,root,seen,sums,path):
        for b,w,i in adj[a]:
            if i in path:
                continue
            z=(total+w)%83
            if b in seen or z in sums:
                if (b==root and z!=0) or (b not in seen and z==0):
                    evidence.add(tuple(sorted(path+[i])))
            else:
                extend(b,z,root,seen|{b},sums|{z},path+[i])
    for a in adj:
        extend(a,0,a,{a},{0},[])
    for witness in evidence:
        assert not independent(edges[i] for i in witness)
    return sorted(evidence,key=lambda x:(len(x),x))


def minimal(sets):
    kept=[]
    for s in sorted(set(sets),key=lambda x:(len(x),sorted(x))):
        if not any(t<=s for t in kept):
            kept.append(s)
    return tuple(kept)


def hit(clauses,edges,physical):
    targets=[e[-1] for e in edges]
    sources=[e[-2] for e in edges]
    assert len(set(sources))==len(edges) and set(targets).isdisjoint(sources)
    index=[targets.index(x) if physical else i for i,x in enumerate(targets)]
    groups=minimal(frozenset(index[i] for i in w) for w in clauses)
    stats=[0]

    def packing(state):
        used=set()
        count=0
        for s in state:
            if used.isdisjoint(s):
                count+=1
                used.update(s)
        return count

    @lru_cache(None)
    def cover(state):
        stats[0]+=1
        if stats[0]>2000000:
            raise TimeoutError
        if not state:
            return set()
        where=defaultdict(set)
        for i,s in enumerate(state):
            for x in s:
                where[x].add(i)
        if len(state[0])==1:
            v=next(iter(state[0]))
            return {v}|cover(tuple(s for s in state if v not in s))
        inactive=set()
        for v in where:
            if any(where[v]<where[u] or (where[v]==where[u] and u<v)
                   for u in state[min(where[v])] if u!=v):
                inactive.add(v)
        if inactive:
            return cover(minimal(s-inactive for s in state))
        component={0}
        queue=[0]
        for i in queue:
            for v in state[i]:
                new=where[v]-component
                component.update(new)
                queue.extend(new)
        if len(component)<len(state):
            return (cover(tuple(s for i,s in enumerate(state) if i in component)) |
                    cover(tuple(s for i,s in enumerate(state) if i not in component)))
        chosen=min(state,key=lambda s:(len(s),-sum(len(where[x]) for x in s)))
        best=set(where)
        lb=packing(state)
        for x in sorted(chosen,key=lambda v:(-len(where[v]),v)):
            smaller=tuple(s for s in state if x not in s)
            if 1+packing(smaller)>=len(best):
                continue
            alt=cover(smaller)|{x}
            if len(alt)<len(best):
                best=alt
                if len(best)==lb:
                    break
        return best
    try:
        answer=cover(groups)
        assert all(answer.intersection(s) for s in groups)
        assert independent(e for i,e in enumerate(edges) if index[i] not in answer)
        return [len(groups),packing(groups),stats[0],len(answer),sorted(answer)]
    except TimeoutError:
        return [len(groups),packing(groups),stats[0],None,None]
    finally:
        cover.cache_clear()


def main():
    start=time.perf_counter()
    rng=rng_for('clauses')
    for test in range(120):
        targets=[rng.randrange(6) for i in range(5)]
        edges=[]
        for i in range(1+test%9):
            b=rng.randrange(5)
            edges.append((rng.randrange(6),targets[b],rng.choice([1,4]),i,b+10))
        ws=clauses(edges)
        for physical in [False,True]:
            out=hit(ws,edges,physical)
            n=5 if physical else len(edges)
            def legal(drop):
                return independent(e for i,e in enumerate(edges)
                                   if (e[-1]-10 if physical else i) not in drop)
            assert next(k for k in range(n+1) if any(legal(u) for u in it.combinations(range(n),k)))==out[3]
    rows=geometry()
    packet,_,_=eyes()
    out={}
    for size in [2,3]:
        for group in it.combinations(['P04','P05','P08'],size):
            pairs=sum((rows[k] for k in group),[])
            edges=build(packet,pairs)
            ws=clauses(edges)
            name='+'.join(group)
            out[name]=dict(count=len(ws),comparisons=hit(ws,edges,False),physical=hit(ws,edges,True))
            print(name,out[name],flush=True)
    elapsed=time.perf_counter()-start
    print(elapsed)
    (OUT/'clauses.json').write_text(json.dumps(dict(bounds=out,seconds=elapsed))+'\n')

if __name__=='__main__':
    main()
