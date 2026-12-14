"""Initial-rank necessity. No simulation of used rows is needed."""
from collections import Counter
import csv
from functools import lru_cache
from itertools import combinations
from time import perf_counter
from rows import (OUT,GEN,NUM,PANELS,DEAL,BOOKS,EN,FI,menu,save,json_data)
from physical import csv_data,play
from main import header

MASKS = ['all','c3','c16','c25','c25_no_deal']
MASKWIDTH = 511
POPCOUNT = [bin(b).count('1') for b in range(512)]
SUBSETS = [tuple(combinations(range(9),k)) for k in range(1,10)]


@lru_cache(None)
def path(t,mode):
    # Direct position by jump for each draw, independent of both state loops.
    out = []
    p = (1<<31)-1
    for i in range(81,0,-1):
        z = (234899046*pow(16807,t+82-i,p))%p
        j = ((2*i*z+p)//(2*p)) if mode=='R' else (z*(i+1))//p
        out.append((i,j))
    return out


@lru_cache(None)
def coordinates(stop):
    # Transport each identity label independently.
    p = (1<<31)-1
    result = []
    for x in NUM:
        q = x
        for d in range(1,stop+1):
            top = 83-d
            z = (234899046*pow(16807,d,p))%p
            j = (2*top*z+p)//(2*p)
            q = top if q==j else j if q==top else q
        result.append(q)
    assert sorted(result)==list(NUM)
    return tuple(result)


def track(key,cipher):
    pos = coordinates(key.stop)
    start = dict(c1=1,c3=3,sent=2,skip=2)[key.frame]
    before = key.stop+82*int(key.frame=='sent' and key.update=='mix')
    order = NUM if key.order=='N' else pos
    coords = NUM if key.base=='N' else pos
    visited = set()
    for c in range(start,len(cipher)):
        g,x = cipher[c-1:c+1]
        if g in visited:
            continue
        t = key.stop + 81*order[g]
        if key.order=='L':
            t = before+81*(len(visited)+(c-start)*int(key.update=='mix'))
        visited.add(g)
        q = coords[x] - int(coords[g]<coords[x])
        for i,j in path(t,key.sampler):
            if q==i:
                q=j
            elif q==j:
                q=i
        yield c,q


def expected(key,cipher,raw):
    assert len(raw) == len(cipher)-key.start
    y = 2 if key.frame in ('sent','skip') else key.start
    parents = cipher[y-1:-1]
    return {y+parents.index(g): raw[y+parents.index(g)-key.start] for g in set(parents)}


def plants():
    counts = Counter()
    for k in menu():
        for book,text in ((BOOKS['ENfirst'],EN),(BOOKS['FIlast'],FI)):
            p = bytes(map(book.index,text))
            for m in (0,4,8):
                wire = play(k,m,header(k,m),p)[0]
                seen = dict(track(k,wire))
                assert seen==expected(k,wire,p) and max(seen.values())<len(book)
                other = bytearray(p)
                for c in range(k.start,len(wire)):
                    if c not in seen:
                        other[c-k.start] = 81
                assert seen==expected(k,wire,other)
                counts['compact_trace']+=1
        union = set()
        for m in range(9):
            p = bytes((x+9*m)%82 for x in range(120))
            wire = play(k,m,header(k,m),p)[0]
            seen = dict(track(k,wire))
            assert seen==expected(k,wire,p)
            union.update(seen.values())
        assert len(union)>37
        counts['broad_packet']+=1
    return counts


def subset_sizes(panels):
    # Counts by incidence. A subset misses a rank precisely when all panels
    # bearing it are in the complement. Sum such counts over all submasks.
    incidence = [0]*82
    for m,panel in enumerate(panels):
        for r in panel:
            incidence[r] |= 1<<m
    absent = [0]*512
    for mask in incidence:
        absent[mask] += 1
    for i in range(9):
        bit = 1<<i
        for mask in range(512):
            if mask&bit:
                absent[mask] += absent[mask^bit]
    sizes = [82-absent[MASKWIDTH^mask] for mask in range(512)]
    # Independent union with integer bit sets in panel order.
    sets = [sum(1<<r for r in set(panel)) for panel in panels]
    mins = []
    for k,subsets in enumerate(SUBSETS,1):
        best = 83
        for indices in subsets:
            mask = union = 0
            for m in indices:
                mask |= 1<<m
                union |= sets[m]
            w = bin(union).count('1')
            assert w==sizes[mask] and POPCOUNT[mask]==k
            best = min(best,w)
        mins.append(best)
    return mins


def main():
    before = perf_counter()
    positive = plants()
    then = perf_counter()
    wires = csv_data()
    assert wires==json_data()
    index = {}
    with (GEN/'ranks.tsv').open() as f:
        for record in csv.DictReader(f,delimiter='\t'):
            index[(record['setting'],record['panel'])]=bytes.fromhex(record['rank_hex'])
    classes = {}
    seen = {}
    stats = {tag:[] for tag in MASKS}
    with (OUT/'first.csv').open('w') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(('id','subset','events','outside37',*('min'+str(k) for k in range(1,10))))
        for k in menu():
            packet = []
            for m,wire in enumerate(wires):
                answer = dict(track(k,wire))
                assert answer==expected(k,wire,index[(k.name(),PANELS[m])])
                packet.append(tuple(sorted(answer.items())))
            packet = tuple(packet)
            key = seen.setdefault(packet,k.name())
            classes[k.name()] = key
            if key!=k.name():
                continue
            for tag,cut in zip(MASKS,(1,3,16,25,25)):
                panels = [[r for c,r in line if c>=cut and
                           (tag!='c25_no_deal' or not set(w[c-1:c+1]).intersection(DEAL))]
                          for line,w in zip(packet,wires)]
                cnt = Counter(r for line in panels for r in line)
                outside = sum(n for r,n in cnt.most_common()[37:])
                mins = subset_sizes(panels)
                assert mins[-1]==len(cnt)
                data = [sum(cnt.values()),outside]+mins
                out.writerow([key,tag]+data)
                stats[tag].append(data)
    summary = {tag:dict(low=list(map(min,zip(*rows))),high=list(map(max,zip(*rows))))
               for tag,rows in stats.items()}
    save('first.json',dict(aliases=classes,traces=len(seen),controls=positive,summary=summary,
                           seconds=[then-before,perf_counter()-then]))
    print(len(seen),positive,summary)


if __name__=='__main__':
    main()
