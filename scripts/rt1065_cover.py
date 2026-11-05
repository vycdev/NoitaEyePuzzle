"""Exact triple-block screen via candidate blocks and transported pair classes."""
from rt1065_common import *
def cover(maps,seconds=20):
    from ortools.sat.python import cp_model
    started=time.monotonic();forced={v for f in maps for a,c in f.items() if a!=c for v in [a,c]}
    if len(forced)>81:return dict(status='UNSAT',reason='forced active size')
    reports=[]
    for inactive in itertools.combinations(sorted(set(range(83))-forced),2):
        active=sorted(set(range(83))-set(inactive));pairs=list(itertools.combinations(active,2));ix={p:k for k,p in enumerate(pairs)};parent=list(range(len(pairs)))
        def root(i):
            while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
            return i
        def idx(a,c):return ix[(min(a,c),max(a,c))]
        for f in maps:
            for a,c in itertools.combinations(sorted(set(f)&set(active)),2):parent[root(idx(a,c))]=root(idx(f[a],f[c]))
        classes=collections.defaultdict(list)
        for i,p in enumerate(pairs):classes[root(i)].append(p)
        eq={p:root(i) for p,i in ix.items()};bad=set()
        # A selected pair class already requires connected same-block components.
        for v,edges in classes.items():
            p={a:a for a in active}
            def rt(a):
                while p[a]!=a:p[a]=p[p[a]];a=p[a]
                return a
            for a,c in edges:p[rt(a)]=rt(c)
            if max(collections.Counter(rt(a) for a in active).values())>3:bad.add(v)
        candidates=[t for t in itertools.combinations(active,3) if all(eq[(a,c)] not in bad for a,c in itertools.combinations(t,2))]
        rounds=0
        while True:
            rounds+=1;available=collections.Counter(p for t in candidates for p in itertools.combinations(t,2));new={v for v,edges in classes.items() if v not in bad and any(not available[p] for p in edges)}
            if not new:break
            bad|=new;candidates=[t for t in candidates if all(eq[p] not in bad for p in itertools.combinations(t,2))]
        by_vertex=collections.defaultdict(list);by_pair=collections.defaultdict(list)
        for k,t in enumerate(candidates):
            for a in t:by_vertex[a].append(k)
            for p in itertools.combinations(t,2):by_pair[p].append(k)
        if any(not by_vertex[a] for a in active):reports.append(dict(status='UNSAT',inactive=list(inactive),reason='candidate block propagation leaves uncovered vertex',candidates=len(candidates),rounds=rounds,uncovered=[a for a in active if not by_vertex[a]]));continue
        model=cp_model.CpModel();bvar=[model.new_bool_var('b'+str(k)) for k in range(len(candidates))];evar={v:model.new_bool_var('e'+str(v)) for v in classes if v not in bad}
        for a in active:model.add_exactly_one(bvar[k] for k in by_vertex[a])
        for p,ks in by_pair.items():model.add(sum(bvar[k] for k in ks)==evar[eq[p]])
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=1065000099;solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-started))
        status=solver.solve(model);r=dict(status='UNSAT' if status==cp_model.INFEASIBLE else 'SAT' if status in [cp_model.OPTIMAL,cp_model.FEASIBLE] else 'UNKNOWN',inactive=list(inactive),candidates=len(candidates),pair_classes=len(classes),rounds=rounds,seconds=solver.wall_time)
        if r['status']=='SAT':
            blocks=[list(candidates[k]) for k in range(len(candidates)) if solver.value(bvar[k])];label={a:k for k,b in enumerate(blocks) for a in b};assert len(blocks)==27 and len(label)==81
            assert all((label[a]==label[c])==(label[f[a]]==label[f[c]]) for f in maps for a,c in itertools.combinations(sorted(set(f)&set(active)),2));r['blocks']=blocks;return r
        reports.append(r)
        if time.monotonic()-started>=seconds:return dict(status='UNKNOWN',choices=reports)
    return dict(status='UNSAT' if all(r['status']=='UNSAT' for r in reports) else 'UNKNOWN',choices=reports)
if __name__=='__main__':
    from rt1065_screen import getmaps
    clock('cover_followup_start');hits=read(R/'MAPS1065.json');rows=[]
    for removed in [[0],[10],[17],[0,10],[0,17],[10,17]]:
        r=cover(getmaps([h for k,h in enumerate(hits) if k not in removed]),30);rows.append(dict(removed=removed,result=r));print(removed,r['status'],flush=True)
    write(R/'COVER_FOLLOWUP1065.json',dict(rows=rows));clock('cover_followup_checkpoint')
