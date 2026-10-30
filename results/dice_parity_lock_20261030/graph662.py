"""Within-body graph, exact OCT optimization, and checkable certificates."""
from common662 import *
from collections import deque
from itertools import combinations
from ortools.sat.python import cp_model
import math,random

def graph(bodies,cross=False):
    edges=set();refs={};vertices=set();seen={}
    for b,s in enumerate(bodies):
        for t,v in enumerate(s):vertices.add(v);seen.setdefault(v,set()).add(t%2)
        for t,(u,v) in enumerate(zip(s,s[1:])):
            e=tuple(sorted((u,v)));edges.add(e);refs.setdefault(e,(b,t))
    if cross:
        for b in range(len(bodies)-1):
            if bodies[b] and bodies[b+1]:edges.add(tuple(sorted((bodies[b][-1],bodies[b+1][0]))))
    return sorted(vertices),sorted(edges),refs,sum(len(s)==2 for s in seen.values())

def colouring(vertices,edges,deleted=()):
    removed=set(deleted);adj={v:[] for v in vertices if v not in removed}
    for a,b in edges:
        if a in adj and b in adj:adj[a].append(b);adj[b].append(a)
    colors={}
    for root in adj:
        if root in colors:continue
        colors[root]=0;todo=[root]
        while todo:
            a=todo.pop()
            for b in adj[a]:
                if b in colors:
                    if colors[a]==colors[b]:return None
                else:colors[b]=1-colors[a];todo.append(b)
    return colors

def odd_cycle(vertices,edges):
    """Find the shortest BFS conflict cycle, keeping its distinct vertices."""
    adj={v:set() for v in vertices}
    for a,b in edges:adj[a].add(b);adj[b].add(a)
    best=None
    for root in vertices:
        par={root:None};depth={root:0};q=deque([root])
        while q:
            u=q.popleft()
            for v in sorted(adj[u]):
                if v not in par:par[v]=u;depth[v]=depth[u]+1;q.append(v)
                elif depth[u]%2==depth[v]%2:
                    pu=[];x=u
                    while x is not None:pu.append(x);x=par[x]
                    pv=[];x=v
                    while x not in pu:pv.append(x);x=par[x]
                    cyc=pu[:pu.index(x)+1]+pv[::-1]
                    if best is None or len(cyc)<len(best):best=cyc
                    if len(best)==1:return best
        if best is not None and len(best)==3:return best
    return best

def packing(vertices,edges):
    remaining=set(vertices);cycles=[]
    while True:
        es=[e for e in edges if e[0] in remaining and e[1] in remaining]
        c=odd_cycle(sorted(remaining),es)
        if c is None:break
        cycles.append(c);remaining.difference_update(c)
    return cycles

def solve(vertices,edges,cap=5.0,seed=662000000):
    cycles=packing(vertices,edges);m=cp_model.CpModel()
    d={v:m.new_bool_var('d'+str(v)) for v in vertices};c={v:m.new_bool_var('c'+str(v)) for v in vertices}
    for u,v in edges:
        m.add_bool_or([d[u],d[v],c[u],c[v]])
        m.add_bool_or([d[u],d[v],~c[u],~c[v]])
    # All triangles give useful redundant hitting-set cuts.
    adj={v:set() for v in vertices}
    for u,v in edges:adj[u].add(v);adj[v].add(u)
    for u in vertices:
        for v in sorted(x for x in adj[u] if x>u):
            for w in adj[u]&adj[v]:
                if w>v:m.add(d[u]+d[v]+d[w]>=1)
    for cyc in cycles:m.add(sum(d[v] for v in cyc)>=1)
    # Greedy feasible upper bound, followed by inclusion-minimal repair.
    delete=[];active=set(vertices)
    while True:
        cy=odd_cycle(sorted(active),[e for e in edges if e[0] in active and e[1] in active])
        if cy is None:break
        v=max(cy,key=lambda a:(len(adj[a]&active),-a));delete.append(v);active.remove(v)
    for v in delete[:]:
        candidate=[x for x in delete if x!=v]
        if colouring(vertices,edges,candidate) is not None:delete=candidate
    co=colouring(vertices,edges,delete)
    for v in vertices:m.add_hint(d[v],int(v in delete));m.add_hint(c[v],co.get(v,0))
    m.add(sum(d.values())>=len(cycles));m.add(sum(d.values())<=len(delete));m.minimize(sum(d.values()))
    s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=cap;s.parameters.random_seed=seed%2147483647
    t=time.monotonic();status=s.solve(m);elapsed=time.monotonic()-t
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):delete=[v for v in vertices if s.value(d[v])]
    colors=colouring(vertices,edges,delete);assert colors is not None
    lb=max(len(cycles),int(math.ceil(s.best_objective_bound-1e-6)))
    ub=len(delete)
    return dict(lower=lb,upper=ub,exact=lb==ub,status=s.status_name(status),seconds=elapsed,deleted=delete,colouring=colors,packing=cycles,packing_lower=len(cycles))

def measure(bodies,cap=5.0):
    vs,es,refs,u=graph(bodies);out=solve(vs,es,cap)
    out.update(U=u,vertices=len(vs),edges=len(es),packing_references=[[[*refs[tuple(sorted((c[i],c[(i+1)%len(c)])))]] for i in range(len(c))] for c in out['packing']])
    return out
