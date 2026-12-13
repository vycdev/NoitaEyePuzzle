"""Partial FIFO sensitivity under fixed final slots, exact rational grid."""
from conditional import *
from fractions import Fraction

def biased(rel,q):
    numerator,denominator = q.numerator,q.denominator
    @lru_cache(None)
    def rec(state):
        if not state:
            return [1]
        b = state.count(0)
        assert b
        a = [0]*(1+len(state)*(len(state)-1)//2)
        down = tuple(max(s-1,0) for s in state)
        for j,s in enumerate(state):
            if s:
                continue
            weight = denominator-numerator+(numerator*b if state.index(0)==j else 0)
            for k,t in enumerate(rec(down[:j]+down[j+1:])):
                a[j+k] += weight*t
        return a
    poly = rec(rel)
    assert sum(poly)==volume(rel,-1)*denominator**len(rel)
    return poly

def pooled(rels,q):
    a = [1]
    for rel in rels:
        a = convolve(a,biased(rel,q))
    return a

def observed(x,spans):
    counts = Counter()
    wins = 0
    seq = []
    for p,l,h in spans:
        v = visits(x[p][l:h])
        slots = sorted(q[-1] for q in v.values())
        for s in slots:
            eligible = [a for a,z in v.items() if z[-2]+1<s<=z[-1]]
            counts[len(eligible)] += 1
            if len(eligible)>1:
                wins += int(eligible[0]==x[p][l+s])
                seq.append(len(eligible))
    return counts,wins,seq

def simulate(rels,q,case):
    r = rng('dose-'+str(q),case)
    total = 0
    for rel in rels:
        order = []
        for j in range(len(rel)):
            available = [i for i,t in enumerate(rel) if t<=j and i not in order]
            order.append(available[0] if r.random()<q else r.choice(available))
        total += sum(i>j for i,j in combinations(order,2))
    return total

def main():
    start = time.perf_counter()
    x,_,spans = setup()
    prior = json.loads((OUT/'conditional.json').read_text())
    rels = []
    for p,l,h in spans:
        rel,ban = framing(x[p],l,h)
        assert ban<0
        rels.append(rel)
    counts,wins,seq = observed(x,spans)
    out = dict(choices=counts,wins=wins,opportunities=len(seq),grid=[])
    n = prior['all']['obs']
    base = prior['coefficients']
    crit = max(i for i in range(len(base)) if sum(base[:i+1])*20<=sum(base))
    out['critical'] = crit
    for pct in [0,5,10,20,25,33,50,75,100]:
        q = Fraction(pct,100)
        poly = pooled(rels,q)
        if not pct:
            assert poly==base
        if pct==100:
            assert poly[simulate(rels,1,0)]==sum(poly)
        a = [1]
        for b in seq:
            a = convolve(a,[(q.denominator-q.numerator)*(b-1),
                            q.denominator+q.numerator*(b-1)])
        rec = dict(percent=pct,mean=sum(i*t for i,t in enumerate(poly))/sum(poly),
                   power=sum(poly[:crit+1])/sum(poly),ge=sum(poly[n:])/sum(poly),
                   mean_first=sum(i*t for i,t in enumerate(a))/sum(a),
                   le_first=sum(a[:wins+1])/sum(a))
        if 0<pct<100:
            vals = [simulate(rels,q,j) for j in range(2000)]
            rec.update(sim_mean=statistics.mean(vals),sim_power=sum(t<=crit for t in vals)/len(vals))
        print(rec,flush=True)
        out['grid'].append(rec)
    lo,hi = Fraction(0),Fraction(1)
    for _ in range(14):
        mid = (lo+hi)/2
        poly = pooled(rels,mid)
        if 20*sum(poly[n:])>sum(poly):
            lo = mid
        else:
            hi = mid
    out.update(bracket=[float(lo),float(hi)],seconds=time.perf_counter()-start)
    print(out['bracket'],counts,wins,crit)
    (OUT/'dose.json').write_text(json.dumps(out,indent=2)+'\n')

if __name__=='__main__':
    main()
