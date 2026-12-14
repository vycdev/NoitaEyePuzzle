"""Simultaneous conditional sensitivity bands on the unfinished W3 laws."""
from trial663 import Counter, detail, inputs, gaps, math, time, save, OUT, json, old, rng
from power663 import oracle


def band(n,k,cut):
    # For p below p_hat, upper sampling tail <= exp(-n KL(p_hat||p)).
    # Above p_hat use the lower sampling tail instead.
    if not k:return 0.,-math.expm1(-cut/n)+1e-13
    if k==n:return math.exp(-cut/n)-1e-13,1.
    x=k/n
    ends=[]
    for edge in (0.,1.):
        inside=x
        outside=edge
        for _ in range(48):
            p=(inside+outside)/2
            if p==outside or p==inside:break
            kl=k*math.log(x/p)+(n-k)*math.log((1-x)/(1-p))
            if kl>cut:outside=p
            else:inside=p
        ends.append(outside)
    return max(0,ends[0]-1e-13),min(1,ends[1]+1e-13)


def limits(pairs):
    # If U<=lower_i, the winner is among the first i levels, hence
    # its inclusive tail is at most upper_i. Reverse for U>upper_(i-1).
    def integral(side):
        prev=1.
        terms=[]
        for pair in pairs:
            nxt=(1-pair[side])**256
            assert nxt<=prev+1e-10
            terms.append((prev-nxt)*oracle(pair[1-side]))
            prev=nxt
        assert prev<1e-20
        return math.fsum(terms)
    return integral(0),integral(1)


def audit(a,cut):
    cases=0
    for row in a:
        if row['power'] is None or len(row['spans'])!=1:continue
        d=row['spans'][0]
        n=d['size']
        exact=[]
        wide=[]
        k=0
        for _,m in reversed(d['hist']):
            k+=m
            exact.append((k/n,k/n))
            low,high=band(n,k,cut)
            assert low<=k/n<=high
            wide.append((low,high) if k<n else (1.,1.))
        val=row['power']['rows']['199']['powers'][-1]
        assert max(abs(p-val) for p in limits(exact))<1e-10
        lo,hi=limits(wide)
        assert lo-1e-10<=val<=hi+1e-10
        cases+=1
    return cases


def estimate(i,seq,dist,cut,n):
    bad=[t for t in dist['spans'] if t.get('cap')]
    other=[t for t in dist['spans'] if not t.get('cap')]
    assert len(bad)==1 and bad[0]['index']==11 and len(other)<=1
    s=seq[11]
    sampler=old.EulerSampler(s)
    g=rng('precision',i)
    h=Counter(gaps(sampler.draw(g)) for _ in range(n))
    cap=len(detail(s))*(len(s)-2)
    assert max(h)<=cap
    k=0
    bands={}
    for t in reversed(range(cap+1)):
        k+=h[t]
        bands[t]=band(n,k,cut) if t else (1.,1.)
    # Convolution by differencing the bounding CDFs.
    masses=Counter()
    scale=len(seq[other[0]['index']])-1 if other else 1
    d=other[0]['hist'] if other else [[0,1]]
    total=sum(m for _,m in d)
    endpoints=[]
    for side in (0,1):
        masses.clear()
        prev=0
        for t,p in bands.items():
            assert p[side]>=prev
            for z,m in d:
                masses[t*scale+z*(len(s)-1)]+=(p[side]-prev)*m/total
            prev=p[side]
        cum=0
        tails=[]
        for score in sorted(masses,reverse=True):
            cum+=masses[score]
            tails.append(min(cum,1))
        assert abs(cum-1)<1e-10
        endpoints.append(tails)
    pairs=list(zip(*endpoints))
    assert all(l<=r+1e-10 for l,r in pairs)
    l,u=limits(pairs)
    return dict(i=i,low=max(0,l-1e-9),high=min(1,u+1e-9),hist=sorted(h.items()))


def main():
    start=time.monotonic()
    _,draw,_=inputs()
    a=json.loads((OUT/'conditional.json').read_text())
    tops=json.loads((OUT/'tops.json').read_text())['pos']
    cases=[(i,draw('base',i)) for i,r in enumerate(a['pos']) if r['power'] is None]
    assert len(cases)==6
    tests=sum(1+len(detail(s[11]))*(len(s[11])-2) for _,s in cases)
    cut=math.log(2*tests/.01)
    checks=audit(a['pos']+a['neg']+[json.loads((OUT/'exact.json').read_text())['eye']],cut)
    rows=[]
    n=65536
    for i,seq in cases:
        row=estimate(i,seq,a['pos'][i],cut,n)
        row['high']=min(tops[i]['oracle'],row['high'])
        assert row['high']>=row['low']
        print(i,row['low'],row['high'],time.monotonic()-start,flush=True)
        rows.append(row)
    fixed=sum(r['power']['rows']['199']['powers'][-1] for r in a['pos'] if r['power'])
    lo,hi=[fixed+sum(r[k] for r in rows) for k in ('low','high')]
    top=sum(t['oracle'] for t in tops)
    print(fixed,lo,hi,top,flush=True)
    save('loss',dict(n=n,checks=checks,tests=tests,fixed=fixed,lo=lo,hi=hi,top=top,
                     rows=rows,seconds=time.monotonic()-start))


if __name__=='__main__':main()
