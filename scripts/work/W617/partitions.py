from collections import Counter
import time
from marker import A, LENGTHS, MENU, books, data, save
from expand import execute, links


def partitions(prefix='0'):
    if len(prefix)==4:
        if len(set(prefix)) in (2,3):
            yield prefix
        return
    for j in range(int(max(prefix))+2):
        yield from partitions(prefix+str(j))


def verify(graph,r):
    # Intersect complements recursively. Distinct tuples of vertices,
    # different insertion paths to a tuple are merged.
    root,degree,*counts = r
    assert len(graph[root])==degree
    if counts==[0]:
        assert degree>59
        return
    away = [((1<<83)-1)^sum(1<<j for j in g) for g in graph]
    states = {(root,):away[root]}
    for k,target in enumerate(counts[1:],2):
        if target==-2:
            for a,x in states.items():
                for b,y in states.items():
                    assert len(set(a)&set(b))>1 or bin(x&y).count('1')<83-(2*(k-1)-1+58)
            return
        after = {}
        for old,mask in states.items():
            for j in range(83):
                if j not in old and bin(away[j]&mask).count('1')>=25-k:
                    after[tuple(sorted(old+(j,)))] = mask&away[j]
        assert len(after)==target
        states = after
    assert not states


def main():
    start = time.perf_counter()
    parts = list(partitions())
    assert len(parts)==13
    books0 = list(books())
    packet = data()[2]
    allrows = []
    for part in parts:
        counts = Counter()
        for word,_,d in MENU[:24]:
            for lang,texts in books0:
                plant = []
                for n,s in zip(LENGTHS,texts):
                    q = [ord(c)%83 for c in word]
                    row = []
                    for t,c in enumerate(s[:n-1]):
                        i = int(part[t%4])
                        v = q[int(d[t%4])-1]
                        y = (A.index(c)+pow(v,2+i,83)+i)%83
                        q = q[1:]+[y]
                        row.append(y)
                    plant.append(row)
                g = links(plant,d,part)
                root = max(range(83),key=lambda j:len(g[j]))
                for k in range(1,25):
                    for step in (1,-1):
                        assert len(set.union(*(g[(root+i*step)%83] for i in range(k))))<=k+58
            graph = links(packet,d,part)
            r = execute(graph,30,True)
            if r[-1] in (0,-2):
                verify(graph,r)
            counts[r[-1]] += 1
            allrows.append([part,d,*r])
        print(part,counts,time.perf_counter()-start,flush=True)
    save('partitions.json',allrows)


if __name__=='__main__':
    main()
