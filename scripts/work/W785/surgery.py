"""Minimum deletion of distinct atlas pairs needed by the forced-run test."""
from collections import defaultdict, Counter
from itertools import product, combinations
import time

from inputs import A,E,L,NAMES,P,RE,W,conflicts,constraints,expand,runs,save
from closure import forced

EDGES = expand(P)
WINDOWS = {label:expand([span]) for label,*span in A}


def components(edges):
    adj = defaultdict(set)
    for p,a,q,b in edges:
        adj[p,a].add((q,b))
        adj[q,b].add((p,a))
    labels = {}
    for u in adj:
        if u not in labels:
            todo=[u]
            members = set()
            while todo:
                v=todo.pop()
                if v not in members:
                    todo.extend(adj[v])
                    members.add(v)
            for v in members:
                labels[v]=frozenset(members)
    return labels


def linked(labels,e):
    return e[2:] in labels.get(e[:2],())


def obligations():
    # A conflict interval must contain a break. Removing equalities cannot
    # create any new interval that was not already forced in full P.
    signatures=set()
    for k in product(range(1,5),repeat=3):
        ks = k+(1,)
        implied,_ = forced("P",ks)
        needs=[]
        for r in runs(implied):
            p,a,q,b,n = r
            for (i,u,_,_),(j,v,_,_) in conflicts(E,r):
                needs.append(tuple((p,t,q,t+u-i) for t in range(i,j+1)))
        eq,_=constraints("P",ks)
        labels=components(eq)
        relevant = frozenset(labels[e[:2]] for span in needs for e in span)
        assert all(len(set(p for p,a in part))==len(part) for part in relevant)
        active = frozenset(e for e in eq if labels[e[:2]] in relevant)
        assert active <= EDGES
        signatures.add((tuple(needs), relevant, active))
    assert len(signatures)==1
    return signatures.pop()


def minimum(needs,parts,active,required=frozenset()):
    # Dynamic programming over independent components. Each local choice
    # is the exact subset of direct links removed there.
    dp={0:(0,{frozenset()})}
    for block in sorted(parts,key=sorted):
        edges=sorted(e for e in active if e[:2] in block)
        options = [(0,frozenset())]
        for n in range(1,len(edges)+1):
            for deletion in combinations(edges,n):
                if required.intersection(deletion):
                    continue
                keep=components(set(edges)-set(deletion))
                mask=sum(1<<j for j,span in enumerate(needs)
                         if any(e[:2] in block and not linked(keep,e) for e in span))
                if mask:
                    options.append((mask,frozenset(deletion)))
        ndp={}
        for old,(cost,sets) in dp.items():
            for mask,extra in options:
                state=old|mask
                value=cost+len(extra)
                if state not in ndp or value<ndp[state][0]:
                    ndp[state]=(value,set())
                if ndp[state][0]==value:
                    ndp[state][1].update(s|extra for s in sets)
        dp=ndp
    return dp[(1<<len(needs))-1]


def verify_minimum(needs,active,bound,required=frozenset()):
    # Second route: branch on each possible break of the shortest unsatisfied
    # interval. Enumerate the sides of a cut containing one end but not the other.
    # This never needs redundant deletions at a minimum.
    adjacency=defaultdict(set)
    for e in active:
        adjacency[e[:2]].add(e[2:])
        adjacency[e[2:]].add(e[:2])
    cuts={}
    for e in set().union(*needs):
        start,end=e[:2],e[2:]
        comp={start}
        while True:
            bigger=comp.union(*(adjacency[x] for x in comp))
            if comp==bigger:
                break
            comp=bigger
        assert end in comp
        others=sorted(comp-{start,end})
        choices=set()
        for flags in product([0,1],repeat=len(others)):
            side={v for v,flag in zip(others,flags) if flag}|{start}
            cross=frozenset(d for d in active if (d[:2] in side)!=(d[2:] in side))
            if not required.intersection(cross):
                choices.add(cross)
        cuts[e]=choices
    ways=sorted([set().union(*(cuts[e] for e in span)) for span in needs],key=len)
    seen=set()
    solutions=set()
    def visit(removed):
        if removed in seen:
            return
        seen.add(removed)
        for group in ways:
            if not any(choice <= removed for choice in group):
                for choice in group:
                    if len(choice|removed)<=bound:
                        visit(choice|removed)
                return
        solutions.add(removed)
    visit(frozenset())
    return solutions,len(seen)


def endpoints(removed):
    # A row's retained span can always be extended within a connected
    # component of its own remaining cells without hurting any constraint.
    # Choose one such component per row to cover the full remaining union.
    choices={}
    for key,cells in WINDOWS.items():
        choices[key]=[expand([span]) for span in runs(cells-removed)]
    possible=product(*(choices[key] for key in WINDOWS))
    for selection in possible:
        if set().union(*selection)==EDGES-removed:
            return {key:list(runs(seg))[0] for key,seg in zip(WINDOWS,selection)}
    return None


def verify_runs(removed,needs):
    # Independently re-close links in the affected group and compare
    # all equality kernels, including new induced offsets.
    keep=EDGES-removed
    comps=components(e for e in keep if e[0]>=4)
    shifted = {(p,a,q,b) for group in set(comps.values())
               for (p,a),(q,b) in combinations(sorted(group),2) if p!=q and a!=b}
    assert all(not conflicts(E,r) for r in runs(shifted))
    assert not any(linked(comps,e) for e in removed)
    assert all(any(e not in shifted for e in span) for span in needs)


def solve():
    start=time.perf_counter()
    needs,parts,active=obligations()
    cost,cuts=minimum(needs,parts,active)
    print("minimum",cost,len(cuts),flush=True)
    others,visited=verify_minimum(needs,active,cost)
    assert others==cuts
    records=[]
    for cut in sorted(cuts,key=sorted):
        verify_runs(cut,needs)
        end=endpoints(cut)
        records.append(dict(remove=sorted(cut),broken=[name for name,cells in WINDOWS.items() if cells&cut],
                            contains_R=not bool(cut&RE),endpoint=bool(end)))
    # An explicit endpoint representation at the unrestricted bound
    # certifies that adding the endpoint condition cannot raise the minimum.
    endcuts=[r for r in records if r["endpoint"]]
    witness=endpoints({tuple(e) for e in endcuts[0]["remove"]}) if endcuts else None
    if witness:
        assert all(expand([r]) <= WINDOWS[key] for key,r in witness.items())
        assert len(expand(witness.values()))==len(EDGES)-cost
    print("endpoint",len(endcuts),"contains repair",sum(r["contains_R"] for r in records),
          "broken",Counter(len(r["broken"]) for r in records),"visited",visited)
    print(records[:3],records[-1])
    print("seconds",time.perf_counter()-start)
    save("surgery.json",dict(minimum=cost,endpoint_witness=witness,verified=visited,
                             active=len(active),parts=len(parts),constraints=len(needs),cuts=records))


if __name__=="__main__":
    solve()
