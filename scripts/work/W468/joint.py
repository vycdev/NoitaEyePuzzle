"""Simultaneous necessary cuts within each occupied block width."""
from collections import defaultdict
from time import perf_counter
import json
from bounds import ORDERS, layout
from trial import OUT, KEYS, DIGITS, CHART, TEXTS, panels, route


def classes(blocks,pos,slot,live):
    j,r = divmod(pos,3)
    groups = defaultdict(set)
    for i in live[slot]:
        key = tuple(DIGITS[(row[j]-i)%125][ORDERS[i//125][r]] for row in blocks)
        groups[key].add(i)
    return groups


def supports(groups):
    # Represent forbidden digits by bitsets of block occurrences. Only the
    # footprint of troublesome digits matters when testing support.
    def mask(x,threshold):
        return sum((v>=threshold)<<i for i,v in enumerate(x))
    high,mid,lo = groups
    hn = {x:mask(x,3) for x in high if max(x)<4}
    mn = {y:(mask(y,2),mask(y,1)) for y in mid}
    ln = {z:mask(z,3) for z in lo}
    H,M,L = set(),set(),set()
    good = {}
    for a in set(hn.values()):
        for b,c in set(mn.values()):
            if a&b:
                continue
            need = a&c
            if need not in good:
                good[need] = {d for d in ln.values() if not d&need}
            if good[need]:
                H.add(a)
                M.add((b,c))
                L.update(good[need])
    return [{x for x,v in mapping.items() if v in passed}
            for mapping,passed in zip([hn,mn,ln],[H,M,L])]


def replay(blocks,positions,slots,live,removed):
    # Rebuild from integer residues. For every high/middle pair find all low
    # options making the exact rank <=82 in all blocks.
    vectors = []
    for pos,slot,cut in zip(positions,slots,removed):
        j,r = divmod(pos,3)
        table = defaultdict(bool)
        for i in live[slot]:
            div = [25,5,1][ORDERS[i//125][r]]
            vec = tuple(((row[j]-i%125)%(5*div))//div for row in blocks)
            table[vec] |= i in cut
        vectors.append(table)
    high,mid,lo = vectors
    allowed = [[0]*5 for _ in blocks]
    banned = 0
    for bit,(v,invalid) in enumerate(lo.items()):
        banned |= invalid<<bit
        for b,x in enumerate(v):
            for cap in range(x,5):
                allowed[b][cap] |= 1<<bit
    for x,dx in high.items():
        if max(x)>3:
            continue
        limits = [(i,82-25*t) for i,t in enumerate(x) if t==3]
        for y,dy in mid.items():
            ok = (1<<len(lo))-1
            for i,cap in limits:
                bound = cap-5*y[i]
                if bound<0:
                    ok = 0
                    break
                if bound<4:
                    ok &= allowed[i][bound]
            assert not ok or not (dx or dy or ok&banned)


def narrow(row,positions,slots,live):
    # Width one or two can address a single clock more than once.
    def direct(i,r,j):
        return (row[j]-i%125)%125//(25,5,1)[ORDERS[i//125][r]]%5
    terms = {}
    for k in set(slots):
        terms[k] = {i:sum(power*direct(i,p%3,p//3) for p,j,power in zip(positions,slots,(25,5,1)) if j==k)
                    for i in live[k]}
    result = {}
    for k,d in terms.items():
        floor = sum(min(scores.values()) for j,scores in terms.items() if j!=k)
        result[k] = {i for i,v in d.items() if v+floor>82}
    # Independent exhaustive enumeration of the compressed contribution domains.
    for k,d in terms.items():
        others = [set(scores.values()) for j,scores in terms.items() if j!=k]
        for v in {d[i] for i in result[k]}:
            assert all(v+x>=83 for x in (others[0] if others else [0]))
    return result


def joint(packet,w,h,m,right,z):
    live = [set(range(750)) if z is None else set(range(125*z,125*(z+1))) for _ in range(w)]
    groups = defaultdict(list)
    for row in packet:
        groups[len(row)].append(row)
    passes = checked = 0
    while True:
        passes += 1
        size = sum(map(len,live))
        for n,blocks in sorted(groups.items(),reverse=True):
            for c in range(n):
                pos = [t*n+c for t in (h,m,3-h-m)]
                slots = [p//3+right*(w-n) for p in pos]
                if n<3:
                    for row in blocks:
                        for k,cut in narrow(row,pos,slots,live).items():
                            live[k] -= cut
                            checked += bool(cut)
                            if not live[k]:
                                return 'excluded',passes,checked
                    continue
                choices = [classes(blocks,p,j,live) for p,j in zip(pos,slots)]
                good = supports(choices)
                removed = [set().union(*(d[v] for v in d if v not in kept)) for d,kept in zip(choices,good)]
                if any(removed):
                    replay(blocks,pos,slots,live,removed)
                    checked += 1
                    for k,cut in zip(slots,removed):
                        live[k] -= cut
                        if not live[k]:
                            return 'excluded',passes,checked
        if sum(map(len,live))==size:
            return 'unknown',passes,checked


def main():
    start = perf_counter()
    rows,sizes = panels()
    result = {}
    controls = 0
    for label,cases in json.loads((OUT/'tails.json').read_text())['cases'].items():
        k,scope,_ = label.split()
        w = len(KEYS[k])
        packet = layout(rows,sizes,k,scope,False)
        runs = []
        for a,b,h,m,right,stages in cases:
            for z,stage in enumerate(stages):
                if stage!='unknown':
                    continue
                val = joint(packet[a]+packet[b],w,h,m,right,z-1 if z else None)
                runs.append([a,b,h,m,right,z-1,*val])
                print(label,runs[-1],flush=True)
        for right in [0,1]:
            for z in [None,0]:
                samples = []
                for n in [w,w-1,4,2,1]:
                    for text in TEXTS:
                        plain = [CHART.index(v) for v in text[:n]]
                        raw = route(plain,(k,scope,'201','S-'),False)
                        samples.append([(v+ord(KEYS[k][j+right*(w-n)])-65)%125 for j,v in enumerate(raw)])
                assert joint(samples,w,1,2,right,z)[0]=='unknown'
                controls += 1
        result[label] = runs
    seconds = perf_counter()-start
    print(seconds,controls)
    (OUT/'joint.json').write_text(json.dumps(dict(seconds=seconds,controls=controls,cases=result))+'\n')


if __name__=='__main__':
    main()
