"""Audit maximum-length registration without a repeat-count restriction."""
from collections import defaultdict, Counter
from itertools import combinations, product
from math import prod
import json
from screen import OUT, WALL, inputs, code, conflicts, draw, rng
from slide import START
from exact import summary, law
from exposure import HITS


def find(packet,n):
    groups = defaultdict(lambda:defaultdict(list))
    for p,x in packet.items():
        prev = {}
        distances = []
        for i,v in enumerate(x):
            distances.append(i-prev.get(v,-999))
            prev[v] = i
        for k in range(25,len(x)-n+1):
            shape = bytes(d if d<=j else 0 for j,d in enumerate(distances[k:k+n]))
            groups[shape][p].append(k)
    return [tuple(zip(walls,ks)) for g in groups.values() for walls in combinations(g,4)
            for ks in product(*(g[p] for p in walls))]


def ranges(data,starts,width):
    # All containing spans. Check equality codes against first conflicting
    # pair in each direction without relying on the scan representation.
    before = min(starts.values())-25
    after = min(len(data[p])-s-width for p,s in starts.items())
    legs = [data[p][s-before:s+width+after] for p,s in starts.items()]
    bad = sorted(set().union(*(set(conflicts(a,b)) for a,b in combinations(legs,2))))
    spans = []
    for l in range(before+1):
        for r in range(after+1):
            a,b = before-l,before+width+r
            ok = not any(a<=i and j<b for i,j in bad)
            assert ok==(len({code(x[a:b]) for x in legs})==1)
            if ok:
                spans.append((l,r))
    return [(l,r) for l,r in spans if (l+1,r) not in spans and (l,r+1) not in spans]


def no_extension():
    obj = json.loads((OUT/"exact.json").read_text())
    tables = [{tuple(map(int,k.split(','))):v for k,v in t.items()} for t in obj["tables"]]
    result = law(tables,HITS,"N")
    for side in range(2):
        for u in set.intersection(*({k[side] for k in t} for t in tables)):
            rows = [{k:v for k,v in t.items() if k[side]==u} for t in tables]
            result.subtract(law(rows,HITS,"N"))
    for l,r in set.intersection(*(set(t) for t in tables)):
        result[4*int(l in HITS),4*int(r in HITS)] += prod(t[l,r] for t in tables)
    assert min(result.values())>=0
    return summary(result)


def check():
    toy = {p:[100]*25+[(i+j)%83 for i in [0,1,2,1,3,4,0,5,6]]
           for j,p in enumerate(WALL)}
    assert len(find(toy,9))==1 and len(find(toy,8))==2
    assert ranges(toy,dict.fromkeys(WALL,26),6)==[(1,2)]
    toy["E3"][25] = 50
    assert ranges(toy,dict.fromkeys(WALL,26),6)==[(0,2)]
    assert not find(toy,9)


def main():
    check()
    data,_,_,_ = inputs()
    target = [tuple(START.items())]
    assert find(data,28)==target and not find(data,29)
    runs = {"-".join(ps):ranges(data,{p:START[p] for p in ps},28)
            for ps in combinations(WALL,2)}
    late = {p:s-4 for p,s in START.items() if p!="E3"}
    runs["late"] = ranges(data,late,28)
    runs["all"] = ranges(data,START,28)
    print(runs)
    borders = {}
    for l,r in runs["late"]:
        for p,s in late.items():
            a,b = s-l,s+28+r
            borders[p] = [a,b,[[k,data[p][k],[i for i in range(a,b)
                           if data[p][i]==data[p][k]]] for k in (a-1,b)]]
    print(borders)
    exact = no_extension()
    print(exact["p"])
    hist = Counter()
    local = Counter()
    for case in range(999):
        packet,_ = draw(data,START,rng("length",case))
        signatures = []
        for shift in (-1,28):
            signatures.append([tuple(i for i in range(28) if packet[p][s+i]==packet[p][s+shift])
                               for p,s in START.items()])
        l,r = (sum(len(u)>=2 for u in side) for side in signatures)
        if all(len(set(side))>1 for side in signatures):
            local[r-l]+=1
            if find(packet,28)==target:
                assert not find(packet,29)
                hist[r-l]+=1
    print(local,hist)
    (OUT/"length.json").write_text(json.dumps(dict(runs=runs,borders=borders,
          no_extension=exact,local=local,unique=hist))+'\n')


if __name__=="__main__":
    main()
