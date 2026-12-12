"""Sensitivity checks, not a second decision rule."""
import itertools as it
import json
import time
from collections import Counter
from functools import lru_cache

import echo as e
from splits import HEADERS, lcp

ABC = ['001','123','243']


def deficit(cells):
    flat = ''.join(cells)
    d = sum((Counter(e.TARGET)-Counter(flat)).values())
    # Match nine selected digits to nine target positions, sorted to check
    # feasibility and maximizing common subsequence for the edit bound.
    want = sorted(e.TARGET)
    def missed(s):
        avail = sorted(s)
        missing = 0
        for x in want:
            if x in avail:
                avail.remove(x)
            else:
                missing += 1
        return missing
    assert min(map(missed,it.combinations(flat,9))) == d
    return d


def four(cells):
    n = 0
    for triple in it.permutations(cells,3):
        ways = 1
        for s,w in zip(triple,ABC):
            ways *= sum(''.join(p)==w for p in it.permutations(s))
        assert bool(ways)==all(sorted(a)==sorted(b) for a,b in zip(triple,ABC))
        n += ways
    return dict(cells=cells,whole_hits=n,missing=deficit(cells))


def rescue(body):
    out = []
    for x,y in e.NAMED:
        a,b = body[x],body[y]
        i = lcp(a,b)
        cases = dict(first=four(a[:2]+b[:2]),local=four(a[i-1:i+1]+b[i-1:i+1]))
        for k in (2,4,5,9,20,24):
            cases['root+'+str(k)] = four(a[:2]+[a[k],b[k]])
        cases['actual_missing'] = deficit(a[:2]+[b[5]])
        out.append(cases)
    keep = []
    for perm in it.permutations('01234'):
        for seq in [(1,0),(0,1)]:
            ok = []
            for x,y in e.NAMED:
                cells = [body[x][i] for i in seq]+[body[y][5]]
                ok.append(all(sorted(perm[int(i)] for i in c)==sorted(w) for c,w in zip(cells,ABC)))
            if ok[0]:
                keep.append([perm,seq,ok])
    assert four(ABC+['000'])['whole_hits']>0
    assert four(['010','231','222','434'])['missing']==0
    return out,keep


def dedup(body):
    # All pair keys map injectively to coordinates. Swapping the two
    # equal recipes leaves the same unordered set of three pair keys.
    def hit(pair,orders):
        return int(e.read(body,e.coords(pair,orders,e.CONV[0]))==e.TARGET)
    scores = {(p,o):hit(p,o) for p in e.PAIRS for o in e.FREE}
    result = Counter()
    r,s = e.RECIPES[0][0],e.RECIPES[1][0]
    for i,j,k,l,m,n in it.permutations(e.P,6):
        a,b,c = (i,j),(k,l),(m,n)
        part = scores[a,r]+scores[b,s]
        for o in e.FREE:
            if (o==r and c<a) or (o==s and c<b):
                continue
            result[part+scores[c,o]] += 1
    return result


@lru_cache(None)
def pack(edges):
    masks = {(1<<x)|(1<<y) for x,y in edges}
    used = {0}
    for size in (1,2,3):
        used = {u|m for u in used for m in masks if not u&m}
        if not used:
            return size-1
    return 3


def score(body,k):
    exits = [row[k] for row in body]
    free = tuple((x,y) for x,y in e.PAIRS if sorted(exits[y])==list('234'))
    fixed = tuple((x,y) for x,y in e.PAIRS
                  if e.read(body,e.coords((x,y),(HEADERS[x],HEADERS[y]),('10',k,'direct')))==e.TARGET)
    generous,table = pack(free),pack(fixed)
    assert generous==min(3,sum(set(s)==set('234') for s in exits))
    assert table==int(any(y!=2 and ''.join(s[int(i)] for i in HEADERS[y])=='243'
                          for y,s in enumerate(exits)))
    return generous,table


def main():
    start = time.perf_counter()
    body = e.inputs()
    out,keep = rescue(body)
    hist = {name:[Counter(),Counter()] for name in ('filtered','unfiltered')}
    for case in range(999):
        sample,_ = e.packet(body,case)
        raw = score(sample,5)
        if sample[3][5]=='234':
            selected = raw
        elif sample[3][4]=='234':
            selected = score(sample,4)
        else:
            selected = (0,0)
        for i in range(2):
            hist['filtered'][i][selected[i]] += 1
            hist['unfiltered'][i][raw[i]] += 1
    report = dict(rescue=out,renamings=keep,dedup=dedup(body),eye=score(body,5),hist=hist,
                  seconds=time.perf_counter()-start)
    (e.OUT/'bounds.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)


if __name__=='__main__':
    main()
