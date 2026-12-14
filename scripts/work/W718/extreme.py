"""Find the sharp upper bias bound by best-first common-sampler subdivision."""
from fractions import Fraction as F
import heapq
from itertools import count
from base import A, P, S, Budget, save, LIMIT, center
from audit import audit, SIZES
from geometry import TRIANGLE, splitter, rational
from simple import recency, intervals, trace


def high(poly):
    return max(F(a+2*b,z) for a,b,z in poly)


def solve(b):
    inv = pow(A,-1,P)
    divide = splitter(P)
    counter = count()
    q = []
    results = {}
    lag = 0
    reach = 0
    def push(poly,x,f,order,last,live,waiting):
        b.check(1)
        heapq.heappush(q,(-high(poly),-next(counter),poly,x,f,order,last,live,waiting))

    push(TRIANGLE,S,0,list(range(83)),[-1]*83,{},0)
    while q:
        bound,_,poly,x,f,order,last,live,waiting = heapq.heappop(q)
        while True:
            base,r = divmod(82*x,P)
            for flag,child in divide(poly,x,P-r):
                split = child is not poly
                if split:
                    push(child,x,f,order.copy(),last.copy(),live.copy(),waiting)
                else:
                    val = base+flag
            if split:
                break
            order.remove(val)
            order.append(val)
            live.pop(last[val],None)
            if waiting>=0:
                live[f] = waiting
            last[val] = f
            live.pop(last[order[0]],None)
            if f-LIMIT in live:
                raise TimeoutError('lag limit')
            f += 1
            reach = max(reach,f)
            sources = [last[i] for i in order[1:3] if last[i] in live]
            if sources:
                lag = max(lag,f-min(sources))
                waiting = 1+max(live[e] for e in sources)
                if waiting not in results:
                    results[waiting] = (-bound,poly,reach)
                    if waiting <= 5 or waiting in SIZES:
                        print('best',waiting,-bound,float(-bound),reach,len(q),b.report(),flush=True)
                    if waiting==82:
                        return results,lag
            else:
                waiting = -1
                if not live:
                    break
            x = x*inv%P
    raise AssertionError('missing known chain')


def witness(c,poly):
    poly = rational(poly)
    pt = center(poly)
    extreme = next((a,b) for a,b in poly if a+2*b==c)
    d = extreme[0].denominator*extreme[1].denominator
    t = F(1,2*P*d)
    near = tuple(x+t*(y-x) for x,y in zip(extreme,pt))
    first,edges,r = recency(near)
    assert first==intervals(near)
    rows = trace(first,edges,r)
    audit(rows[-1]['predecessor'],83,near,rows,True)
    return dict(vertex=list(map(str,extreme)),toward=list(map(str,pt)),t=str(t),
                limit_depth=len(rows),nearby=list(map(str,near)),certificate=rows)


def run():
    b = Budget()
    result,lag = solve(b)
    prior = None
    records = []
    for k,(c,poly,reach) in result.items():
        if prior!=c:
            records.append(dict(from_depth=k,through=k,bound=str(c),max_offset=reach))
        else:
            records[-1].update(through=k,max_offset=reach)
        prior = c
    for row in records:
        if any(row['from_depth']<=k<=row['through'] for k in SIZES):
            c,poly,_ = result[row['through']]
            row['proof'] = witness(c,poly)
            assert row['proof']['limit_depth']>=row['through']
    save('extreme',dict(records=records,max_lag=lag,resources=b.report()))
    print('ranges',[(r['from_depth'],r['through'],r['bound']) for r in records],b.report())


if __name__ == '__main__':
    run()
