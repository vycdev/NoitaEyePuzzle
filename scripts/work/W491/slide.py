"""Reproduce the two-wall search and distinguish alignment shifts from extensions."""
from collections import Counter, defaultdict
from itertools import combinations, product
import json
from screen import inputs, OUT, WALL, code, draw, rng

START = dict(zip(WALL,(63,72,75,73)))


def scan(data):
    shapes = defaultdict(lambda: defaultdict(list))
    for p,x in data.items():
        for k in range(52,len(x)-27):
            w = x[k:k+28]
            if len(set(w))==25 and max(Counter(w).values())==2:
                shapes[code(w)][p].append(k)
    return shapes


def placements(shapes,n):
    results = defaultdict(list)
    for group in shapes.values():
        for subset in combinations(group,n):
            results[subset].extend(product(*(group[p] for p in subset)))
    return dict(results)


def replay(x):
    # Maintain a sliding dictionary of equal position pairs, disallow
    # a shared endpoint among the three links.
    links = set()
    seen = defaultdict(set)
    found = {}
    for j in range(52,len(x)):
        k = j-27
        if k>52:
            v = x[k-1]
            seen[v].remove(k-1)
            for i in seen[v]:
                links.remove((k-1,i))
        for i in seen[x[j]]:
            links.add((i,j))
        seen[x[j]].add(j)
        if k>=52 and len(links)==3 and len(set().union(*links))==6:
            found[k] = tuple(sorted((a-k,b-k) for a,b in links))
    return found


def audit(data):
    shapes = scan(data)
    other = {p:replay(x) for p,x in data.items()}
    for shape,group in shapes.items():
        links = tuple((i,j) for i,j in combinations(range(28),2) if shape[i]==shape[j])
        for p,index in group.items():
            for k in index:
                assert other[p].pop(k)==links
    assert not any(other.values())
    return shapes


def crop(shapes):
    groups = {}
    for shape,group in shapes.items():
        new = {p:[k for k in ks if k>=53] for p,ks in group.items()}
        if any(new.values()):
            groups[shape] = {p:ks for p,ks in new.items() if ks}
    return groups


def main():
    core = list(range(25))+[2,4,6]
    toy = {p:[100]*52+[80]+[v+i for v in core]+[70] for i,p in enumerate(WALL)}
    assert placements(audit(toy),4)[tuple(WALL)]==[(53,)*4,(54,)*4]
    toy["E3"][54] = 2
    assert not placements(audit(toy),4)
    data,_,_,_ = inputs()
    shapes = audit(data)
    starts = sum(len(x)-78 for x in data.values())
    legal = sum(len(v) for group in shapes.values() for v in group.values())
    print(starts,legal,len(shapes))
    assert (starts,legal,len(shapes))==(334,58,47) and crop(shapes)==shapes
    pairs = placements(shapes,2)
    print(pairs)
    four = placements(shapes,4)
    assert four=={tuple(WALL):[tuple(START.values())]}
    main = json.loads((OUT/"screen.json").read_text())
    changes = []
    for row in main["edits"]:
        p,k = row["panel"],row["index"]
        records = defaultdict(list)
        for v in row["legal"]:
            alt = data.copy()
            alt[p] = data[p][:]
            alt[p][k] = v
            scanned = audit(alt)
            matches = placements(scanned,4)
            assert placements(crop(scanned),4)==matches
            assert list(matches)==[tuple(WALL)]
            records[tuple(sorted(matches[tuple(WALL)]))].append(v)
        print(p,k,[(key,len(values)) for key,values in records.items()])
        changes.append([p,k,[[key,values] for key,values in records.items()]])
    bins = [Counter() for _ in range(4)]
    for case,(l,r,attempts) in enumerate(main["samples"]):
        y,tries = draw(data,START,rng("N",case))
        assert tries==attempts
        alt = scan(y)
        for index,alt in [(0,alt),(2,crop(alt))]:
            if placements(alt,4)==four:
                bins[index][r-l]+=1
                q = placements(alt,2)
                if all(q["E3",p]==pairs["E3",p] for p in WALL[1:]):
                    bins[index+1][r-l]+=1
    print(bins)
    result = dict(pair_starts={"-".join(k):v for k,v in pairs.items()},
                  edits=changes,histograms=bins)
    (OUT/"slide.json").write_text(json.dumps(result)+'\n')


if __name__=="__main__":
    main()
