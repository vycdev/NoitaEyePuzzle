"""Forward witnesses for every predecessor distance and boundary checks."""
from fractions import Fraction as F
import json


from base import A, P, S, OUT, Budget, save, digest, sampler, forward
from audit import audit, SIZES
from simple import recency


def inside(edges,a,b):
    if min(a,b)<0 or a+b>1:
        return False
    # Vertical ray from below. At a vertex the high side is favoured,
    # equivalently move up infinitesimally, then to the right a smaller amount.
    winding = 0
    for u,v,x,y in edges:
        if min(u,x)<=a<max(u,x):
            z = v+(y-v)*(a-u)/(x-u)
            if z<=b:
                winding += 1 if x>u else -1
    assert winding in (0,1)
    return bool(winding)


def check_edges(edges):
    spec = json.loads((OUT/'axes.json').read_text())['results']
    corner = set()
    for a,b,x,y in edges:
        corner.add((a,b))
        corner.add((x,y))
        corner.add(((a+x)/2,(b+y)/2))
    bounds = []
    for axis in ('a','b'):
        pts = [(a,b) for a,b in corner if (b if axis=='a' else a)==0]
        l,r = map(F,spec[axis]['coverage']['free:82']['intervals'][0])
        assert min(a+b for a,b in pts)==l and max(a+b for a,b in pts)==r
        for a,b in pts:
            assert inside(edges,a,b)==(l<=a+b<r)
        bounds.append([str(l),str(r)])
    sup = F(json.loads((OUT/'extreme.json').read_text())['records'][-1]['bound'])
    assert max(a+2*b for a,b in corner)==sup
    probes = corner | {(F(i,d),F(j,d)) for d in range(1,17)
                       for i in range(d+1) for j in range(d-i+1)}
    positive = 0
    for a,b in probes:
        viable = inside(edges,a,b)
        depths = recency((a,b))[0]
        assert viable == (len(depths)==82) == (len(depths)>=5)
        positive += viable
    for _,_,d,i,j,*_ in json.loads((OUT/'grid_check.json').read_text())['rows']:
        assert inside(edges,F(i,d),F(j,d))
    return dict(boundary_points=len(corner),probes=len(probes),accepted=positive,axes=bounds)


def recover(k,start,end,pt,raw,tail,b):
    read = sampler(83,pt)
    # Store both candidate predecessor edges per length. An arbitrary hold
    # exists for either rank. Index zero is the target state S.
    reach = [1]
    choices = [None]
    last = [-1]*83
    order = list(range(83))
    for f in range(1,end+1):
        j = read(raw[f-1])
        order.remove(j)
        order.append(j)
        last[j] = f-1
        e,d = last[order[2]],last[order[1]]
        choices.append(((e,order[0]),(d,j)))
        reach.append((((reach[e] if e>=0 else 0)|(reach[d] if d>=0 else 0))<<1)&((1<<(k+1))-1))
    edges = {}
    verified = {(0,0)}
    maximum = 0
    visits = 0
    for dist in range(start,end+1):
        assert (reach[dist]>>k)&1
        f = dist
        path = []
        rows = []
        for rank in reversed(range(1,k+1)):
            if (rank,f) in verified and dist not in (start,end):
                break
            for e,h in choices[f]:
                if e>=0 and reach[e]>>(rank-1)&1:
                    break
            else:
                raise AssertionError('missing edge')
            key = (f,e,h)
            if key not in edges:
                y,length,row = forward(raw[f],83,pt,1,h)
                assert length==f-e and y==raw[e] and sorted(row)==[j for j in range(83) if j!=h]
                edges[key] = bytes(row)
                maximum = max(maximum,length)
            path.append((rank,f))
            rows.append(dict(length=f-e,hold=h,predecessor=raw[f]))
            f = e
            visits += 1
        else:
            assert f==0
        verified.update(path)
        # Regenerate all nine swaps for each requested start.
        x = raw[dist]*pow(A,dist,P)%P
        pack = list(range(83))
        for i in range(82,73,-1):
            x = A*x%P
            j = (i*x+P//2)//P
            pack[i],pack[j] = pack[j],pack[i]
        assert x==1465118639 and pack[74:]==tail
        if dist in (start,end):
            audit(raw[dist],83,pt,rows[::-1],True)
    b.check()
    return dict(k=k,first=start,last=end,checked_edges=len(edges),max_draws=maximum,
                uncached_steps=visits,order_digest=digest([str(key)+row.hex() for key,row in edges.items()]))


def main():
    b = Budget()
    s = json.loads((OUT/'support.json').read_text())
    alt = json.loads((OUT/'support_check.json').read_text())
    assert s['coverage']==alt['coverage'] and s['edges']==alt['edges']
    edges = [tuple(map(F,v)) for v in s['edges']]
    tests = check_edges(edges)
    raw = [S*pow(A,-k,P)%P for k in range(30000)]
    tail = json.loads((OUT/'relax.json').read_text())['check']['c0']
    checks = []
    for k,start,end,pt in s['examples']:
        assert inside(edges,*map(F,pt))
        trial = recover(k,start,end,tuple(map(F,pt)),raw,tail,b)
        checks.append(trial)
        print(k,start,end,trial['checked_edges'],b.report(),flush=True)
    for k in SIZES:
        lengths = [x for trial in checks if trial['k']==k for x in range(trial['first'],trial['last']+1)]
        assert lengths==[x for start,end in s['coverage'][str(k)]['union'] for x in range(start,end+1)]
    save('certify',dict(boundary=tests,checks=checks,resources=b.report()))
    print(tests,b.report())


if __name__ == '__main__':
    main()
