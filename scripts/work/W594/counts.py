"""Upper certificate on coincident stream length using movements on directed paths."""
from collections import defaultdict, Counter
from itertools import permutations
from draws import *

def paths(d,m):
    assert len(set(d.values()))==len(d)
    desc=[]
    seen=set()
    for x in range(m):
        if x not in d.values():
            row=[x]
            while row[-1] in d:
                row.append(d[row[-1]])
            seen.update(row)
            desc.append((row,True))
    for x in range(m):
        if x not in seen:
            row=[x]
            while d[row[-1]]!=x: row.append(d[row[-1]])
            seen.update(row)
            desc.append((row,False))
    return desc


def bound(f,g,m):
    comps=paths(f,m)+paths(g,m)
    infinity=100000
    u=[infinity]*m
    for _ in range(m+1):
        changed=False
        for row,linear in comps:
            if linear:
                for i,x in enumerate(row):
                    cost=len(row)-1-i+sum(u[y] for y in row if y!=x)
                    if cost<u[x]:
                        u[x]=cost
                        changed=True
        if not changed: break
    # Weighted independence check on trees, using per-component roots.
    where=defaultdict(list)
    for k,(row,_) in enumerate(comps):
        for x in row: where[x].append(k)
    total=0
    rem=set(range(len(comps)))
    while rem:
        todo=[min(rem)]
        rem.remove(todo[0])
        labels=set()
        for v in todo:
            for x in comps[v][0]:
                labels.add(x)
                for k in where[x]:
                    if k in rem:
                        rem.remove(k)
                        todo.append(k)
        if len(labels)!=len(todo)-1:
            total=infinity
            break
        best=infinity
        for root in todo:
            depth={root:0}
            order=[root]
            charges=Counter()
            score=0
            valid=True
            for v in order:
                row,linear=comps[v]
                if not linear and v!=root:
                    valid=False
                    break
                for i,x in enumerate(row):
                    a,b=where[x]
                    w=a+b-v
                    if w not in depth:
                        depth[w]=depth[v]+1
                        order.append(w)
                        charges[x]-=depth[v]
                    else:
                        charges[x]+=depth[v]
                        score+=depth[v]*(len(row)-1-i)
            if valid:
                assert all(charges[x]==1 for x in labels)
                best=min(best,score)
        total+=best
    return min(sum(u),infinity),min(total,infinity)


def brute(f,g,m):
    ident=bytes(range(m))
    memo={}
    def visit(a,b):
        if (a,b) in memo: return memo[a,b]
        memo[a,b]=100000
        best=0
        for x in f:
            y=b.index(a[x])
            if y not in g: continue
            p,q=bytearray(a),bytearray(b)
            p[x],p[f[x]]=p[f[x]],p[x]
            q[y],q[g[y]]=q[g[y]],q[y]
            best=max(best,1+visit(bytes(p),bytes(q)))
        memo[a,b]=min(best,100000)
        return memo[a,b]
    return visit(ident,ident)


def main():
    tiny=finite=0
    for n,r in [(3,2),(4,2),(5,2)]:
        maps=[dict(enumerate(t)) for t in permutations(range(n),r)]
        for f in maps:
            for g in maps:
                a,b=bound(f,g,n)
                v=brute(f,g,n)
                assert a>=v and b>=v
                tiny+=1
                finite+=a<100000
    results=[]
    for i,j,n,*_,d in read(OUT/'loops.json')['rows']:
        if d: continue
        f,g=[{x:(a*x+b)%82 for x in range(n)} for a,b in (running.PAIRS[i],running.PAIRS[j])]
        a,b=bound(f,g,82)
        results.append([i,j,n,a,b])
    print(tiny,finite,Counter((n,a<135,b<135,a==100000) for i,j,n,a,b in results))
    print(sorted(set(r[-2] for r in results)))
    write(OUT/'counts.json',dict(tiny=tiny,finite=finite,rows=results))

if __name__=='__main__':
    main()
