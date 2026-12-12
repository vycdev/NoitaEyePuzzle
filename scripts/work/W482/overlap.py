"""Independent planted-reader trajectory count. Insert one component at a time."""
from collections import Counter
from functools import lru_cache
from itertools import permutations
from math import factorial, gcd
from tiny import forward
from tree import OUT, load, save, w, flatten, perf_counter
from evaluate import revealed


def planted(b,rows,classes=None,width=None):
    # For each generating site gather actual forward images. Unify sets
    # sharing a named site, shifting offsets on merge.
    tracks = {'z':(0,{0:0},0)}
    for k in range(1,max(map(len,rows))+1):
        site,loc,g = tracks['z']
        site = b[site]
        if site in loc:
            g = gcd(g,k-loc[site])
        loc[site] = k
        tracks['z'] = site,loc,g
    for i,row in enumerate(rows):
        for k,r in enumerate(row,1):
            tag = ('h',i) if k==1 else ('b',r)
            if classes is not None and k>1:
                tag = ('b',classes[i*(width or len(row)-1)+k-2])
            x = r
            for _ in range(k):
                x = b[x]
            _,loc,g = tracks.get(tag,(None,{},0))
            if x in loc:
                g = gcd(g,k-loc[x])
            loc[x] = k
            tracks[tag] = None,loc,g
    groups = []
    for tag,(_,loc,g) in tracks.items():
        marks = {tag:0}
        new = []
        for other,m,d in groups:
            common = set(loc)&set(other)
            if not common:
                new.append((other,m,d))
                continue
            x = min(common)
            shift = loc[x]-other[x]
            g = gcd(g,d)
            for x in common:
                g = gcd(g,loc[x]-other[x]-shift)
            loc.update({x:v+shift for x,v in other.items()})
            marks.update({x:v+shift for x,v in m.items()})
        groups = new+[(loc,marks,g)]
    def order(row):
        loc,m,g = row
        head = not g and len(loc)==len(m)==1 and next(iter(m))[0]=='h'
        return head,not g,-len(loc),-len(m)
    return sorted(groups,key=order)


class Limit(Exception):
    pass


def count_overlap(n,groups):
    spare = n-sum(len(loc) for loc,m,g in groups)
    h = sum(1 for loc,m,g in groups if not g and len(loc)==len(m)==1 and next(iter(m))[0]=='h')
    stop = len(groups)-h
    hist = Counter()
    states = 0

    @lru_cache(None)
    def shapes(i,L):
        loc,m,g = groups[i]
        if g%L or len(loc)>L:
            return []
        obs = list(loc.values())
        body = [v for k,v in m.items() if k[0]=='b']
        heads = [v for k,v in m.items() if k[0]=='h']
        ban = [m['z'],m['z']-1] if 'z' in m else []
        if any(len({v%L for v in a})!=len(a) for a in (obs,body,heads)):
            return []
        if {v%L for v in ban} & {v%L for v in heads+body}:
            return []
        return [tuple(frozenset((v+s)%L for v in a) for a in (obs,body,heads,ban))
                for s in range(L)]

    @lru_cache(None)
    def heads_left(k, good, bad, unused):
        # Each loose head is a distinct site label. Place it in a hole
        # or use it to start a new cycle of each possible length.
        if not k:
            return Counter({0:1})
        out = Counter()
        for ways,delta,args in [(good,0,(good-1,bad,unused)),(bad,1,(good,bad-1,unused))]:
            if ways:
                for e,v in heads_left(k-1,*args).items():
                    out[e+delta] += ways*v
        for L in range(1,unused+1):
            for e,v in heads_left(k-1,good,bad+L-1,unused-L).items():
                out[e+1] += v
        return out

    def place(i,cycles,unused):
        nonlocal states
        states += 1
        if states>10000000:
            raise Limit
        if i==stop:
            extra = good = bad = 0
            for L,(a,b,c,d) in cycles:
                extra += len(c-b)
                hits = sum((x+1)%L not in a for x in b)
                good += hits
                bad += L-len(a)-hits
            for e,mass in heads_left(h,good,bad,unused).items():
                hist[e+extra] += mass
            return
        for j,(L,(a,b,c,d)) in enumerate(cycles):
            for u,v,w,x in shapes(i,L):
                if a&u or b&v or c&w or d&(v|w) or x&(b|c):
                    continue
                prev = cycles[j]
                cycles[j] = L,(a|u,b|v,c|w,d|x)
                place(i+1,cycles,unused)
                cycles[j] = prev
        for L in range(len(groups[i][0]),unused+1):
            opts = shapes(i,L)
            if opts:
                cycles.append((L,opts[0]))
                place(i+1,cycles,unused-L)
                cycles.pop()
    try:
        place(0,[],n)
        return {e:factorial(spare)*v for e,v in hist.items()},states
    finally:
        heads_left.cache_clear()
        shapes.cache_clear()


def small():
    tables = Counter()
    representatives = {}
    for b in permutations(range(5)):
        path = [0]
        for _ in range(4):
            path.append(b[path[-1]])
        for (x,y),c in forward(b).items():
            labels = {}
            sig = tuple(labels.setdefault(t,len(labels)) for t in path+list(x+y)),c
            actual = tuple(path),x,y,c
            tables[actual] += 1
            representatives.setdefault(sig,(b,actual))
    for b,actual in representatives.values():
        path,x,y,c = actual
        ib = [b.index(k) for k in range(5)]
        from model import read_trace
        rows = [read_trace(ib,range(5),wire) for wire in (x,y)]
        hist,_ = count_overlap(5,planted(b,rows))
        assert sum(v for e,v in hist.items() if e+len(set(c))<=3)==tables[actual]
    return len(representatives)


if __name__ == '__main__':
    t = perf_counter()
    checks = small()
    records = []
    for (p,_,key),prev in zip(revealed(),load(OUT/'cycles.json')['records']):
        rows = [[h]+[key['bank'][w.LETTERS.index(c)] for c in word[:25]]
                for h,word in zip(key['heads'],key['words'])]
        parts = planted(p['menu'][key['index']],rows)
        record = dict(rune=p['rune'])
        try:
            hist,states = count_overlap(83,parts)
            total = sum(v for e,v in hist.items() if e+len(set(p['classes']))<=27)
            assert total and (prev['total'] is None or total==prev['total'])
            record.update(hist=hist,states=states,total=total,unbounded=sum(hist.values()))
        except Limit:
            record.update(total=None)
        records.append(record)
        print(record['rune'],record.get('states'),record['total'],record.get('unbounded'),flush=True)
    save(OUT/'overlap.json',dict(records=records,small=checks,seconds=perf_counter()-t))
