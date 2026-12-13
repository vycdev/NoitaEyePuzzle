"""Full-table and relative-permutation paths. A missing event is encoded as 0."""
from draws import *
import time
from collections import Counter


def trace(body, true, wrong):
    a,b = true
    c,d = wrong
    left = list(range(82))
    right = left.copy()
    rel = left.copy()
    div = meet = err = en = fi = 0
    decoded = []
    for t,x in enumerate(body[1:],1):
        u = right.index(left[x])
        assert rel[x]==u
        decoded.append(u)
        y = (a*x+b)%82
        v = (c*u+d)%82
        left[x],left[y] = left[y],left[x]
        right[u],right[v] = right[v],right[u]
        # right^-1 left -> (u,v) rel (x,y)
        j = rel.index(v)
        rel[x],rel[j] = v,u
        rel[x],rel[y] = rel[y],rel[x]
        assert [right[i] for i in rel]==left
        if left!=right:
            div = div or t
        elif div:
            meet = meet or t
        if u!=x:
            err = err or t
        if u>=26:
            en = en or t
        if u>=29:
            fi = fi or t
    assert decoded==running.restore(running.mix(body[1:],true),wrong)
    return [div,meet,err,en,fi]


def main():
    start = time.process_time()
    books,_,_ = sources()
    results = []
    for case in generate(books,'development',False):
        true = tuple(case['key'][:2])
        paths = {str(r):[trace(b,true,r) for b in case['plain']]
                 for r in running.PAIRS if r!=true}
        hist = [dict(Counter(p[i] for rows in paths.values() for p in rows))
                for i in range(5)]
        census = [[sum(all(not p[i] or p[i]>t for p in rows) for rows in paths.values())
                   for t in (1,2,4,8,16,24,32,64,135)] for i in (3,4)]
        print(true,census,[(h.get(0,0),max(h)) for h in hist],flush=True)
        results.append(dict(true=true,paths=paths,hist=hist,census=census))
    write(OUT/'paths.json',dict(cpu=time.process_time()-start,cases=results))


if __name__=='__main__':
    main()
