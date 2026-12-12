"""Sensitivity of the strict detector under probabilistic compliance."""
from likelihood import *
levels=[0,.25,.5,.75,1]
B=8192

def factors(events):
    # e[2] is the original proposed return. After refresh, e[3] is the latest.
    return [Fraction(dict(h)[newest],sum(n for v,n in h)) for i,a,b,newest,h in events]

def tiny():
    cases=0
    for s in [[0,1,2,0,2,1,0,3,2,3,1],[0,2,0,1,0,2,0,1,0]]:
        seqs=list(trails(s))
        table=defaultdict(Counter)
        for t in seqs:
            for j in range(1,len(t)): table[t[:j]][t[j]]+=1
        for lam in map(Fraction,levels):
            total=Fraction(0)
            for t in seqs:
                prob=Fraction(1)
                for j in range(1,len(t)):
                    h=table[t[:j]]
                    a=t[j]
                    p=Fraction(h[a],sum(h.values()))
                    if a in t[:j]:
                        newest=next(b for b in reversed(t[:j]) if b in h)
                        ret=Fraction(sum(h[v] for v in h if v in t[:j]),sum(h.values()))
                        p=p*(1-lam)+lam*(a==newest)*ret
                    prob*=p
                total+=prob
                L,e=ratio(t)
                if L:
                    assert prob*len(seqs)==L*math.prod(lam+(1-lam)*q for q in factors(e))
                    cases+=1
            assert total==1
    return cases

def batch(index):
    start=time.monotonic()
    x,_,runs=load()
    samplers=[EulerSampler(x[p][a:b]) for p,a,b in runs]
    sums=[0.]*5
    for j in range(B):
        r=rng('N.sensitivity.'+index,j)
        events=[]
        L=Fraction(1)
        for sampler in samplers:
            v,e=ratio(sampler.draw(r),r,True)
            events.extend(e)
            L*=v
        qs=factors(events)
        assert math.prod(qs)*L==1
        if L>=8:
            for i,t in enumerate(levels):
                sums[i]+=math.prod(t+(1-t)*float(q) for q in qs)
    out=dict(index=index,sums=sums,seconds=time.monotonic()-start)
    print(out)
    Path('generated/work_W550/part'+index+'.json').write_text(json.dumps(out))

def finish():
    parts=[json.loads(Path('generated/work_W550/part'+i+'.json').read_text()) for i in '01']
    means=[math.fsum(t)/(2*B) for t in zip(*(p['sums'] for p in parts))]
    err=math.sqrt(math.log(2*len(levels)/.01)/(4*B))
    prior=json.loads((OUT/'detect.json').read_text())
    res=dict(checks=tiny(),B=2*B,levels=levels,means=means,margin=err,parts=parts,
             end_differences=[means[i]-prior[k]['rate'] for i,k in ((0,'D'),(-1,'F'))])
    print(res)
    (OUT/'sensitivity.json').write_text(json.dumps(res,indent=1)+'\n')

if __name__=='__main__':
    if len(sys.argv)==2 and sys.argv[1] in ('0','1'): batch(sys.argv[1])
    else: finish()
