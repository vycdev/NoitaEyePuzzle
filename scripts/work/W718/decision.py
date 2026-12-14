"""Small exact decision rule for W718: individual sampled values, no deck inference."""
from fractions import Fraction as F
import json
from math import gcd

from base import A, P, S, OUT, Budget, clip, area, center, save, sampler
from audit import audit
from certify import inside
from simple import recency, trace
from region import convex


def member(a,b,components):
    a,b = F(a),F(b)
    if a<0 or b<0 or a+b>1:
        return False
    read = sampler(83,(a,b))
    return any(all(read(S*pow(A,-d,P)%P)==j for d,j in c['tests']) for c in components)


def decompose(edges):
    nxt = {(a,b):(x,y) for a,b,x,y in edges}
    assert len(nxt)==len(edges) and set(nxt)==set(nxt.values())
    pieces = []
    while nxt:
        v = min(nxt)
        poly = []
        while v in nxt:
            poly.append(v)
            v = nxt.pop(v)
        assert v==poly[0] and poly==convex(poly)
        pieces.append(poly)
    return pieces


def separate(x,line,edge,all_tests,boundary):
    a,b,c,d = edge
    for t in range(2,100):
        u,v = a+(c-a)/t,b+(d-b)/t
        D = u.denominator
        period = P*D//gcd(82*D+u.numerator,P*D)
        if period>=P:
            break
    assert period>=P and u*x+v*P==line
    D *= v.denominator//gcd(D,v.denominator)
    delta = F(1,2*P*D)
    pts = [(u,v-delta),(u,v),(u,v+delta)]
    assert v>delta and u+v+delta<1
    decisions = []
    examples = []
    raw = []
    for pt in pts:
        answer = inside(boundary,*pt)
        assert member(*pt,all_tests)==answer
        first,e,r = recency(pt)
        assert (len(first)==82)==answer
        decisions.append(answer)
        examples.append(len(first))
        read = sampler(83,pt)
        raw.append([read(S*pow(A,-k,P)%P) for k in range(28604)])
        if answer:
            rows = trace(first,e,r)
            audit(rows[-1]['predecessor'],83,pt,rows,True)
    assert decisions[0]!=decisions[1]==decisions[2]
    assert raw[1]==raw[2]
    changed = [j for j,(lo,hi) in enumerate(zip(*raw[:2])) if lo!=hi]
    assert len(changed)==1 and S*pow(A,-changed[0],P)%P==x
    return dict(lag=changed[0],a=str(u),b=str(v),shift=str(delta),depths=examples)


def run():
    b = Budget()
    ref = json.loads((OUT/'support.json').read_text())
    edges = [tuple(map(F,v)) for v in ref['edges']]
    polys = decompose(edges)
    complete = []
    inverse = {S*pow(A,-i,P)%P:i for i in range(28604)}
    checks = []
    forms = []
    for poly in polys:
        candidate = [(F(0),F(0)),(F(1),F(0)),(F(0),F(1))]
        tests = []
        for (u,v),(a,c) in zip(poly,poly[1:]+poly[:1]):
            if u==a or v==c:
                assert u==a==0 or v==c==0
                continue
            x = P*(v-c)/(a-u)
            assert x.denominator==1
            x = int(x)
            q,r = divmod(82*x,P)
            assert x*u+P*v==P-r
            high = a>u
            tests.append([inverse[x],q+int(high)])
            candidate = clip(candidate,(x,P,P-r),high)
            forms.append((x,P-r,(u,v,a,c)))
        assert convex(candidate)==poly
        pt = center(poly)
        depth,e,reach = recency(pt)
        rows = trace(depth,e,reach)
        assert len(rows)==82
        physical = audit(rows[-1]['predecessor'],83,pt,rows,True)
        complete.append(dict(tests=sorted(tests),area=str(2*area(poly)),
                             interior=list(map(str,pt)),replay=physical))
    for x,line,edge in forms:
        checks.append(separate(x,line,edge,complete,edges))
        b.check()
    observed = sorted({v['lag'] for v in checks})
    assert sum(F(z['area']) for z in complete)==F(json.loads((OUT/'coverage.json').read_text())['coverage']['82'])
    save('decision',dict(components=complete,essential=observed,checks=checks,resources=b.report()))
    print([x['tests'] for x in complete],observed,b.report())


if __name__ == '__main__':
    run()
