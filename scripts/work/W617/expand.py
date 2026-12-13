import itertools
import time
from marker import A, LENGTHS, MENU, TMP, books, data, save
from collections import defaultdict
import subprocess


def links(packet,d,partition="0123"):
    group = defaultdict(set)
    for row in packet:
        for t,y in enumerate(row):
            u = t-8+int(d[t%4])
            if u>=0:
                group[partition[t%4],row[u]].add(y)
    graph = [{i} for i in range(83)]
    for g in group.values():
        for i in g:
            graph[i].update(g)
    # Check via intersection of per-child parent sets.
    predecessor = [set() for _ in graph]
    for b in packet:
        q = [None]*7
        for t,y in enumerate(b):
            k = q[int(d[t%4])-1]
            if k is not None:
                predecessor[y].add((partition[d.index(d[t%4])],k))
            q = q[1:]+[y]
    assert graph==[{j for j in range(83) if j==i or p&predecessor[j]}
                   for i,p in enumerate(predecessor)]
    return graph


def execute(graph,width,partition=False):
    n = len(graph)
    lines = [''.join(str(int(j in g)) for j in range(n)) for g in graph]
    out = subprocess.check_output([str(TMP/('expand_part' if partition else 'expand'))]+(['part'] if partition else []),text=True,
                                  input='\n'.join([f'{n} {width}',*lines])+'\n')
    return list(map(int,out.split()))


def controls():
    for mask in range(64):
        graph = [{i} for i in range(6)]
        for t,(x,y) in enumerate([(0,2),(0,3),(0,4),(1,4),(2,5),(3,5)]):
            if mask>>t&1:
                graph[x].add(y)
                graph[y].add(x)
        if execute(graph,2)[-1]==0:
            assert not any(all((v[i]-v[j])%6 in (0,1,5) for i,G in enumerate(graph) for j in G)
                           for v in itertools.permutations(range(6)))
    for _,texts in books():
        for word,_,d in MENU[:24]:
            packet = []
            for n,s in zip(LENGTHS,texts):
                q = [ord(c)%83 for c in word]
                row = []
                for t,c in enumerate(s[:n-1]):
                    v = q[int(d[t%4])-1]
                    y = (A.index(c)+pow(v,2+t%4,83)+t%4)%83
                    q = q[1:]+[y]
                    row.append(y)
                packet.append(row)
            g = links(packet,d)
            root = max(range(83),key=lambda j:len(g[j]))
            # Check every true nested clockwise block, without enumerating wrong charts.
            for k in range(1,25):
                assert len(set.union(*(g[(root+i)%83] for i in range(k))))<=k+58


def main():
    start = time.perf_counter()
    controls()
    results = []
    for _,_,d in MENU[:24]:
        record = execute(links(data()[2],d),30)
        print(d,record,time.perf_counter()-start,flush=True)
        results.append([d,*record])
    save('expand.json',results)


if __name__=='__main__':
    main()
