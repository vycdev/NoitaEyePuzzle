"""Reconcile W799's original marks and staggered spans on the same clock."""
from collections import defaultdict, Counter
from itertools import combinations, product
from data815 import L, model, base, CELLS, packet, physical, select
from census import focus_cases
from search import cap
from run import Timer, save, offset
from charts import complete, connect, permutation_pair
from unrestricted import all_tests
from joint import patterns, joint


def join(a,b,c,d):
    # abc abd acd bcd. Relate choices of d to the three projected pairs.
    def table(face):
        index=defaultdict(set)
        for i,j,z in face:
            index[i,j].add(z)
        return index
    t,u,v=map(table,(b,c,d))
    return {(i,j,k,z) for i,j,k in a for z in t[i,j]&u[i,k]&v[j,k]}


def independent(a,b,c,d):
    # Project onto the common suffix of the last two faces, close at the first two.
    ab=defaultdict(set)
    cd=defaultdict(set)
    for h,i,j in b:
        ab[h,j].add(i)
    for i,j,k in d:
        cd[j,k].add(i)
    return {(i,j,k,z) for i,k,z in c for j in cd[k,z] & ab[i,z] if (i,j,k) in a}


def union_intervals(items):
    spans=defaultdict(list)
    for loc in items:
        for i,(p,c) in enumerate(loc):
            s=c+base.START[i]
            spans[p].append((s,s+base.WIDTH[i]))
    return tuple((min(a for a,b in spans[p]),max(b for a,b in spans[p])) for p in sorted(spans))


def full(ct,core,spans,cuts):
    left=min(s-c for (s,t),(p,c) in zip(spans,core))
    right=max(t-c for (s,t),(p,c) in zip(spans,core))
    events=[]
    neq=[]
    for j in range(left,right):
        same=[]
        diff=None
        for i,((p,c),(s,t)) in enumerate(zip(core,spans)):
            pos=c+j
            if s<=pos<t:
                node=i,int(pos>cuts[i]),ct[p][pos]
                if pos==cuts[i]:
                    assert diff is None
                    diff=node
                else:
                    same.append(node)
        if same:
            events.append(same)
        if diff is not None:
            events.append([diff])
            if same:
                neq.append((same[0],diff))
    comp=connect(events,1)
    assert comp==connect(events,2)
    if any(comp[x]==comp[y] for x,y in neq):
        return False
    ids={v:i for i,v in enumerate(sorted(set(comp.values())))}
    charts=tuple({} for _ in range(8))
    for (r,seg,x),v in comp.items():
        if charts[2*r+seg].setdefault(ids[v],x)!=x:
            return False
    diff=[(ids[comp[x]],ids[comp[y]]) for x,y in neq]
    state=charts,diff,len(ids)
    assert len(ids)<=83
    part=complete(state)
    assert (part is None)==(complete(state,True) is None)
    if part is None:
        return False
    maps=[{part[z]:x for z,x in m.items()} for m in charts]
    assert all(permutation_pair(a,b)[1]<=2 for a,b in zip(maps[::2],maps[1::2]))
    return True


def inspect(ct,core,locs,require_all=True):
    faces=list(combinations(sorted(dict(core)),3))
    pairs=[defaultdict(list) for _ in range(4)]
    for loc in locs:
        ids=tuple(sorted(dict(loc)))
        if ids not in faces:
            continue
        if offset(loc)!=offset([(p,c) for p,c in core if p in ids]):
            continue
        idx=faces.index(ids)
        for cuts in patterns(ct,loc):
            if -1 in cuts:
                assert not require_all
                continue
            marks={p:c+t for (p,c),t in zip(loc,cuts)}
            pairs[idx][tuple(marks[p] for p in ids)].append((loc,cuts))
    assert all(pairs)
    candidates=join(*pairs)
    assert candidates==independent(*pairs)
    chosen=[defaultdict(list) for _ in range(4)]
    # Only marks in the four-way join can contribute after extra tests.
    for k,face in enumerate(pairs):
        for key in {list(combinations(v,3))[k] for v in candidates}:
            for loc,cuts in face[key]:
                if joint(ct,loc,cuts)=='pass':
                    chosen[k][key].append(loc)
    hits=join(*chosen)
    assert hits==independent(*chosen) and hits<=candidates
    unions=Counter()
    passing=set()
    sample=None
    for marks in sorted(hits):
        groups=[face[v] for face,v in zip(chosen,combinations(marks,3))]
        spans={union_intervals(item) for item in product(*groups)}
        unions['spans']+=len(spans)
        for s in spans:
            if full(ct,core,s,marks):
                unions['pass']+=1
                passing.add(marks)
                if sample is None:
                    sample=marks,s
    intersections=[]
    for i,j in combinations(range(4),2):
        ps=sorted(set(faces[i])&set(faces[j]))
        def proj(k):
            return {tuple(v[faces[k].index(p)] for p in ps) for v in pairs[k]}
        intersections.append([i,j,ps,len(proj(i)&proj(j))])
    return dict(faces=faces,patterns=[sum(map(len,x.values())) for x in pairs],
                unique=list(map(len,pairs)),common_pairs=intersections,joined=len(candidates),
                joint=len(hits),unions=unions,full=len(passing),example=sample),passing


def controls():
    verified=0
    for lang,act in CELLS:
        for i in range(6):
            texts,loc,cuts,k,_=packet(lang,act,i,'W815_faces',51)
            tx=texts['absent']
            source=tx[loc[0][0]][loc[0][1]-1:loc[0][1]+50]
            rng=base.stream('W815_faces',lang,act,i,'inside')
            cuts=rng.sample(range(8,43),4)
            for (p,c),t in zip(loc,cuts):
                tx[p][c-1:c+50]=source
                base.change(tx,p,c+t,len(L.TEXT[lang][1]),rng)
            ct=model.encode(tx,k)
            assert physical(tx,k)==ct
            # One staggered order per face. Check true marks directly, then
            # join them mixed with false alternatives from the same tables.
            core=tuple(sorted(loc))
            rel=[]
            truth={p:c+t for (p,c),t in zip(loc,cuts)}
            for face in combinations(core,3):
                mark=tuple(truth[p]-c for p,c in face)
                assert joint(ct,face,mark)=='pass'
                values={tuple(c+t for (p,c),t in zip(face,q)) for q in patterns(ct,face) if -1 not in q}
                assert tuple(truth[p] for p,c in face) in values
                rel.append(values)
            gold=tuple(truth[p] for p,c in core)
            assert join(*rel)==independent(*rel) and gold in join(*rel)
            assert full(ct,core,union_intervals(combinations(core,3)),gold)
            verified+=1
    return verified


def run():
    t=Timer()
    checks=controls()
    print(checks,t.end(),flush=True)
    data={}
    for name,ct,tx,info in focus_cases():
        core=next(iter(select(ct)[0]))
        strong=all_tests(ct,True)[1]
        result,_=inspect(ct,core,strong)
        assert sum(result['patterns'])==sum(sum(x) for x in strong.values())
        print(name,result,t.end(),flush=True)
        data[name]=result
        save('faces',dict(cases=data,controls=checks,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
