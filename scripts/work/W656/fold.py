"""MIS by neighborhood domination, folding, and include/exclude."""
from sparse import triangles, load, cpu, save


def solve(g,deadline):
    calls = [0]
    def delete(g,vertices):
        for v in vertices:
            for u in g.pop(v):
                g[u].remove(v)

    def visit(g):
        calls[0]+=1
        if calls[0]%500==0 and cpu()>deadline:
            raise TimeoutError
        undo = []
        chosen = set()
        while g:
            x = min(g,key=lambda i:len(g[i]))
            if len(g[x])<2:
                chosen.add(x)
                delete(g,{x}|g[x])
            elif len(g[x])==2:
                a,b = sorted(g[x])
                if b in g[a]:
                    chosen.add(x)
                    delete(g,{x,a,b})
                else:
                    nb = (g[a]|g[b])-{x}
                    delete(g,{a,b})
                    g[x] = nb
                    for y in nb:
                        g[y].add(x)
                    undo.append((x,a,b))
            else:
                dominated = next((v for u in g for v in g[u] if len(g[v])>=len(g[u])
                                  and g[u]-{v}<=g[v]),None)
                if dominated is not None:
                    delete(g,{dominated})
                    continue
                x = max(g,key=lambda u:len(g[u]))
                h = {v:adj.copy() for v,adj in g.items()}
                delete(h,{x}|h[x])
                delete(g,{x})
                chosen.update(max(visit(h)|{x},visit(g),key=len))
                break
        for x,a,b in reversed(undo):
            if x in chosen:
                chosen.remove(x)
                chosen.update([a,b])
            else:
                chosen.add(x)
        return chosen
    return visit(g),calls[0]


def compute(t):
    start = cpu()
    arcs = {(x,y) for b in load() for x,y in zip(b[t:],b[t+1:])}
    T = triangles(arcs)
    g = {i:{j for j,b in enumerate(T) if i!=j and set(a)&set(b)} for i,a in enumerate(T)}
    picked,calls = solve(g,start+800)
    rem = arcs-set(a for i in picked for a in T[i])
    assert len(rem)==len(arcs)-3*len(picked)
    print(t,len(picked),calls,cpu()-start,len(rem),sum(not any((a==y and b!=x) or (b==x and a!=y)
                      for a,b in rem) for x,y in rem),flush=True)
    save('fold'+str(t),dict(take=sorted(picked),calls=calls,cpu=cpu()-start))


if __name__=='__main__':
    for t in (0,1):
        compute(t)
