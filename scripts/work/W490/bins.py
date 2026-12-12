"""Finite-resolution bound on any top-one selector, including gap rules."""
from array import array
from collections import Counter
import json
import math
from design import G,R,books,pin,save

SCALES = (1000,10000,100000)
N = 200000
BUDGET = 1/(32*100)


def counts(scores,scale):
    hist = Counter(math.floor(x*scale) for x in scores)
    independent = Counter()
    for x in scores:
        a,b = x.as_integer_ratio()
        independent[a*scale//b] += 1
    assert independent==hist
    return hist


def naturals(rows,model):
    values = []
    error = 0.
    for s in rows[30:]:
        seen = model['logs']
        logs = [seen.get(s[j:j+5],model['rare'].get(s[j:j+4],model['default']))
                for j in range(len(s)-4)]
        total = math.fsum(logs[:1023])
        for i in range(len(s)-1026):
            if i:
                total += logs[i+1022]-logs[i-1]
            if i==0 or s[i-1]==' ':
                x = math.fsum(logs[i:i+1023])/1023
                error = max(error,abs(x-total/1023))
                assert math.floor(x*100000)==math.floor(total/1023*100000)
                values.append(x)
    return values,error


def lower(c,alpha):
    if not c:
        return 0.
    lo,hi = 0.,float(c)
    for _ in range(75):
        mid = (lo+hi)/2
        if c*math.log(mid/c)+c-mid<math.log(alpha):
            lo = mid
        else:
            hi = mid
    lo *= 1-1e-10
    assert math.exp(c*math.log(lo/c)+c-lo)<=alpha
    return lo/N


def bound(p,d,limits):
    total = sum(p.values())
    pairs = [(v/total,limits[d[k]]) for k,v in p.items()]
    ratios = sorted(((u/v,u,v) for u,v in pairs if v),reverse=True)
    # Primal. Each bin gets average conditional probability of selecting
    # its slot in [0,1]. Spend decoy probability budget greedily.
    benefit = [u for u,v in pairs if not v]
    free = sum(benefit)
    budget = BUDGET
    lam = 0.
    for r,u,v in ratios:
        if v>budget:
            benefit.append(r*budget)
            lam = r
            break
        budget -= v
        benefit.append(u)
    best = math.fsum(benefit)
    # Dual. Check nonpositive left slope and nonnegative right slope.
    dual = lam*BUDGET+math.fsum(max(0,u-lam*v) for u,v in pairs)
    assert abs(best-dual)<1e-11
    assert math.fsum(v for r,u,v in ratios if r>lam)<=BUDGET+1e-12
    assert not lam or math.fsum(v for r,u,v in ratios if r>=lam)>=BUDGET-1e-12
    return dict(bound=dual,primal=best,lam=lam,free=free,bins=len(p))


def main():
    assert pin(G/'table.json')==json.loads((R/'freeze.json').read_text())['table']
    models = json.loads((G/'table.json').read_text())
    hist = {}
    out = {}
    for lang in ('EN','FI'):
        xs,err = naturals(books(lang),models[lang])
        out[lang+'_error'] = err
        for scale in SCALES:
            hist[lang,scale] = counts(xs,scale)
    multiplicity = 2*sum(map(len,hist.values()))
    out['tests'] = multiplicity
    limits = {}
    for cell in ('EN2','EN3','FI2','FI3'):
        path = G/(cell+'.bin')
        assert pin(path)==json.loads((R/(cell+'.json')).read_text())['pin']
        bank = array('d',path.read_bytes())
        assert len(bank)==N
        out[cell] = {}
        for scale in SCALES:
            p = hist[cell[:2],scale]
            d = counts(bank,scale)
            for c in set(d[k] for k in p)-limits.keys():
                limits[c] = lower(c,.05/multiplicity)
            out[cell][scale] = bound(p,d,limits)
        print(cell,out[cell],flush=True)
    save(R/'bins.json',out)


if __name__=='__main__':
    main()
