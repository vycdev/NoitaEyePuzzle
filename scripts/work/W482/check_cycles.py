"""Small forward dictionaries for counting with a supplied trajectory."""
from itertools import permutations
from collections import Counter
from tiny import forward
from graph import trajectory, equations
from cycles import enumerate_bases, verify
from tree import OUT, save, perf_counter


def run():
    t = perf_counter()
    tables = Counter()
    for b in permutations(range(5)):
        path = tuple(trajectory(b,4))
        for (x,y),classes in forward(b).items():
            tables[path,x,y,classes] += 1
    # Quotient simultaneous permutations fixing zero by first appearance.
    canonical = {}
    for (path,x,y,c),n in tables.items():
        naming = {}
        def rename(seq):
            return tuple(naming.setdefault(z,len(naming)) for z in seq)
        sig = rename(path),rename(x),rename(y),c
        assert canonical.setdefault(sig,n)==n
    for (path,x,y,c),n in canonical.items():
        p = dict(wires=[x,y], classes=c, reset=list(range(5)))
        actual,b,_ = enumerate_bases(equations(p,path),5,3)
        assert n==actual,(p,path,actual,n)
        verify(p,b,list(path),3)
    info = dict(cases=len(tables), reduced=len(canonical), counts=Counter(tables.values()),
                seconds=perf_counter()-t)
    save(OUT/'check_cycles.json',info)
    print(info)


if __name__ == '__main__':
    run()
