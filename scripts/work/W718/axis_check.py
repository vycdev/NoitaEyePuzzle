"""One-parameter independent window inversion, with every changing tie included."""
from collections import defaultdict
from fractions import Fraction as F
import json

from base import A, P, S, OUT, Budget, save
from audit import audit, SIZES
from simple import recency, trace


def windows(data,e,memo):
    if e in memo:
        tgt,choices = memo[e]
        if data[e:e+len(tgt)]==tgt:
            return len(tgt)+e,choices
    j = data[e]
    stop = data.find(j,e+1,min(e+4097,len(data)))
    if stop<0:
        stop = min(e+4097,len(data))
    choices = ((),(),())
    if stop-e>=81:
        # Direct last occurrence before terminal in the actual chronology.
        first = {}
        for f in range(stop-1,e,-1):
            first[data[f]] = f
        if len(first)==82:
            stop = min(stop,max(first.values())+1)
        if len(first)>=80:
            def interval(h):
                if h==j:
                    return ()
                hits = sorted(x for v,x in first.items() if h!=v)
                if len(hits)<80:
                    return ()
                target = 81 if h is None else 80
                hi = hits[target] if len(hits)>target else stop
                return range(hits[79]+1,hi+1)
            choices = tuple(interval(h) for h in (None,22,82))
            # If every other raw label occurs, only the first occurrence of
            # the last missing label (inclusive as predecessor) can matter.
            if len(first)==82:
                stop = max(first.values())
    if stop>=len(data) or stop-e>4096:
        raise TimeoutError('window span')
    memo[e] = (bytes(data[e:stop+1]),choices)
    return stop+1,choices


def checked(data,memo,axis,start,samples):
    seen = {}
    high = 0
    best = []
    for option in range(3):
        prev = {0}
        for depth in range(1,83):
            now = set()
            for e in prev:
                if e not in seen:
                    limit,seen[e] = windows(data,e,memo)
                    high = max(high,limit)
                now.update(seen[e][option])
            if not now:
                break
            if depth==82 and option not in samples:
                pt = (start,0) if axis=='a' else (0,start)
                if not option:
                    rows = trace(*recency(pt))
                else:
                    h = (22,82)[option-1]
                    rows = []
                    f = min(now)
                    for i in range(82):
                        labels = {h}
                        origin = f
                        while len(labels)<82:
                            f -= 1
                            labels.add(data[f])
                        rows.append(dict(length=origin-f,hold=h,predecessor=S*pow(A,-origin,P)%P))
                    assert f==0
                    rows.reverse()
                assert len(rows)==82
                samples[option]=dict(point=list(map(str,pt)),
                    replay=audit(rows[-1]['predecessor'],83,pt,rows,True))
            prev = now
        best.append(depth if now else depth-1)
    return high,best


def axis_check(axis,b,expected):
    xs = [S*pow(A,-i,P)%P for i in range(36000)]
    data = bytearray(82*x//P for x in xs)
    changes = defaultdict(list)
    for i,x in enumerate(xs):
        a = F((data[i]+1)*P-82*x,x if axis=='a' else P)
        if a<1:
            changes[a].append(i)
    memo,samples = {},{}
    limit = len(xs)
    count = 0
    for start in [F(0)]+sorted(changes):
        for i in changes[start]:
            data[i] += 1
        if start and min(changes[start])>=limit:
            continue
        limit,best = checked(data,memo,axis,start,samples)
        b.check(1)
        count += 1
        if count%500==0:
            print(axis,count,float(start),b.report(),flush=True)
        for option,key in enumerate(('free','hold22','hold82')):
            for k in SIZES:
                ranges = expected[key+':'+str(k)]['intervals']
                present = any(F(lo)<=start<F(hi) for lo,hi in ranges)
                assert present == (best[option]>=k),(axis,option,k,start,best)
    assert all(F(a) in changes or F(a) in (0,1) for v in expected.values() for r in v['intervals'] for a in r)
    return dict(cuts=len(changes),examined=count,examples=samples)


if __name__ == '__main__':
    b = Budget()
    ref = json.loads((OUT/'axes.json').read_text())['results']
    tests = {key:axis_check(key,b,v['coverage']) for key,v in ref.items()}
    save('axis_check',dict(tests=tests,resources=b.report()))
    print('matched',b.report())
