"""Necessary-label fixed point for alphabetic returns to common tables."""
from collections import defaultdict,deque,Counter
from itertools import permutations
import time
from draws import *
from rejoin import check


def components(f,edges,n):
    part=[{i} for i in range(n)]
    for x in edges:
        group=part[x]|part[f[x]]
        for j in group:
            part[j]=group
    return [min(g) for g in part]


def restrict(f,edges,labels,opp,n):
    groups=defaultdict(list)
    for i,c in enumerate(components(f,edges,n)):
        groups[c].append(i)
    possible=set()
    used=set()
    for cells in groups.values():
        actions=[(cells.index(i),cells.index(f[i])) for i in cells if i in edges]
        if not actions:
            continue
        if len(cells)>8:
            possible.update(labels.intersection(cells))
            used.update(edges.intersection(cells))
            continue
        identity=bytes(cells)
        todo=[identity]
        seen={identity}
        rev=defaultdict(list)
        good=set()
        for p in todo:
            if all(opp[a]==opp[b] for a,b in zip(p,cells)):
                good.add(p)
            t=bytearray(p)
            for x,y in actions:
                if p[x] not in labels:
                    continue
                t[x],t[y]=t[y],t[x]
                q=bytes(t)
                t[x],t[y]=t[y],t[x]
                rev[q].append((p,cells[x],p[x]))
                if q not in seen:
                    todo.append(q)
                    seen.add(q)
        queue=list(good)
        for q in queue:
            for p,x,z in rev[q]:
                possible.add(z)
                used.add(x)
                if p not in good:
                    good.add(p)
                    queue.append(p)
    return used,possible


def reduce_graph(f,g,n):
    a=b=set(range(len(f)))
    labels=set(range(n))
    count=0
    while True:
        count+=1
        left,u=restrict(f,a,labels,components(g,b,n),n)
        right,v=restrict(g,b,labels,components(f,a,n),n)
        if (a,b,labels)==(left,right,u&v):
            return a,b,labels,count
        a,b,labels=left,right,u&v


def brute(f,g,n,a,b,labels):
    ident=bytes(range(n))
    todo=[(ident,ident)]
    seen=set(todo)
    for left,right in todo:
        for i in a:
            z=left[i]
            if z not in labels:
                continue
            j=right.index(z)
            if j not in b:
                continue
            p,q=bytearray(left),bytearray(right)
            p[i],p[f[i]]=p[f[i]],p[i]
            q[j],q[g[j]]=q[g[j]],q[j]
            if p==q:
                if left!=right:
                    return True
                continue
            state=bytes(p),bytes(q)
            if state not in seen:
                todo.append(state)
                seen.add(state)
    return False


def main():
    start=time.process_time()
    tiny=Counter()
    for n,r in [(3,2),(4,3)]:
        maps=list(permutations(range(n),r))
        for f in maps:
            for g in maps:
                a,b,z,_=reduce_graph(f,g,n)
                result=brute(f,g,n,range(r),range(r),range(n))
                assert result==brute(f,g,n,a,b,z)
                tiny[result]+=1
    print(tiny,flush=True)
    records=[]
    keys=[[(a*x+b)%82 for x in range(29)] for a,b in running.PAIRS]
    known=read(OUT/'rejoin.json')['rows']
    with (BULK/'reduced.txt').open('x') as out:
        for i,j,_,x,y in known:
            a,b,z,count=reduce_graph(keys[i],keys[j],82)
            starts=[v for v in a&b&z if keys[i][v]!=keys[j][v]]
            records.append([i,j,len(a),len(b),len(z),len(starts),count])
            if x:
                assert starts and set(x)<=a and set(y)<=b
                assert set(running.mix(x,running.PAIRS[i]))<=z
            if not x:
                print(i,j,*[int(k in a) for k in range(29)],
                      *[int(k in b) for k in range(29)],file=out)
    hist=Counter(r[-2] for r in records)
    print(hist,time.process_time()-start)
    write(OUT/'prune.json',dict(cpu=time.process_time()-start,tiny=list(tiny.items()),rows=records))

if __name__=='__main__':
    main()
