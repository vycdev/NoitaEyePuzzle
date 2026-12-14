"""Follow-up D. Compare random higher-context twins with the C witnesses."""
from collections import Counter
import json
from math import factorial, fsum, log, prod, sqrt
from statistics import median
import sys
import time
import audit665 as audit
import primary as p
from exchange import grams, nonunique

sys.path[:0] = ['scripts/work/W089','scripts/work/W550']
from context_types import type_size
from support import det, trails


def support_size(path):
    # Independent route: strip deterministic exits before taking a
    # fraction-free determinant. Root has no exit in the arborescence.
    out = {v:Counter() for v in set(path)}
    root = path[-1]
    for a,b in zip(path,path[1:]):
        out[a][b] += 1
    base = 1
    divisor = 1
    active = []
    for a,h in out.items():
        d = sum(h.values())
        base *= factorial(d-int(a!=root))
        divisor *= prod(factorial(e) for e in h.values())
        if a!=root:
            if len(h)>1:
                active.append(a)
            else:
                base *= d
    active.sort()
    mat = []
    for a in active:
        edges = Counter()
        for b,w in out[a].items():
            while b!=root and len(out[b])==1:
                b = next(iter(out[b]))
            edges[b] += w
        mat.append([(a==b)*sum(edges.values())-edges[b] for b in active])
    ans,rem = divmod(base*det(mat),divisor)
    assert rem==0 and ans>0
    return ans


def size(x,d):
    v = grams(x,d)
    n = type_size(Counter(grams(x,d+1)),v[-1])
    assert n==support_size(v) and (n>1)==nonunique(v)
    return n


def one(n,i,x,tables):
    T,Q = size(x,2),size(x,3)
    assert T>=Q
    path = grams(x,2)
    if T<=1024:
        walks = trails(path)
        draws = T
    else:
        sampler = p.samples.EulerSampler(path)
        r = p.rng(f'triples-{n}',i)
        draws = 256
        walks = (sampler.draw(r) for _ in range(draws))
    hist = Counter(grams(x,4))
    src = audit.rational(x,tables)
    seen = set()
    win = tie = same = far = far2 = qtie = total = 0
    for walk in walks:
        y = path[0]+''.join(v[-1] for v in walk[1:])
        assert x[:2]==y[:2] and x[-2:]==y[-2:]
        val = audit.rational(y,tables)
        total += 1
        win += val<src
        tie += val==src
        same += y==x
        if sum(a!=b for a,b in zip(x,y))*4>=n:
            far += 1
            far2 += (val<src)*2+(val==src)
        if val==src:
            qtie += Counter(grams(y,4))==hist
        if T<=1024:
            assert sorted(grams(x,3))==sorted(grams(y,3))
            seen.add(y)
    assert total==draws
    if T<=1024:
        assert len(seen)==T and same==1 and qtie==Q
    return dict(T=T,Q=Q,draws=draws,win=win,tie=tie,same=same,far=far,far2=far2,qtie=qtie)


def summary(n,rows):
    def avg(f):
        return fsum(f(row) for row in rows)/len(rows)
    def rate(k):
        return avg(lambda row:row[k]/row['draws'])
    m = sum(r['T']>1024 for r in rows)
    # Use primary's cluster schedule, averaging the estimates per window.
    v = [(r['rid'],[(2*r['win']+r['tie'])/r['draws']]) for r in rows]
    score = p.summarize(v,n,['win'])['win']
    w = rate('win')+.5*rate('tie')
    assert abs(score['rate']-w)<1e-12
    return dict(sampled=m,walks=sum(r['draws'] for r in rows),
                singletons=sum(r['T']==1 for r in rows),
                median_T=median(r['T'] for r in rows),max_T=max(r['T'] for r in rows),
                identity=avg(lambda r:1/r['T']),four=avg(lambda r:r['Q']/r['T']),
                seen_identity=rate('same'),seen_four=rate('qtie'),seen_ties=rate('tie'),
                half_wins=w,ci=score['ci'],mc=sqrt(log(160)*m/(2*256**3)),
                changed=1-rate('same'),changed_win=(w-.5*rate('same'))/(1-rate('same')),
                far=rate('far'),far_win=.5*rate('far2')/rate('far'))


def main():
    before = time.process_time()
    book = audit.parse()
    tables = audit.model(book)
    for n in p.N:
        rows = []
        pairs = json.loads((p.BULK/f'pairs{n}.json').read_text())
        for i,(r,s,*_) in enumerate(pairs):
            if time.process_time()-before>900:
                raise TimeoutError('Unfinished lengths UNKNOWN')
            row = one(n,i,book[r][s:s+n],tables)
            rows.append(dict(rid=r,start=s,**row))
        report = summary(n,rows)
        p.save(p.OUT/f'triples{n}.json',dict(report=report,rows=rows))
        print(n,report,'CPU cumulative',time.process_time()-before,flush=True)


if __name__ == '__main__':
    main()
