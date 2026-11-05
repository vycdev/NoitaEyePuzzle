"""Exact failed-literal closure of transported same-block pair relations.
A block equivalence is transitive. Assuming one pair class true forces all its
transported edges true; each connected component forces its complete clique.
If that propagation joins >b labels, the assumed class is impossible.
"""
from rt1065_common import *
def horn(maps,b=3):
    forced={v for f in maps for a,c in f.items() if a!=c for v in [a,c]}
    if len(forced)>81:return dict(status='UNSAT',reason='forced active size')
    all_results=[]
    for inactive in itertools.combinations(sorted(set(range(83))-forced),2):
        active=sorted(set(range(83))-set(inactive));pairs=list(itertools.combinations(active,2));index={p:i for i,p in enumerate(pairs)};uf=list(range(len(pairs)))
        def find(i):
            while uf[i]!=i:uf[i]=uf[uf[i]];i=uf[i]
            return i
        def pair(a,c):return index[(min(a,c),max(a,c))]
        for f in maps:
            for a,c in itertools.combinations(sorted(set(f)&set(active)),2):uf[find(pair(a,c))]=find(pair(f[a],f[c]))
        edges=collections.defaultdict(list)
        for p,i in index.items():edges[find(i)].append(p)
        eq={p:find(i) for p,i in index.items()};bad=set();certificates=[]
        for v in sorted(edges,key=lambda v:-len(edges[v])):
            parents={a:a for a in active};members={a:{a} for a in active};queue=[v];seen={v};failure=None
            def rt(a):
                while parents[a]!=a:parents[a]=parents[parents[a]];a=parents[a]
                return a
            for c in queue:
                if c in bad:failure=dict(implied_false_class=c);break
                for a,d in edges[c]:
                    x,y=rt(a),rt(d)
                    if x==y:continue
                    joined=members[x]|members[y]
                    if len(joined)>b:failure=dict(oversized_component=sorted(joined));break
                    parents[y]=x;members[x]=joined
                    for s,t in itertools.combinations(sorted(joined),2):
                        k=eq[(s,t)]
                        if k not in seen:seen.add(k);queue.append(k)
                if failure:break
            if failure:bad.add(v);certificates.append(dict(assumed_class=v,forced_classes=queue,**failure))
        capacity={a:sum(eq[(min(a,c),max(a,c))] not in bad for c in active if a!=c) for a in active}
        uncovered=[a for a,n in capacity.items() if n<b-1]
        res=dict(status='UNSAT' if uncovered else 'UNKNOWN',inactive=list(inactive),pair_classes=len(edges),false_classes=len(bad),uncovered=uncovered,capacities=capacity,certificates=certificates,transport_classes={str(v):e for v,e in edges.items()})
        all_results.append(res)
    return dict(status='UNSAT' if all(r['status']=='UNSAT' for r in all_results) else 'UNKNOWN',choices=all_results)
if __name__=='__main__':
    from rt1065_screen import getmaps
    clock('horn_followup_start');hits=read(R/'MAPS1065.json');rows=[]
    for removed in [[],[0],[10],[17],[0,10],[0,17],[10,17]]:
        t=time.monotonic();r=horn(getmaps([h for k,h in enumerate(hits) if k not in removed]));p=G/('horn_'+('_'.join(map(str,removed)) or 'full')+'.json');write(p,r)
        rows.append(dict(removed=removed,status=r['status'],seconds=time.monotonic()-t,receipt=pin(p)));print(removed,r['status'],rows[-1]['seconds'],flush=True)
    write(R/'HORN_FOLLOWUP1065.json',dict(rows=rows));clock('horn_followup_checkpoint')
