"""Rotate guard positions. Check exact tails with tilted floating distributions."""
from conditional import *
from math import fsum

def tails(parts,q,obs):
    dist={0:1.0}
    mu=0.
    for p in parts:
        z=sum(p.values())
        mu+=fsum(k*v/z for k,v in p.items())
        weighted={k:v*q**k for k,v in p.items()}
        z=fsum(weighted.values())
        tmp=Counter()
        for b,v in weighted.items():
            for a,u in dist.items():
                tmp[a+b]+=u*(v/z)
        dist=tmp
    assert abs(fsum(dist.values())-1)<1e-12
    return mu,fsum(v for i,v in dist.items() if i<=obs)

def bounds(poly,parts,obs,m):
    scale=10**8
    first=min(poly)
    last=max(poly)
    coeff=[poly[i]*scale**(last-i)*(1-20*m*(i<=obs)) for i in range(last,first-1,-1)]
    def test(a):
        s=0
        for c in coeff:
            s=s*a+c
        return s<=0
    lo,hi=0,2*scale
    assert test(lo) and not test(hi)
    while hi-lo>1:
        mid=(lo+hi)//2
        if test(mid):
            lo=mid
        else:
            hi=mid
    mu,l=tails(parts,lo/scale,obs)
    _,r=tails(parts,hi/scale,obs)
    assert l>=1/(20*m)>r and abs(mu-float(moments(poly)[0]))<1e-10
    return [lo/scale,hi/scale]

def phase(offset):
    poly=Counter({0:1})
    parts=[]
    cells=0
    touched=set()
    for k,(x,segs) in enumerate(zip(eye,segments)):
        for a,b in segs:
            for start in range(a-offset,b,9):
                l,h=max(start,a),min(start+7,b)
                if h<=l:
                    continue
                cells+=h-l
                t={(k,i) for i in range(max(a,l-2),min(b-2,h))}
                assert t.isdisjoint(touched)
                touched.update(t)
                e=tuple(int(x[j]!=x[j-2]) if a+2<=j<b else -1
                        for j in range(l,min(h+2,len(x))))
                p=block(tuple(sorted(x[l:h])),tuple(x[max(l-2,0):l]),tuple(x[h:h+2]),e)
                check=literal(x,a,b,l,h)
                assert p==check
                parts.append(check)
                poly=convolve(poly,p)
    assert touched=={(k,i) for k,w in enumerate(windows) for i,_ in w}
    obs=ratio(tally(eye))[0]
    if not offset:
        saved=json.loads((OUT/'conditional.json').read_text())['eye']
        assert poly=={int(k):v for k,v in saved['histogram'].items()}
    mu,var=moments(poly)
    return dict(cells=cells,mean=float(mu),sd=sqrt(var),
                point=bounds(poly,parts,obs,1),simultaneous=bounds(poly,parts,obs,9))

if __name__=='__main__':
    start=time.monotonic()
    report={}
    for i in range(9):
        report[i]=phase(i)
        print(i,report[i],flush=True)
    report['seconds']=time.monotonic()-start
    (OUT/'guards.json').write_text(json.dumps(report,indent=2)+'\n')
