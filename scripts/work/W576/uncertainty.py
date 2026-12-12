"""Finite conditional bounds on changing the reference banks, holding packets fixed."""
from distribution import *
from statistics import fmean

def limits(x,n):
    # For 0<=X<=1 the mgf is bounded by the endpoint Bernoulli mgf.
    level=math.log(2*48*5/.01)/n
    def solve(edge):
        a,b=x,edge
        for _ in range(60):
            y=(a+b)/2
            if y==x or y==edge:break
            kl=(x*math.log(x/y) if x else 0)+((1-x)*math.log((1-x)/(1-y)) if x!=1 else 0)
            if kl>level:b=y
            else:a=y
        return b
    return [solve(0.),solve(1.)]

def binom(n,k,p):
    return min(1.,math.fsum(math.comb(n,i)*p**i*(1-p)**(n-i) for i in range(k+1)))

def assess(rc,survival,n=None):
    s=ratio(rc)
    mm=(75,100,125,150)
    targets=[s]+[s-9*(1-s)/m for m in mm]
    p=list(map(survival,targets))
    bounds=[limits(x,n) if n else [x,x] for x in p]
    rank=[binom(199,9,t) for t in reversed(bounds[0])]
    failure=min(binom(199,m-1,1-v[1]) for m,v in zip(mm,bounds[1:]))
    return dict(rc=rc,p=p[0],p_interval=bounds[0],rank=rank,mean_risk=failure,
                call=[max(0.,rank[0]-failure),rank[1]])

def batch(rows,pos):
    passed=[]
    for j in range(2):
        z=[1.]
        for row in rows:
            p=row['call'][j if pos else 1-j]
            z=[a*(1-p)+b*p for a,b in zip(z+[0.],[0.]+z)]
        passed.append(sum(z[18:] if pos else z[:3]))
    return passed

def main():
    start=time.monotonic()
    x,_,runs=old.load()
    draw=old.n_sampler(x,runs)
    ends=[e for _,e in rows()]
    cal=json.loads((OUT/'controls.json').read_text())
    out={a:[] for a in ('sparsepos','sparseneg','hubpos','hubneg')}
    checks=[]
    for i in range(25):
        seq=packet(x,runs) if i==24 else draw(rng('N',i))
        data=json.loads((TMP/f'orders{i}.json').read_text())
        a=hist(data)
        del data['hist']
        checks.append(data)
        parts=[]
        for j,(s,e) in enumerate(zip(seq,ends)):
            if j==11:continue
            size=support.count(s)
            h=Counter(quadruples(t,e) for t in support.trails(s)) if size<=5000 else native(s,e)[0]
            assert sum(h.values())==size
            parts.append(h)
        b=convolve(parts)
        total=sum(b.values())*sum(a.values())
        def survival(u):
            return tail(b,a,(u.denominator+u.numerator,u.denominator-u.numerator))/total
        if i==24:
            actual=survival(Fraction(-13,291))
            truth=hist(json.loads((OUT/'w3_0.json').read_text()))+hist(json.loads((OUT/'w3_1.json').read_text()))
            assert set(a)<=set(truth)
            eye=dict(p=actual,seen=len(a),tail_w3=sum(v for (r,c),v in a.items() if r*93>=c*69)/sum(a.values()))
        else:
            for arm in ('sparsepos','sparseneg'):
                out[arm].append(assess(cal[arm][i]['rc'],survival,data['n']))
        print(i,time.monotonic()-start,flush=True)
    groups=[3*((len(s)-1)//12) for s,end in rows()]
    q=sum(groups)
    masses=Counter()
    for (a,b),m in joint(groups).items():
        c=b-2*q
        r=(a-2*c)//3
        if r+c:masses[ratio((r,c))]+=m
    keys=sorted(masses)
    sums=[0]+list(accumulate(masses[t] for t in keys))
    def surv(t):
        return (sums[-1]-sums[bisect_left(keys,t)])/sums[-1]
    for arm in ('hubpos','hubneg'):
        out[arm]=[assess(z['rc'],surv) for z in cal[arm]]
    rates={k:batch(v,k.endswith('pos')) for k,v in out.items()}
    combined=[math.prod(v[j] for v in rates.values()) for j in range(2)]
    out.update(checks=checks,eye=eye,rates=rates,combined=combined,empty_bound=48*199/(sums[-1]+1),
               seconds=time.monotonic()-start)
    print(eye,rates,combined,out['seconds'])
    save('uncertainty',out)

if __name__=='__main__':main()
