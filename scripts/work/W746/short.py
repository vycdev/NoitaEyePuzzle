"""Small common falsifier. Compare the stored failures with direct codebook tests."""
from collections import defaultdict
from functools import reduce
from itertools import combinations
import json
from operator import or_
from time import process_time
import traces as T
from main import palette


def search(covers,left,n):
    if not left:
        return []
    if not n:
        return
    first = left & -left
    for t,b in covers.items():
        if first & b:
            tail = search(covers,left & ~b,n-1)
            if tail is not None:
                return [t]+tail


def main():
    begin = process_time()
    cells = json.loads((T.OUT/'screen.json').read_text())['cells']
    all_cells = (1<<48)-1
    covers = defaultdict(int)
    for i,record in enumerate(cells.values()):
        for _,c,_ in record['empty_groups']:
            covers[c] |= 1<<i
    assert reduce(or_,covers.values())==all_cells
    for n in range(1,len(covers)+1):
        chosen = search(covers,all_cells,n)
        if chosen:
            break
    wires = T.T.load_trigrams()
    cache = defaultdict(dict)
    for conf in T.configs():
        name,st,inv = conf
        b,stop = T.STARTS[name]
        deck = T.T.decks()[b]
        for c in range(3,max(map(len,wires))):
            row = list(range(82))
            for j in range(81,0,-1):
                s = pow(16807,81*(c-st)+82-j,T.W.P)*stop%T.W.P
                y = round(j*s/T.W.P)
                row[j],row[y] = row[y],row[j]
            for p,w in enumerate(wires):
                if len(w)<=c:
                    continue
                g = w[c-1]
                pos = [x for x in deck if x!=g].index(w[c])
                cache[p,c][T.label(conf)] = row[pos] if inv else row.index(pos)
    def mask(coords):
        groups = defaultdict(list)
        for p,c in coords:
            groups[c,wires[p][c-1]].append((p,c))
        out = 0
        for i,key in enumerate(cells):
            name,lang,rule = key.rsplit('/',2)
            C = set(palette(lang,rule))
            for locs in groups.values():
                zs = {cache[loc][name] for loc in locs}
                if len(zs)>1 and not any(all((z-d)%82 in C for z in zs) for d in range(82)):
                    out |= 1<<i
                    break
        return out
    direct = {c:mask([(p,c) for p,w in enumerate(wires) if c<len(w)])
              for c in range(3,max(map(len,wires)))}
    direct = {c:b for c,b in direct.items() if b}
    assert covers==direct
    tested = 0
    for size in range(n):
        for subset in combinations(direct.values(),size):
            assert reduce(or_,subset,0)!=all_cells
            tested+=1
    keep = sorted((p,c) for c in chosen for p,w in enumerate(wires) if c<len(w))
    assert mask(keep)==all_cells
    for xy in reversed(keep.copy()):
        trial = [q for q in keep if q!=xy]
        if mask(trial)==all_cells:
            keep = trial
    assert mask(keep)==all_cells
    receipt = dict(columns=sorted(chosen),smaller_sets_tested=tested,eligible_columns=len(covers),
                   observations=[[c,T.W.PANELS[p],*wires[p][c-1:c+1]] for p,c in sorted(keep,key=lambda x:x[1])],
                   per_column={c:mask([q for q in keep if q[1]==c]).bit_count() for c in chosen},
                   cpu=process_time()-begin)
    print(receipt)
    T.save('short',receipt)


if __name__=='__main__':
    main()
