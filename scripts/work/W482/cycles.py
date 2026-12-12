"""Count all legal base extensions with the zero trajectory supplied."""
from collections import Counter
from functools import lru_cache
from math import comb, factorial
from graph import components, trajectory, equations
from tree import (OUT, save, audit, replay, canonical, flatten, decode, legal, perf_counter)
from orbit import count
from evaluate import revealed


class Cap(Exception):
    pass


def enumerate_bases(groups, n, capacity, cap=2000000, prune=False):
    parts, loose = [], []
    for sites,g,marks in components(groups):
        if len(sites)==1 and not g and len(marks)==1 and next(iter(marks)) in range(-n,0):
            assert list(marks.values())==[-1]
            loose.extend(sites)
        else:
            parts.append((sites,g,marks))
    if prune:
        parts.sort(key=lambda t:(not t[1],-len(t[0])))
    h = len(loose)
    free = sorted(set(range(n)).difference(*(set(row[0]) for row in parts)))
    F = len(free)
    states = 0

    @lru_cache(None)
    def rotations(i, length):
        sites,g,marks = parts[i]
        if g % length:
            return []
        obs = {d%length for d in sites.values()}
        body = {(d%length) for c,d in marks.items() if c!='zero' and c>=0}
        heads = {(d%length) for c,d in marks.items() if c!='zero' and c<0}
        if len(obs)!=len(sites) or len(body)+len(heads)!=len(marks)-('zero' in marks):
            return []
        banned = set()
        if 'zero' in marks:
            banned = {marks['zero']%length,(marks['zero']-1)%length}
        if banned & (body|heads):
            return []
        return [tuple(sum(1<<((d+s)%length) for d in a) for a in (obs,body,heads,banned))
                for s in range(length)]

    @lru_cache(None)
    def cycles(first):
        # Start this cycle at the designated site of the first component.
        # Add components in index order. Each nonempty packing can end here.
        nonlocal states
        sizes = [len(row[0]) for row in parts]
        options = {}
        for length in range(sizes[first], F+sum(sizes[first:])+1):
            rot = rotations(first,length)
            if not rot:
                continue
            if prune and length>F+sum(sizes[j] for j in range(first,len(parts)) if rotations(j,length)):
                continue
            def add(mask, rel, taken, obs, body, heads, banned):
                nonlocal states
                states += 1
                if states>cap:
                    raise Cap
                if length-taken<=F:
                    successors = ((body<<1)&((1<<length)-1)) | (body>>(length-1))
                    matches = bin(successors & ~obs).count('1')
                    used = bin(body|heads).count('1')
                    key = mask,length-taken,used,matches
                    if key not in options:
                        options[key] = [0,rel]
                    options[key][0] += 1
                for j in range(rel[-1][0]+1,len(parts)):
                    if taken+sizes[j]>length:
                        continue
                    for shift,(a,b,c,d) in enumerate(rotations(j,length)):
                        if (obs&a or body&b or heads&c or banned&(b|c) or d&(body|heads)):
                            continue
                        add(mask|(1<<j), rel+[(j,shift)], taken+sizes[j],
                            obs|a,body|b,heads|c,banned|d)
            add(1<<first,[(first,0)],sizes[first],*rot[0])
        return options

    @lru_cache(None)
    def solve(mask, slots, cap_left, matches):
        if not mask:
            # A loose head hits an existing body reader iff its observed
            # site is a free successor of that reader. Remaining free cycles
            # have no body readers. Zero and its successor are always pinned.
            ways = sum(comb(matches,j)*comb(F-matches,h-j)
                       for j in range(max(0,h-cap_left),min(matches,h)+1))
            return ways*factorial(h)*factorial(F-h), []
        total, example = 0, None
        first = (mask & -mask).bit_length()-1
        for (m, holes, used, hits),(mult,layout) in cycles(first).items():
            if mask&m!=m or holes>slots or used>cap_left:
                continue
            sub, witness = solve(mask^m,slots-holes,cap_left-used,matches+hits)
            total += mult*sub
            if sub and example is None:
                example = [(layout,holes)]+witness
        return total,example

    try:
        total,witness = solve((1<<len(parts))-1,F,capacity,0)
        if not total:
            return 0,None,states
        # Put loose heads in available matching holes first. Other free
        # labels fill open slots, with all residual labels fixed points.
        base = list(range(n))
        layouts, priority, others = [],[],[]
        for layout,holes in witness:
            L = holes + sum(len(parts[i][0]) for i,s in layout)
            cells = [None]*L
            good = set()
            for i,s in layout:
                sites,_,marks = parts[i]
                for x,d in sites.items():
                    cells[(s+d)%L]=x
                good.update((s+d+1)%L for c,d in marks.items() if c!='zero' and c>=0)
            for pos,x in enumerate(cells):
                if x is None:
                    (priority if pos in good else others).append((cells,pos))
            layouts.append(cells)
        for x,(cells,pos) in zip(loose+sorted(set(free)-set(loose)),priority+others):
            cells[pos] = x
        for cells in layouts:
            for a,b in zip(cells,cells[1:]+cells[:1]):
                base[a] = b
        return total,base,states
    finally:
        rotations.cache_clear()
        cycles.cache_clear()
        solve.cache_clear()


def verify(p,b,path,capacity):
    assert sorted(b)==list(range(len(b))) and trajectory(b,len(path)-1)==path
    rows = decode(b,p['reset'],p['wires'])
    audit(b,p['reset'],p['wires'],rows)
    replay(b,p['reset'],p['wires'],rows)
    assert canonical(flatten(r[1:] for r in rows))==bytes(p['classes'])
    assert all(legal(b,rows,capacity))


def run():
    t = perf_counter()
    results = []
    for p,_,key in revealed():
        b = p['menu'][key['index']]
        path = trajectory(b,26)
        groups = equations(p,path)
        pinned = {z for obs in groups.values() for _,z in obs}
        orbit = count(b,pinned)[0]
        record = dict(rune=p['rune'], orbit=orbit, free=83-len(pinned),
                      sizes=[len(x) for x,g,m in components(groups)])
        try:
            total,alt,states = enumerate_bases(groups,83,27)
            assert total>=orbit
            verify(p,alt,path,27)
            record.update(total=total, witness=alt, states=states)
        except Cap:
            record.update(total=None)
        results.append(record)
        print(p['rune'],record.get('states'),record['total'],orbit,flush=True)
    save(OUT/'cycles.json',dict(records=results,seconds=perf_counter()-t))


if __name__ == '__main__':
    run()
