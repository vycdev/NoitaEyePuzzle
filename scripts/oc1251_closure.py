"""Exact least equality closure of literal-copy charts and row injectivity.

This is a necessary condition, not a complete finite-deck puzzle solver.
All observed arrows are retained, including inconsistent arrows.
"""
from oc1251_common import *

def closure(ct,ws,base=(),detail=False,implied=True,holes=(),witness_limit=None):
    runs=implied_runs(source_partition(ws,base,holes)) if implied else ws
    index={};nodes=[];links=[];direct=[]
    def node(v):
        if v not in index:index[v]=len(nodes);nodes.append(v)
        return index[v]
    def tie(a,b,label):links.append((node(a),node(b),label))
    for b in range(1,9):
        for g in range(N):tie((0,0,g),(b,0,g),-1)
    for rid,w in enumerate(runs):
        i,s,j,t,n=[w[k]for k in ('i','s','j','t','n')]
        arrows={}
        for k in range(n):arrows.setdefault((ct[i][s+k],ct[j][t+k]),[]).append(k)
        byx=collections.defaultdict(list);byy=collections.defaultdict(list)
        for (x,y),ks in arrows.items():byx[x].append((y,ks));byy[y].append((x,ks))
        if detail:
            for direction,groups in [('forward',byx),('inverse',byy)]:
                for g,choices in groups.items():
                    for (x,ks),(y,ls)in itertools.combinations(choices,2):
                        for k in ks:
                            for ell in ls:
                                lo,hi=sorted((k,ell))
                                direct.append(dict(run=rid,direction=direction,glyph=g,images=[x,y],offsets=[k,ell],
                                    edit_must_meet=dict(left=[i,s+lo,s+hi+1],right=[j,t+lo,t+hi+1])))
        for k in range(n+1):
            for x,y in arrows:tie((i,s+k,x),(j,t+k,y),rid)
    d=DSU(len(nodes))
    for a,b,_ in links:d.union(a,b)
    rows=collections.defaultdict(dict)
    for v,(b,t,g)in enumerate(nodes):rows[b,t].setdefault(d.find(v),[]).append(v)
    conflicts=[]
    for (b,t),groups in rows.items():
        for vs in groups.values():
            if len(vs)>1:
                if not detail:return dict(survives=False)
                conflicts.append(dict(row=[b,t],glyphs=sorted(nodes[v][2]for v in vs),nodes=vs))
    out=dict(survives=not conflicts)
    if not detail:return out
    adj=collections.defaultdict(list)
    for a,b,r in links:adj[a].append((b,r));adj[b].append((a,r))
    def path(a,b):
        q=collections.deque([a]);prev={a:None}
        while q and b not in prev:
            v=q.popleft()
            for u,r in adj[v]:
                if u not in prev:prev[u]=(v,r);q.append(u)
        steps=[];v=b
        while v!=a:
            u,r=prev[v];steps.append(dict(left=nodes[u],right=nodes[v],run=r));v=u
        return steps[::-1]
    # One shortest certificate per colliding row/component, not an asserted
    # independent number of edits or statistical tests.
    for k,c in enumerate(conflicts):
        vs=c.pop('nodes')
        if witness_limit is None or k<witness_limit:c['witness']=path(vs[0],vs[1])
    out.update(runs=runs,direct_conflicts=direct,row_conflicts=conflicts,
               chart_nodes=len(nodes),equalities=len(links))
    return out
