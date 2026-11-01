"""Primary: SCCs and longest paths. No secondary/final-consumer imports."""
from collections import deque
from common import M

def grammar(s):
    a=s['a']; gi=s['gi']
    if isinstance(gi,int):
        ds=[]; x=gi
        for _ in range(4): ds.append(x%3-1); x//=3
        return [ds[:2],ds[2:]]
    if gi=='U': return [[0]*a]
    if gi=='ALT': return [[1]+[-1]*(a-1),[-1,0]+[-1]*(a-2)]
    return [[1]+[0]*(a-1),[-1]+[0]*(a-1)]
def output(s,p,a):
    M.add('labels')
    return (p+1+a)%s['n'] if s['law']=='CY' else a+(a>=p)
def reach(adj,start):
    seen={start}; todo=[start]
    for v in todo:
        for a,w in adj[v]:
            M.add('graph_ops')
            if w not in seen: seen.add(w); todo.append(w)
    return seen

def scc(adj,vertices):
    # Iterative Kosaraju, preserving singleton self-loops.
    seen=set(); order=[]
    for root in sorted(vertices):
        if root in seen: continue
        seen.add(root); stack=[(root,0)]
        while stack:
            v,i=stack[-1]
            if i<len(adj[v]):
                stack[-1]=(v,i+1); w=adj[v][i][1]; M.add('graph_ops')
                if w in vertices and w not in seen: seen.add(w); stack.append((w,0))
            else: order.append(v); stack.pop()
    rev=[[] for _ in adj]
    for v in vertices:
        for _,w in adj[v]:
            if w in vertices: rev[w].append(v)
    comps=[]; seen=set()
    for root in reversed(order):
        if root in seen: continue
        co=[]; todo=[root]; seen.add(root)
        for v in todo:
            co.append(v)
            for w in rev[v]:
                M.add('graph_ops')
                if w not in seen: seen.add(w); todo.append(w)
        comps.append(co)
    return comps

def lasso(adj,start,allowed):
    path=[]; seen={}; v=start
    while v not in seen:
        seen[v]=len(path); a,w=next((a,w) for a,w in adj[v] if w in allowed)
        path.append(a); v=w
    i=seen[v]; return path[:i],path[i:]

def construct(s,fault=''):
    n=s['n']; gram=grammar(s)
    if fault=='drop0': gram=[[(-1 if a==0 else w) for a,w in enumerate(row)] for row in gram]
    if fault=='drop_self': gram=[[(-1 if w==q else w) for w in row] for q,row in enumerate(gram)]
    m=len(gram); size=n*m; edges=[]
    for p in range(n):
        for q,row in enumerate(gram):
            for a,t in enumerate(row):
                if t<0: continue
                y=output(s,p,a)
                if fault=='shift_output': y=(y+1)%n
                edges.append([p*m+q,a,y,y*m+t]); M.add('transitions')
    M.add('query_rows')
    return observe(s,gram,edges)

def observe(s,gram,edges):
    n=s['n']; m=len(gram); size=n*m
    gadj=[[(a,w) for a,w in enumerate(row) if w>=0] for row in gram]
    gcomps=scc(gadj,set(range(m)))
    cyc=set(v for co in gcomps if len(co)>1 or any(w==co[0] for _,w in gadj[co[0]]) for v in co)
    live=set(q for q in range(m) if reach(gadj,q)&cyc)
    adj=[[] for _ in range(size)]; avoid=[[] for _ in range(size)]
    for u,a,y,v in edges:
        adj[u].append((a,v))
        if u%m in live and v%m in live and y!=s['z']: avoid[u].append((a,v))
    start=s['p']*m+s['q']; reset_reachable=start in reach(adj,0)
    finite_tag='NO_NONEMPTY' if not gadj[s['q']] else ('NONEMPTY_FINITE_ONLY' if s['q'] not in live else 'INFINITE')
    r=dict(spec=s,grammar=gram,edges=edges,live=sorted(live),finite_tag=finite_tag,reset_reachable=reset_reachable,status='EMPTY_INFINITE',bound=None,reachable=[],ranks=[],winning=[],witness={})
    if s['q'] not in live: return r
    R=reach(avoid,start); r['reachable']=sorted(R)
    comps=scc(avoid,R)
    cyclic=set(v for co in comps if len(co)>1 or any(w==co[0] for _,w in avoid[co[0]]) for v in co)
    if cyclic:
        rev=[[] for _ in adj]
        for v in R:
            for a,w in avoid[v]: rev[w].append((a,v))
        W=set(cyclic); todo=list(sorted(W))
        for v in todo:
            for _,w in rev[v]:
                M.add('graph_ops')
                if w not in W: W.add(w); todo.append(w)
        pre,cycle=lasso(avoid,start,W)
        r.update(status='AVOID',winning=sorted(W),witness=dict(prefix=pre,cycle=cycle))
        return r
    # SCC-free reachable graph: a topological dynamic program.
    indeg={v:0 for v in R}
    for v in R:
        for _,w in avoid[v]: indeg[w]+=1
    todo=deque(sorted(v for v in R if indeg[v]==0)); order=[]
    while todo:
        v=todo.popleft(); order.append(v)
        for _,w in avoid[v]:
            indeg[w]-=1; M.add('graph_ops')
            if indeg[w]==0: todo.append(w)
    rank={}
    for v in reversed(order): rank[v]=max([1+rank[w] for _,w in avoid[v]] or [0])
    path=[]; v=start
    while rank[v]:
        a,w=next((a,w) for a,w in avoid[v] if rank[w]==rank[v]-1); path.append(a); v=w
    a,y,w=next((a,y,w) for u,a,y,w in edges if u==v and w%m in live and y==s['z'])
    liveadj=[[(a,w) for a,w in row if w%m in live] for row in adj]
    pre,cy=lasso(liveadj,w,set(i for i in range(size) if i%m in live))
    r.update(status='FORCED',bound=rank[start]+1,ranks=[[v,rank[v]] for v in sorted(rank)],witness=dict(avoid=path,hit=a,tailprefix=pre,tailcycle=cy))
    return r
