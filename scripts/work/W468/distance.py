"""Minimum number of corrupted packed labels forced by W468. No fitted keys."""
from functools import lru_cache
from itertools import product, combinations
from time import perf_counter
import json
from hashlib import sha256
from trial import OUT, KEYS, MENU, CHART, TEXTS, panels, route, independent, blocks, permutation


def cuts(row,spans,s):
    layout = list(blocks(spans,s))
    edges = set()
    for b in layout:
        p = route(row[b],s,True)
        indices,_ = permutation(len(p),s)
        for i,v in enumerate(p):
            if v<83:
                continue
            length = 1 if v>=100 else 2 if v>=85 else 3
            edges.add(frozenset(b.start+indices[3*i+t]//3 for t in range(length)))
    return tuple(sorted((e for e in edges if not any(d<e for d in edges)),key=lambda e:(len(e),sorted(e))))


def without(edges,i):
    return tuple(e for e in edges if i not in e)


@lru_cache(None)
def cover(edges):
    if not edges:
        return ()
    return min(((i,)+cover(without(edges,i)) for i in sorted(edges[0])),key=len)


def check_lower(row,spans,s):
    # Independent route: identify every maximal conjunction of unchanged labels
    # forcing an illegal rank by testing all subsets of each contributing triple.
    # Enumerate subsets of changed endpoints directly if dual packing is not tight.
    total = fallback = 0
    for b in blocks(spans,s):
        x = row[b]
        n = len(x)
        zero = [ord(c)-65 if 'T' in s[3] else 0 for c in KEYS[s[0]][:n]]
        bad = set()
        for c in range(n):
            src = sorted({(c+t*n)//3 for t in range(3)})
            for size in range(1,len(src)+1):
                for sub in combinations(src,size):
                    y = [v if j in sub else zero[j] for j,v in enumerate(x)]
                    # Sorting is immaterial. Inspect the pre-unsort rank.
                    r = independent(y,(s[0],s[1],s[2],'-'+s[3][1]),True)[c]
                    if r>=83:
                        bad.add(frozenset(sub))
        bad = [e for e in bad if not any(f<e for f in bad)]
        used = set()
        count = 0
        for e in sorted(bad,key=lambda e:(len(e),sorted(e))):
            if not used.intersection(e):
                used.update(e)
                count += 1
        nodes = sorted(set().union(*bad))
        while not any(all(e.intersection(changes) for e in bad) for changes in combinations(nodes,count)):
            fallback += 1
            count += 1
        total += count
    return total,fallback


def valid(row,spans,s):
    return (all(a!=b for a,b in zip(row[1:],row[2:])) and
            all(max(independent(row[b],s,True))<83 for b in blocks(spans,s)))


class Limit(Exception):
    pass


def strict(row,spans,s,edges,lower):
    used = 0
    def tick():
        nonlocal used
        used += 1
        if used>200000:
            raise Limit
    shifts = {}
    chunks = {}
    for b in blocks(spans,s):
        for j,t in enumerate(permutation(b.stop-b.start,s)[1],b.start):
            shifts[j] = t
            chunks[j] = b

    def options(edges,left,changed):
        tick()
        if len(cover(edges))>left:
            return
        if edges:
            for i in sorted(edges[0]):
                yield from options(without(edges,i),left-1,changed|{i})
        else:
            for extra in combinations(sorted(set(shifts)-changed),left):
                tick()
                yield sorted(changed.union(extra))

    def assign(y,changes):
        tick()
        if not changes:
            if valid(y,spans,s):
                return y[:]
            return None
        i = changes[0]
        b = chunks[i]
        for x in sorted(range(83),key=lambda x:(x-shifts[i])%125):
            if x==row[i] or y[i-1]==x or (i+1<len(y) and i+1 not in changes and y[i+1]==x):
                continue
            y[i] = x
            if max(route(y[b],s,True))<83:
                out = assign(y,changes[1:])
                if out:
                    return out
        y[i] = shifts[i]
        return None

    try:
        for cost in range(lower,lower+3):
            for changes in options(edges,cost,set()):
                y = [shifts[i] if i in changes else v for i,v in enumerate(row)]
                witness = assign(y,changes)
                if witness:
                    assert valid(witness,spans,s) and witness[:2]==row[:2]
                    assert sum(x!=v for x,v in zip(witness,row))==cost
                    for b in blocks(spans,s):
                        assert route(independent(witness[b],s,True),s,False)==witness[b]
                    return cost,used,sha256(bytes(witness)).hexdigest()
    except Limit:
        pass
    return None,used,None


def tests():
    count = 0
    for s in MENU:
        for x in ([82],[0],[75,82],[0,1],[9,75]):
            n = len(x)
            row = [33,66]+list(x)
            scores = [n+1,n+1]
            for z in product(range(83),repeat=n):
                if max(independent(z,s,True))>82:
                    continue
                d = sum(a!=b for a,b in zip(z,x))
                scores[0] = min(scores[0],d)
                if z[0]!=66 and (n==1 or z[0]!=z[1]):
                    scores[1] = min(scores[1],d)
            edges = cuts(row,[n],s)
            lo = len(cover(edges))
            assert lo==scores[0] and strict(row,[n],s,edges,lo)[0]==scores[1]
            count += 1
        for t in TEXTS[:2]:
            row = [50,66]
            for b in blocks([len(t)],s):
                row.extend(route([CHART.index(c) for c in t[b.start-2:b.stop-2]],s,False))
            assert cuts(row,[len(t)],s)==()
            count += 1
    return count


def main():
    start = perf_counter()
    controls = tests()
    data,sizes = panels()
    result = {}
    for s in MENU:
        if 'S' not in s[3]:
            # Same constraints and same permitted ciphertexts under any column permutation.
            continue
        summary = []
        for row,spans in zip(data,sizes):
            edges = cuts(row,spans,s)
            assert edges==cuts(row,spans,(*s[:3],'-'+s[3][1]))
            lower = len(cover(edges))
            check,fallback = check_lower(row,spans,s)
            assert lower==check
            upper,used,digest = strict(row,spans,s,edges,lower)
            summary.append([lower,upper,used,fallback,digest])
            cover.cache_clear()
        result[' '.join(s)] = summary
        print(s,[a[:2] for a in summary],sum(a[0] for a in summary),flush=True)
    seconds = perf_counter()-start
    print(seconds,controls)
    (OUT/'distance.json').write_text(json.dumps(dict(seconds=seconds,controls=controls,cases=result))+'\n')


if __name__=='__main__':
    main()
