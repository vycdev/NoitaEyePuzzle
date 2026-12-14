"""Successor-table enumeration against arc-based recursion and CSV audit."""
from itertools import permutations, product
from time import process_time
from audit import audit, expand, read, root, input_pairs
from final_check import uniform
import json


def tiny(n):
    edges = list(permutations(range(n),2))
    universe = range(1<<len(edges))
    accepted = [set() for _ in universe]
    forms = [sum(1<<j for j,(x,y) in enumerate(edges) if p[x]==y) for p in permutations(range(n))
             if all(p[p[p[x]]]==x for x in range(n)) and sum(x!=v for x,v in enumerate(p))==3]
    for mask in range(1<<len(forms)):
        use = [a for j,a in enumerate(forms) if mask>>j&1]
        if any(a&b for a in use for b in use if a!=b):
            continue
        choices = [[m]+[m^(1<<j) for j in range(len(edges)) if m>>j&1] for m in use]
        for combo in product(*choices):
            accepted[sum(combo)].add(len(use))

    def solve(left,taken):
        if not left:
            return {0}
        x,y = min(left)
        sizes = set()
        for z in set(range(n))-{x,y}:
            t = {(x,y),(y,z),(z,x)}
            if len(t&left)>=2 and not t&taken:
                sizes.update(1+i for i in solve(left-t,taken|t))
        return sizes

    for mask in universe:
        e = {a for j,a in enumerate(edges) if mask>>j&1}
        assert solve(e,set())==accepted[mask]
        assert all(2*c<=len(e)<=3*c for c in accepted[mask])
    return len(universe),sum(map(bool,accepted))


def main():
    start = process_time()
    counts = [tiny(i) for i in (3,4)]
    print(counts)
    rec = []
    for t,pairs in enumerate(input_pairs()):
        for k in (19,27,30):
            for c in range((331+k-1)//k,len(pairs)//(2*k)+1):
                g = read(f'double{t}_{k}_{c}')['triples']
                uniform(g,pairs,k*c,k)
                p = expand(g)
                assert audit(p,pairs,False,False)=={2:3*k*c-len(pairs),3:len(pairs)-2*k*c}
                e = next((x,y) for row in p for x,y in enumerate(row)
                         if (x,y) in pairs and (y,row[y]) in pairs and (row[y],x) not in pairs)
                cut = pairs.copy()
                del cut[e]
                assert audit(p,cut,False,False)[1]==1
                rec.append([t,k,c])
    (root/'check_double.json').write_text(json.dumps(dict(tiny=counts,cells=rec,cpu=process_time()-start))+'\n')


if __name__=='__main__':
    main()
