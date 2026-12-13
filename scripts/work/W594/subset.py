"""Enumerate small connected supports, then search relative maps on each."""
from collections import defaultdict
import time
from cycle import capped
from rejoin import check
from draws import *

def supports(e):
    graphs=[]
    for row in e:
        g=defaultdict(set)
        for x,y in row.items():
            g[x].add(y)
            g[y].add(x)
        graphs.append(g)
    a,b=graphs
    sets={frozenset([x]) for x in set(a)&set(b)}
    for _ in range(12):
        nxt=set()
        for s in sorted(sets,key=lambda h:tuple(sorted(h))):
            if all(a[x]&s and b[x]&s for x in s):
                yield s
            if len(s)<12:
                for x in s:
                    for y in (a[x]|b[x])-s:
                        if y in a and y in b:
                            nxt.add(s|{y})
        sets=nxt


def bfs(edges,s,limit):
    f,g=[{x:y for x,y in row.items() if x in s and y in s} for row in edges]
    ident=bytes(range(82))
    seen={ident}
    todo=[(ident,b'')]
    for p,path in todo:
        t=bytearray(p)
        for x,u in f.items():
            if p[x] not in g:
                continue
            k=p.index(g[p[x]])
            t[x],t[k]=t[k],t[x]
            t[x],t[u]=t[u],t[x]
            q=bytes(t)
            t[x],t[u]=t[u],t[x]
            t[x],t[k]=t[k],t[x]
            if q==ident and path:
                return list(path)+[x],len(seen),False
            if q not in seen:
                if len(seen)>=limit:
                    return [],len(seen),True
                seen.add(q)
                todo.append((q,path+bytes([x])))
    return [],len(seen),False


def main():
    start=time.process_time()
    solved={(i,j) for i,j,*_ in read(OUT/'cycle.json')['rows']}
    rows=[]
    for i,j,edges in capped():
        if (i,j) in solved: continue
        nodes=count=cap=0
        x=y=[]
        for s in supports(edges):
            if count>=200000 or nodes>=2000000:
                break
            count+=1
            x,n,c=bfs(edges,s,min(20000,2000000-nodes))
            nodes+=n
            cap+=c
            if x:
                a,b=running.PAIRS[i],running.PAIRS[j]
                y=check(a,b,x)
                assert check(b,a,y)==x
                break
        print(i,j,nodes,count,cap,len(x),flush=True)
        rows.append([i,j,nodes,count,cap,x,y])
    write(OUT/'subset.json',dict(cpu=time.process_time()-start,rows=rows))

if __name__=='__main__':
    main()
