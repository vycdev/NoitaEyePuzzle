"""Contradiction covers for sign erasures, no recovery of replacements."""
from functools import lru_cache
from linked import *

@lru_cache(None)
def cover(edges):
    if not edges: return ()
    a,b=edges[0]
    return min(((x,)+cover(tuple(e for e in edges if x not in e)) for x in (a,b)),key=len)

def max_agreement(w,g):
    # A largest subset whose two induced partitions coincide is a largest
    # clique of the graph of pairwise agreements. Use greedy coloring bounds.
    size=len(g)
    adj=[set() for _ in g]
    for i,j in combinations(range(size),2):
        if (w[i]==w[j])==(g[i]==g[j]):
            adj[i].add(j)
            adj[j].add(i)
    best=0
    def expand(todo,n):
        nonlocal best
        best=max(n,best)
        ordered=[]
        remain=todo.copy()
        color=0
        while remain:
            color+=1
            rest=remain.copy()
            while rest:
                i=min(rest)
                ordered.append((i,color))
                remain.remove(i)
                rest.remove(i)
                rest-=adj[i]
        for i,k in reversed(ordered):
            if k+n<=best: break
            expand(todo&adj[i],n+1)
            todo.remove(i)
    expand(set(range(size)),0)
    return best

def check(w,g):
    bad=tuple(sorted(matrix(w)^matrix(g)))
    sol=cover(bad)
    assert len(g)-max_agreement(w,g)==len(sol)
    def agrees(omit):
        return partition([z for i,z in enumerate(w) if i not in omit])==partition(
            [z for i,z in enumerate(g) if i not in omit])
    assert agrees(sol)
    singles=[i for i in range(len(g)) if agrees((i,))]
    assert bool(singles)==(len(sol)<=1)
    return list(sol)

def main():
    tic=time.monotonic()
    b,c,h=load()
    rows=json.loads((OUT/'rows.json').read_text())
    out=[]
    best={p:100 for p in corpus.NAMES}
    for r in rows:
        a,x,y=r['a'],r['x'],r['y']
        w=tags(a,T,r['reset'])
        v=b[corpus.NAMES.index(r['panel'])]
        g=v[x:x+len(a)]+v[y:y+len(T)]
        true=list(partition(w))
        true[0]=true[1]
        assert len(check(w,true))==1
        true[2]=true[3]
        assert len(check(w,true))==2
        sol=check(w,g)
        out.append(sol)
        best[r['panel']]=min(best[r['panel']],len(sol))
    report=dict(minimum=best,least_two=sum(sorted(best.values())[:2]),
                sizes=Counter(map(len,out)),seconds=time.monotonic()-tic)
    print(report)
    (OUT/'damage.json').write_text(json.dumps({**report,'covers':out})+'\n')

if __name__=='__main__': main()
