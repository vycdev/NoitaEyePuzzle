"""Dense plant with disjoint moving supports, and a switch preserving degrees."""
from time import process_time as cpu
from pack import save, rows, verify, rng


def rings(parts):
    a,b,c = parts
    return [(x,y) for p,q in ((a,b),(b,c),(c,a)) for x in p for y in q]


def plant(k,rand):
    labels = rand.sample(range(83),81)
    parts = [labels[i:i+27] for i in range(0,81,27)]
    edges = set(rings(parts))
    if k==30:
        for p in parts:
            for j in (0,9,18):
                edges.update(rings([p[j+i:j+i+3] for i in (0,3,6)]))
    x,y,u,v = parts[0][0],parts[1][0],parts[1][9],parts[2][0]
    return edges,(x,y,u,v)


def recover(edges):
    out = [{b for a,b in edges if a==x} for x in range(83)]
    live = {i for i in range(83) if out[i]}
    def partition(pool,width):
        classes = []
        while pool:
            x = min(pool)
            group = {v for v in pool if len(out[x]&out[v]&live)>=width}
            assert len(group)==width
            classes.append(group)
            pool = pool-group
        return classes
    def factor(groups,width):
        todo = groups.copy()
        result = [[] for _ in range(width)]
        while todo:
            first = todo.pop()
            second, = [g for g in todo if g<=out[min(first)]]
            todo.remove(second)
            third, = [g for g in todo if g<=out[min(second)]]
            todo.remove(third)
            a,b,c = map(sorted,(first,second,third))
            for d in range(width):
                result[d].extend((a[i],b[(i+d)%width],c[(i+2*d)%width]) for i in range(width))
        return result
    outer = partition(live,27)
    answer = factor(outer,27)
    if len(edges)>81*27:
        for g in outer:
            for x in g:
                out[x] &= g
        answer.extend(factor(partition(live,3),3))
    return rows(answer,83,False)


def neighborhoods(edges):
    return [{y for x,y in edges if x==v} for v in range(83)]


def main():
    start = cpu()
    cases = []
    for k in (27,30):
        for i in range(24):
            edges,(x,y,u,v) = plant(k,rng('dense'+str(k),i))
            assert len(edges)==81*k
            bank = recover(edges)
            verify(bank,edges,83,k,True)
            new = edges|{(x,v)}
            assert len(neighborhoods(new)[x])==k+1
            switched = (edges-{(x,y),(u,v)})|{(x,v),(u,y)}
            out = neighborhoods(switched)
            inc = neighborhoods({(b,a) for a,b in switched})
            for side in out,inc:
                assert sorted(map(len,side))==[0,0]+[k]*81
            # At capacity no unmeasured moving arc fits. A row with p[u]=y
            # would need p[y] in out[y] and p[p[y]]=u.
            assert all(u not in out[z] for z in out[y])
            cases.append([k,x,y,u,v])
    save('dense',dict(switches=cases,cpu=cpu()-start))
    print(len(cases),cpu()-start)


if __name__=='__main__':
    main()
