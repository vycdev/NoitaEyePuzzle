"""Minimum dropped comparisons for local consistency, no chart optimization."""
from collections import defaultdict
from functools import lru_cache
from capacity import rng_for
from copycheck import components,geometry,planted
from screen import R,NAMES,OUT,eyes,it,json,time


def conflict(edges):
    # Return one path or closed walk that would violate injectivity or consistency.
    adj=defaultdict(list)
    for i,(a,b,w,_,_) in edges.items():
        adj[a].append((b,w,i))
        adj[b].append((a,-w,i))
    parts=[]
    seen=set()
    best=None
    for root in adj:
        if root in seen:
            continue
        path={root:set()}
        value={root:0}
        at={0:root}
        q=[root]
        comp=set()
        for a in q:
            for b,w,i in adj[a]:
                comp.add(i)
                z=(value[a]+w)%83
                witness=None
                if b in value:
                    if value[b]!=z:
                        witness=path[a]^path[b]^{i}
                else:
                    q.append(b)
                    value[b]=z
                    path[b]=path[a]|{i}
                    if z in at:
                        witness=path[b]^path[at[z]]
                    else:
                        at[z]=b
                if witness and (best is None or len(witness)<len(best)):
                    best=witness
        seen.update(q)
        parts.append(comp)
    return best,parts


def independent(edges):
    # Merge translated sets. Distinct vertices must occupy distinct offsets.
    blocks={}
    for a,b,w,_,_ in edges:
        lhs=blocks.get(a,{a:0})
        rhs=blocks.get(b,{b:0})
        shift=(lhs[a]+w-rhs[b])%83
        if a==b or lhs is rhs:
            if shift:
                return False
            continue
        joined=dict(lhs)
        joined.update({x:(v+shift)%83 for x,v in rhs.items()})
        if len(set(joined.values()))!=len(joined):
            return False
        for x in joined:
            blocks[x]=joined
    return True


def solve(edges,physical):
    moves=defaultdict(set)
    for i,(_,_,_,a,b) in enumerate(edges):
        for x in ([a,b] if physical else [i]):
            moves[x].add(i)
    drops={i:[frozenset(m) for m in moves.values() if i in m] for i in range(len(edges))}
    whole=frozenset(range(len(edges)))

    def check(ids):
        witness,parts=conflict({i:edges[i] for i in sorted(ids)})
        assert independent(edges[i] for i in ids)==(witness is None)
        if witness:
            assert not independent(edges[i] for i in witness)
        return witness,parts

    def options(ids,wit):
        return {m&ids for i in wit for m in drops[i]}

    def pack(ids):
        cert=[]
        while ids:
            w,_=check(ids)
            if not w:
                break
            cert.append(sorted(w))
            ids=ids.difference(*options(ids,w))
        return cert

    states=0
    @lru_cache(None)
    def visit(ids):
        nonlocal states
        states+=1
        if states>500000:
            raise TimeoutError
        w,parts=check(ids)
        if not w:
            return 0
        # A shared physical endpoint also shares a label, hence a component.
        if len(parts)>1:
            return sum(visit(frozenset(p)) for p in parts)
        branches=options(ids,w)
        branches=[m for m in branches if not any(m<k for k in branches)]
        sub=[]
        for m in branches:
            rest=ids-m
            sub.append((len(pack(rest)),rest))
        best=len(ids)
        for lower,rest in sorted(sub,key=lambda x:x[0]):
            if 1+lower<best:
                best=min(best,1+visit(rest))
        return best
    cert=pack(whole)
    try:
        optimum=visit(whole)
        assert optimum>=len(cert)
    except TimeoutError:
        optimum=None
    visit.cache_clear()
    return dict(packing=cert,local=optimum,states=states)


def fixed(edges,d):
    bad=[(a,b) for x,y,w,a,b in edges if (y-x-w*d)%83]
    # The physical comparisons are stars and isolated edges.
    disjoint=[]
    used=set()
    for a,b in bad:
        if a not in used and b not in used:
            used.update([a,b])
            disjoint.append((a,b))
    assert len(disjoint)==len(set(b for a,b in bad))
    return len(bad),len(disjoint)


def build(packet,pairs):
    return [(packet[i][t],packet[j][u],(u-t)//10,(i,t),(j,u)) for (i,t),(j,u) in pairs]


def test(rng,packet,pairs):
    for trial in range(120):
        edges=[]
        labels=[rng.randrange(6) for i in range(7)]
        for _ in range(1+trial%8):
            a,b=rng.sample(range(7),2)
            edges.append((labels[a],labels[b],rng.choice([1,4]),a,b))
        for physical in (False,True):
            universe=list(range(7 if physical else len(edges)))
            def possible(drop):
                return independent(e for i,e in enumerate(edges)
                                   if not (set(e[3:]) if physical else {i}).intersection(drop))
            optimum=next(k for k in range(len(universe)+1)
                         if any(possible(s) for s in it.combinations(universe,k)))
            assert solve(edges,physical)['local']==optimum
    for drift in range(1,83):
        plain=planted(packet,pairs,rng)
        chart=rng.sample(R,83)
        fs=[rng.sample(R,83) for _ in range(10)]
        fake=[[chart[(fs[t%10][x]+t//10*drift)%83] for t,x in enumerate(row)] for row in plain]
        edges=build(fake,pairs)
        assert independent(edges) and conflict(dict(enumerate(edges)))[0] is None


def main():
    start=time.perf_counter()
    packet,_,_=eyes()
    rows=geometry()
    keys=['P04','P05','P08']
    test(rng_for('robust'),packet,sum((rows[k] for k in keys),[]))
    result={}
    for size in [2,3]:
        for group in it.combinations(keys,size):
            name='+'.join(group)
            pairs=sum((rows[k] for k in group),[])
            edges=build(packet,pairs)
            fixedmin=list(map(min,zip(*(fixed(edges,d) for d in R))))
            zero=fixed(edges,0)
            out=dict(edges=edges,canonical=fixedmin,zero=zero)
            for physical in (False,True):
                stat=solve(edges,physical)
                print(name,len(edges),zero,fixedmin,physical,len(stat['packing']),stat['local'],
                      stat['states'],flush=True)
                out['physical' if physical else 'comparisons']=stat
            result[name]=out
    elapsed=time.perf_counter()-start
    print(elapsed)
    (OUT/'robust.json').write_text(json.dumps(dict(results=result,seconds=elapsed))+'\n')

if __name__=='__main__':
    main()
