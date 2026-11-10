"""Exact deletion sensitivity of the observed arrow-orbit constraint.

Deletes observed ciphertext cells, not hidden letters: a changed hidden letter
can alter many later observations. This is robustness to incomplete evidence,
not a model of a two-letter plaintext repair.
"""
from ef1247_measure import *

def union_component(edges):
    d=DSU(N)
    for x,y in edges:d.union(x,y)
    c=collections.Counter(d.find(x) for x in range(N))
    return max(c.values())

def deletion_profile(ct,windows,policy):
    maps,meta=extract(ct,windows,policy)
    # Union arrow persists if ANY one of its observed cell-pair witnesses
    # survives. Thus one physical deletion can remove several overlapping uses.
    witnesses=collections.defaultdict(set)
    for w in maps:
        for k in w['positions']:
            a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
            x,y=ct[a[0]][a[1]],ct[b[0]][b[1]]
            if x!=y:witnesses[(min(x,y),max(x,y))].add(tuple(sorted([a,b])))
    cells=sorted({c for supports in witnesses.values() for pair in supports for c in pair})
    # A pair of removed cells can matter only through the set of completely
    # removed edges; memoize graph evaluation, not the evidence deletion itself.
    edges=sorted(witnesses);cache={};evaluated=0;rows=[]
    for k in (0,1,2):
        best=N;example=None;edge_counts=collections.Counter();states=collections.Counter()
        for deleted in itertools.combinations(cells,k):
            ds=set(deleted)
            removed=tuple(i for i,e in enumerate(edges) if all(ds.intersection(pair) for pair in witnesses[e]))
            if removed not in cache:
                bad=set(removed);cache[removed]=union_component([e for i,e in enumerate(edges) if i not in bad])
            size=cache[removed];states[size]+=1;edge_counts[len(removed)]+=1;evaluated+=1
            if size<best:best=size;example=deleted
        rows.append(dict(deleted_cells=k,minimum_largest_component=best,example=example,all_choices=sum(states.values()),largest_component_histogram=dict(states),removed_union_edge_histogram=dict(edge_counts),maximum_letter_support_lower=1+math.ceil((best-1)/27) if best>1 else 0))
    return dict(policy=policy,maps=[w['id'] for w in maps],candidate_cells=len(cells),union_edges=len(edges),evidence_deletions_evaluated=evaluated,distinct_graphs=len(cache),profiles=rows)

def run():
    checkpoint('continuation_delete_before')
    ct=eye();out={}
    for sel,windows in geometry().items():
        out[sel]={}
        for policy in ('core1071','shortcore','dropconflict','release1231'):
            out[sel][policy]=deletion_profile(ct,windows,policy)
            print(sel,policy,[(r['deleted_cells'],r['minimum_largest_component']) for r in out[sel][policy]['profiles']],flush=True)
    dump('CELL_DELETION_SENSITIVITY',dict(scope='Exact exhaustive removal of 0,1,2 observed physical ciphertext cells in fixed retained core evidence; no re-selection after removal. Not a two-hidden-letter source edit model.',results=out))
    checkpoint('continuation_delete_complete')

if __name__=='__main__':run()
