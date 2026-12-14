"""Gap selector with 2 branches per position. Carry glyphs back to reset slots."""
from collections import defaultdict
import solve

def tables(m,k):
    n=len(m)
    cache={}
    def path(history):
        spaces=tuple(t==k-1 for t in history)
        if spaces not in cache:
            inv=[0]*n
            direct=[]
            for site in range(n):
                y=site
                for flag in reversed(spaces):
                    y=((m[y] if flag else y)+1)%n
                direct.append(y)
                inv[y]=site
            cache[spaces]=direct,inv
        return cache[spaces]
    return path

def edge(graph,t,g,perms):
    f,b=perms
    graph[t].append((g,f))
    graph[g].append((t,b))

def constraints(text,wire,path,k):
    graph=defaultdict(list)
    for r,w in zip(text,wire,strict=True):
        for j,t in enumerate(r): edge(graph,t,k+w[j],path(r[:j]))
    return graph

def propagate(graph,todo,fixed,m,k):
    n=len(m)
    occupied={x for u,x in fixed.items() if u<k}
    taken=set(fixed.values()) if not occupied else {x for u,x in fixed.items() if u>=k}
    while todo:
        t,x=todo.pop()
        if t in fixed:
            if x!=fixed[t]: return
            continue
        if t<k:
            if m[x]==n-1 or any((x+d)%n in occupied for d in (-1,0,1)): return
            occupied.add(x)
        else:
            if x in taken: return
            taken.add(x)
        fixed[t]=x
        todo.extend((v,perm[x]) for v,perm in graph.get(t,()))
    return fixed

def fit(graph,fixed,m,k):
    left=[u for u in graph if u not in fixed]
    if not left:
        return solve.complete(len(m),k,m,{u:x for u,x in fixed.items() if u<k},
                              {u-k:x for u,x in fixed.items() if u>=k})
    root=max(left,key=lambda u:len(graph[u]))
    for x in range(len(m)):
        a=propagate(graph,[(root,x)],fixed.copy(),m,k)
        if a is not None:
            result=fit(graph,a,m,k)
            if result: return result

def extend(graph,d,arc,m,k):
    # Edges added to already fixed components require a fresh boundary check.
    u,v,(f,b)=arc
    edge(graph,u,v,(f,b))
    if u in d: return propagate(graph,[(v,f[d[u]])],d,m,k)
    if v in d: return propagate(graph,[(u,b[d[v]])],d,m,k)
    return d

def solve_panel(text,wire,i,obs,m,k,h):
    path=tables(m,k)
    base=constraints(text,wire,path,k)
    initial=propagate(base,[(k-1,0)],{},m,k)
    out={}
    if initial is None: return out
    for a,short in enumerate(obs):
        for gap in range(h,len(short)+1):
            # All nonspaces induce the same transport. Defer naming the
            # missing reader until every other slot relation is installed.
            for space in (False,True):
                graph=defaultdict(list,{u:r[:] for u,r in base.items()})
                d=initial.copy()
                for j in range(len(short),h-1,-1):
                    if j==gap: continue
                    if j<gap:
                        token=short[j]
                        past=short[:j]
                    else:
                        token=short[j-1]
                        past=short[:gap]+((k-1 if space else 0),)+short[gap:j-1]
                    d=extend(graph,d,(token,k+wire[i][j],path(past)),m,k)
                    if d is None: break
                else:
                    g=k+wire[i][gap]
                    perm=path(short[:gap])
                    for u in ([k-1] if space else range(k-1)):
                        extra=graph.copy()
                        extra[u]=graph.get(u,[])[:]
                        extra[g]=graph.get(g,[])[:]
                        v=extend(extra,d.copy(),(u,g,perm),m,k)
                        if v is not None:
                            w=fit(extra,v,m,k)
                            if w: out[a,gap,u]=w
    return out

def clean(text,wire,m,k):
    graph=constraints(text,wire,tables(m,k),k)
    d=propagate(graph,[(k-1,0)],{},m,k)
    if d is not None: return fit(graph,d,m,k)
