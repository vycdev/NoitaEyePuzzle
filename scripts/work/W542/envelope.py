"""Aggregate exact bounds. Never select or export a grille."""
import itertools
import json
import time
from functools import lru_cache

from grille import BASE, KEY, NAMES, OUT, packet, rotate

COUNT = 4**9
ALL = (1<<COUNT)-1


@lru_cache(None)
def membership():
    # One bit per grille. Digit j specifies the starting turn for orbit j.
    sets = {}
    for j,x in enumerate(BASE):
        span = 4**j
        tile = ALL // ((1<<(4*span))-1)
        for k in range(4):
            sets[rotate(x,k)] = (((1<<span)-1)*tile) << (k*span)
    return sets


def scan(bits, direction):
    initial = membership()
    # tails[k] contains all assignments whose current suffix is at least k.
    tails = [ALL]
    clean = ALL
    prefix = 0
    peak = 0
    for p in range(4):
        for i,good in enumerate(bits):
            used = initial[rotate(i,-direction*p)]
            if good:
                tails = [ALL] + [prev | (used & shorter)
                                 for prev,shorter in zip(tails[1:]+[0],tails)]
            else:
                clean &= ~used
                tails = [ALL] + [prev & ~used for prev in tails[1:]]
            while not tails[-1]:
                tails.pop()
            peak = max(peak,len(tails)-1)
            if clean:
                # A clean prefix may be shorter than the best unrestricted suffix.
                while prefix+1<len(tails) and clean & tails[prefix+1]:
                    prefix += 1
    return prefix,len(tails)-1,peak


def envelope(bits):
    return tuple(map(max,zip(scan(bits,1),scan(bits,-1))))


def combine(bounds, sizes):
    peak = tail = 0
    for (a,b,c),n in zip(bounds,sizes):
        peak = max(peak,c,tail+a)
        tail = tail+n if b==n else b
    return peak


def blocks():
    for name,w in zip(NAMES,packet()[2]):
        mask = [(c-KEY[i%8])%83 < 30 for i,c in enumerate(w)]
        yield name,[mask[j:j+36] for j in range(0,len(w),36)]


def run():
    t = time.perf_counter()
    for n in range(1,37):
        assert envelope([False]*n)==(0,0,0)
        assert envelope([True]*n)==(n,n,n)
    assert combine([(2,3,3),(4,4,4),(1,2,2)],[8,4,6])==8
    data = {}
    for name,parts in blocks():
        bounds = [envelope(part) for part in parts]
        counts = [sum(part) for part in parts]
        sizes = list(map(len,parts))
        data[name] = dict(sizes=sizes,good=counts,local=bounds,
                          grille=combine(bounds,sizes),
                          arbitrary=combine([(g,g,g) for g in counts],sizes))
        print(name,data[name])
    result = dict(panels=data,seconds=time.perf_counter()-t)
    print(result['seconds'])
    (OUT/'bounds.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    run()
