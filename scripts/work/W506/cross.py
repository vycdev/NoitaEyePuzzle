"""Can the two largest capacities be realized on disjoint subsets?"""
import json
from itertools import combinations
import time
from screen import OUT,BULK


def read(q,mode):
    rows=(BULK/f'packing45-{q}-{mode}').read_text().splitlines()
    assert rows[0].startswith('complete')
    return [frozenset(map(int,t.split())) for t in rows[1:]]


def main():
    start=time.perf_counter()
    direct={(a,b) for a in read(14,0) for b in read(13,0) if a.isdisjoint(b)}
    hits={}
    for x,y in combinations(read(13,1),2):
        if len(x|y)==26:
            hits.setdefault(x,set()).add(y)
            hits.setdefault(y,set()).add(x)
    via={(a,b) for a in read(14,1) for j in a for b in hits.get(a-{j},[]) if j not in b}
    assert via==direct
    print(len(via))
    (OUT/'cross.json').write_text(json.dumps(dict(disjoint=len(via),seconds=time.perf_counter()-start))+'\n')


if __name__=='__main__':
    main()
