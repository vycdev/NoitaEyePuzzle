"""Independent reverse filtering of all swap graphs, plus cross-check of every result."""
from functools import lru_cache
from itertools import permutations
from collections import Counter
import time
from draws import *

@lru_cache(None)
def backwards(edges,emit,block):
    size=len(emit)
    good=set()
    for p in permutations(range(size)):
        if all(block[i]==block[v] for i,v in enumerate(p)):
            good.add(bytes(p))
    queue=list(good)
    for p in queue:
        v=bytearray(p)
        for x,y in edges:
            if emit[p[y]]:
                v[x],v[y]=v[y],v[x]
                w=bytes(v)
                if w not in good:
                    queue.append(w)
                    good.add(w)
                v[x],v[y]=v[y],v[x]
    root=bytes(range(size))
    todo=[root]
    scheduled={root}
    used=set()
    for p in todo:
        for x,y in edges:
            if not emit[p[x]]: continue
            q=bytearray(p)
            q[x],q[y]=q[y],q[x]
            q=bytes(q)
            if q in good:
                used.add((x,p[x]))
                if q not in scheduled:
                    todo.append(q)
                    scheduled.add(q)
    return tuple(sorted(used))


def parts(d):
    nbr=[set() for _ in range(82)]
    for x,y in d.items():
        nbr[x].add(y)
        nbr[y].add(x)
    group=[-1]*82
    for i in range(82):
        if group[i]>=0: continue
        nodes=[i]
        group[i]=i
        for x in nodes:
            for y in nbr[x]:
                if group[y]<0:
                    nodes.append(y)
                    group[y]=i
    return group


def side(d,allowed,other):
    group=parts(d)
    e={}
    labels=set()
    for g in {group[x] for x in d}:
        cells=[i for i in range(82) if group[i]==g]
        if len(cells)>8:
            e.update({x:d[x] for x in cells if x in d})
            labels.update(allowed.intersection(cells))
            continue
        edges=tuple((cells.index(x),cells.index(d[x])) for x in cells if x in d)
        palette=[other[x] for x in cells]
        hits=backwards(edges,tuple(x in allowed for x in cells),
                       tuple(palette.index(v) for v in palette))
        for x,z in hits:
            e[cells[x]]=d[cells[x]]
            labels.add(cells[z])
    return e,labels


def reduce_pair(i,j,n=29):
    f,g=[{x:(a*x+b)%82 for x in range(n)} for a,b in (running.PAIRS[i],running.PAIRS[j])]
    labels=set(range(82))
    while True:
        u,s=side(f,labels,parts(g))
        v,t=side(g,labels,parts(f))
        if (u,v,s&t)==(f,g,labels):
            return f,g,labels
        f,g,labels=u,v,s&t


def reverse(f,g,limit=2000000):
    root=bytes(range(82))
    todo=[root]
    seen={root}
    inv={v:u for u,v in g.items()}
    assert len(inv)==len(g)
    for p in todo:
        for x,u in f.items():
            if p[u] not in inv: continue
            y=inv[p[u]]
            q=bytearray(p)
            q[x],q[u]=q[u],q[x]
            k=q.index(y)
            q[k],q[x]=q[x],q[k]
            assert q[x]==y
            q=bytes(q)
            if q==root:
                assert p==root
            elif q not in seen:
                if len(seen)>=limit:
                    return -1
                seen.add(q)
                todo.append(q)
    return len(seen)


def positives():
    for i,j,_,x,y in read(OUT/'rejoin.json')['rows']:
        if x: yield i,j,x,y
    for i,j,s,_,x,y in read(OUT/'search.json'):
        if s==1: yield i,j,x,y
    for i,j,x,y,_ in read(OUT/'cycle.json')['rows']:
        yield i,j,x,y
    for i,j,_,_,_,x,y in read(OUT/'subset.json')['rows']:
        if x: yield i,j,x,y
    for i,j,_,_,_,x,y in read(OUT/'opposite.json')[:7]:
        if x: yield i,j,x,y


def main():
    start=time.process_time()
    known={}
    for i,j,x,y in positives():
        assert (i,j) not in known
        known[i,j]=len(x)
        left=bytearray(reversed(range(82)))
        right=left.copy()
        for k,(u,v) in enumerate(zip(x,y),1):
            assert u<29 and v<29 and left[u]==right[v]
            for t,p,q in [(left,i,u),(right,j,v)]:
                a,b=running.PAIRS[p]
                z=(q*a+b)%82
                t[q],t[z]=t[z],t[q]
            assert (left==right)==(k==len(x))
    reduced={}
    for line in (BULK/'reduced.txt').read_text().splitlines():
        i,j,*flags=map(int,line.split())
        reduced[i,j]=flags
    results=[]
    for i,j,n,m,t,s,_ in read(OUT/'prune.json')['rows']:
        f,g,L=reduce_pair(i,j)
        initials=[x for x in f if x in g and x in L and f[x]!=g[x]]
        assert (len(f),len(g),len(L),len(initials))==(n,m,t,s)
        if (i,j) in reduced:
            assert reduced[i,j]==[int(x in d) for d in (f,g) for x in range(29)]
        if (i,j) in known:
            assert initials
            tag='yes'
            number=known[i,j]
        elif not initials:
            tag='no_start'
            number=0
        elif (i,j)==(2,39):
            assert read(OUT/'factor.json')['status']=='empty'
            tag='product'
            number=read(OUT/'reverse.json')['visited']
        else:
            number=reverse(f,g)
            tag='reverse' if number>0 else 'unknown'
        results.append([i,j,tag,number])
    print(Counter(r[2] for r in results),backwards.cache_info(),time.process_time()-start)
    write(OUT/'classification.json',dict(cpu=time.process_time()-start,rows=results))

if __name__=='__main__':
    main()
