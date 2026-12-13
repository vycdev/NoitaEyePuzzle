"""Find simultaneous returns by ordering the labels of an alternating cycle."""
from collections import defaultdict
from graphlib import TopologicalSorter,CycleError
import time
from draws import *
from rejoin import check

def capped():
    rows=read(OUT/'search.json')
    wanted={(i,j) for i,j,s,*_ in rows if s<0}
    for line in (BULK/'reduced.txt').read_text().splitlines():
        i,j,*allowed=map(int,line.split())
        if (i,j) in wanted:
            edges=[]
            for l,k in enumerate([i,j]):
                a,b=running.PAIRS[k]
                edges.append({x:(a*x+b)%82 for x in range(29) if allowed[29*l+x]})
            yield i,j,edges


def cycles(edges):
    nbr=[defaultdict(list),defaultdict(list)]
    for l,row in enumerate(edges):
        for x,y in row.items():
            if x!=y:
                nbr[l][x].append((y,x))
                nbr[l][y].append((x,x))
    def visit(path,arcs):
        k=len(arcs)%2
        for y,x in nbr[k][path[-1]]:
            if y==path[0] and k and len(path)>=4:
                yield arcs+[(x,edges[k][x])]
            elif y>path[0] and y not in path:
                yield from visit(path+[y],arcs+[(x,edges[k][x])])
    for s in sorted(nbr[0]):
        yield from visit([s],[])


def witness(i,j,edges):
    for cycle in cycles(edges):
        order=TopologicalSorter()
        for u,v in cycle:
            order.add(v,u)
        try:
            labels=list(order.static_order())
        except CycleError:
            continue
        paths=[running.restore(labels,running.PAIRS[k]) for k in (i,j)]
        decks=[list(range(82)),list(range(82))]
        begin=0
        for t in range(len(labels)):
            for d,path,e in zip(decks,paths,edges):
                u=path[t]
                v=e[u]
                d[u],d[v]=d[v],d[u]
            if decks[0]==decks[1]:
                if t>begin:
                    return paths[0][begin:t+1],cycle
                begin=t+1
        assert decks[0]==decks[1]
    return None,None


def main():
    start=time.process_time()
    successes=[]
    with (BULK/'subset.txt').open('x') as out:
        for i,j,edges in capped():
            x,cycle=witness(i,j,edges)
            if x:
                a,b=running.PAIRS[i],running.PAIRS[j]
                y=check(a,b,x)
                assert check(b,a,y)==x
                successes.append([i,j,x,y,cycle])
            else:
                print(i,j,*[r.get(x,-1) for r in edges for x in range(29)],file=out)
    print(len(successes),[(i,j,len(x)) for i,j,x,*_ in successes])
    write(OUT/'cycle.json',dict(cpu=time.process_time()-start,rows=successes))

if __name__=='__main__':
    main()
