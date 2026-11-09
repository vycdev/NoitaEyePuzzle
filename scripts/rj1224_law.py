"""Exact fixed-copy, segment-conjugacy and arbitrary closure laws for TC."""
from rj1224_models import *
from collections import deque
def extract(ct,clauses):
    out=[]
    for c in clauses:
        left=ct[c['i']][c['start']:c['start']+c['length']];right=ct[c['j']][c['other_start']:c['other_start']+c['length']]
        m={};back={}
        for g,h in zip(left,right):
            if (g in m and m[g]!=h) or (h in back and back[h]!=g):raise ValueError('WHOLE_WINDOW_NOT_BIJECTIVE')
            m[g]=h;back[h]=g
        out.append(m)
    return out
def graph(clauses):
    adj=collections.defaultdict(list);edges=[]
    for j,c in enumerate(clauses):
        for t in range(c['length']):
            a=(c['i'],c['start']+t);b=(c['j'],c['other_start']+t)
            adj[a].append((b,j,1));adj[b].append((a,j,-1));edges.append((a,b,j,t))
    for k in adj:adj[k].sort()
    return adj,edges
def path_map(path,maps,n=83):
    result={i:i for i in range(n)}
    for j,sign in path:
        m=maps[j] if sign==1 else {h:g for g,h in maps[j].items()}
        result={g:m[h] for g,h in result.items() if h in m}
    return result
def partial_cycles(m,n=83):
    closed=[];seen=set();indegree=set(m.values());paths=[]
    for v in sorted(set(m)-indegree):
        k=0;j=v
        while j in m:k+=1;seen.add(j);j=m[j]
        paths.append(k+1)
    for v in sorted(m):
        if v in seen:continue
        j=v;k=0
        while j not in seen:seen.add(j);k+=1;j=m[j]
        closed.append(k)
    return dict(supported_edges=len(m),forced_cycles=sorted(closed),open_path_vertices=sorted(paths),isolated_vertices=n-len(set(m)|set(m.values())),excludes_identity=any(g!=h for g,h in m.items()),excludes_single_n_cycle=bool(closed) and (n not in closed),informative=bool(m),exact_cycle_type=sorted(closed) if len(m)==n else None)
def constraints(clauses,maps,n=83):
    """All same-body connected pairs, using a fixed shortest copy-edge path."""
    adj,edges=graph(clauses);segments=[];cycles=[];tree_edges=set();seen=set();parent={};root={}
    for start in sorted(adj):
        if start in seen:continue
        seen.add(start);root[start]=start;parent[start]=None;todo=deque([start])
        while todo:
            u=todo.popleft()
            for v,j,s in adj[u]:
                if v not in seen:seen.add(v);root[v]=start;parent[v]=(u,j,s);tree_edges.add((min(u,v),max(u,v),j));todo.append(v)
    def shortest(u,v):
        q=deque([u]);prev={u:None}
        while q and v not in prev:
            a=q.popleft()
            for b,j,s in adj[a]:
                if b not in prev:prev[b]=(a,j,s);q.append(b)
        if v not in prev:return None
        p=[];b=v
        while prev[b] is not None:a,j,s=prev[b];p.append((j,s));b=a
        return list(reversed(p))
    for u in sorted(adj):
        for v in sorted(adj):
            if u[0]!=v[0] or u[1]>=v[1] or root[u]!=root[v]:continue
            p=shortest(u,v);m=path_map(p,maps,n)
            segments.append(dict(source=u,target=v,length=v[1]-u[1],path=p,partial_map=m,cycle_constraints=partial_cycles(m,n),law='P_path = D_source W_segment D_source^-1'))
    # Fundamental cycles in the multigraph. Use tree paths, not shortest paths,
    # so the number and meaning of the basis are independent of map contents.
    def tree_path(u,v):
        ancestors={u:[]};a=u;p=[]
        while parent[a] is not None:
            b,j,s=parent[a];p=p+[(j,-s)];a=b;ancestors[a]=p
        a=v;rev=[]
        while a not in ancestors:
            b,j,s=parent[a];rev.append((j,s));a=b
        return ancestors[a]+list(reversed(rev))
    done=set()
    for u,v,j,t in edges:
        edge=(min(u,v),max(u,v),j)
        if edge in tree_edges or edge in done:continue
        done.add(edge);p=[(j,1)]+tree_path(v,u);m=path_map(p,maps,n)
        cycles.append(dict(source=u,clause=j,offset=t,path=p,partial_map=m,cycle_constraints=partial_cycles(m,n),violations=[[g,h] for g,h in m.items() if g!=h],law='Composed full maps around a closed state walk equal identity'))
    return dict(segments=segments,cycles=cycles,informative_segments=sum(x['cycle_constraints']['informative'] for x in segments),informative_cycles=sum(x['cycle_constraints']['informative'] for x in cycles),violating_cycles=sum(bool(x['violations']) for x in cycles))
def closure_audit(clauses,maps,lengths=L,n=83):
    """All supported chart equalities, independent of any selected cycle basis."""
    offsets=[0]
    for length in lengths:offsets.append(offsets[-1]+length)
    parent=list(range(offsets[-1]*n));size=[1]*len(parent);edges=[]
    def find(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(x,y):
        x,y=find(x),find(y)
        if x!=y:
            if size[x]<size[y]:x,y=y,x
            parent[y]=x;size[x]+=size[y]
    def node(p,g):return (offsets[p[0]]+p[1])*n+g
    adj,copyedges=graph(clauses)
    for a,b,j,t in copyedges:
        for g,h in sorted(maps[j].items()):
            x=node(a,g);y=node(b,h);join(x,y);edges.append((x,y,j,t))
    def cell(x):
        p,g=divmod(x,n);b=next(b for b in range(len(lengths)) if offsets[b]<=p<offsets[b+1]);return [b,p-offsets[b],g]
    bad=None
    for p in sorted(adj):
        seen={}
        for g in range(n):
            x=node(p,g);r=find(x)
            if r in seen:bad=(seen[r],x);break
            seen[r]=x
        if bad:break
    result=dict(status='UNSAT' if bad else 'SAT_RELAXATION',lifted_equalities=len(edges),source_contract='All frozen windows are equal plaintext under one letter-only right-action deck; arbitrary entrance decks allowed')
    if bad:
        links=collections.defaultdict(list)
        for x,y,j,t in edges:links[x].append((y,j,t));links[y].append((x,j,t))
        todo=deque([bad[0]]);prev={bad[0]:None}
        while todo and bad[1] not in prev:
            x=todo.popleft()
            for y,j,t in links[x]:
                if y not in prev:prev[y]=(x,j,t);todo.append(y)
        walk=[];y=bad[1]
        while prev[y] is not None:
            x,j,t=prev[y];walk.append(dict(source=cell(x),target=cell(y),clause=j,offset=t));y=x
        result['certificate']=dict(distinct_glyphs_in_one_bijective_chart=[cell(x) for x in bad],walk=list(reversed(walk)))
    return result
