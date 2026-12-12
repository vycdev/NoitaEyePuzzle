"""Combine independent histograms as exact, carry-free polynomials."""
from census576 import *
from bisect import bisect_left
from itertools import accumulate
from scale import joint

def hist(row):
    return Counter({(a,b):k for a,b,k in row['hist']})

def conv(g,h):
    # At any fixed number of nests, pack crossing counts into lanes.
    # No coefficient can exceed total mass, including partial sums.
    total=sum(g.values())*sum(h.values())
    w=(total.bit_length()+7)//8
    def packed(f):
        d=defaultdict(int)
        for (r,c),v in f.items():d[r]+=v<<(8*w*c)
        return d
    u,v=packed(g),packed(h)
    out=defaultdict(int)
    for i,x in u.items():
        for j,y in v.items():out[i+j]+=x*y
    z=Counter()
    for r,val in out.items():
        buf=val.to_bytes((val.bit_length()+7)//8,'little')
        for j in range(0,len(buf),w):
            k=int.from_bytes(buf[j:j+w],'little')
            if k:z[r,j//w]=k
    assert sum(z.values())==total
    return z

def convolve(fs):
    h={(0,0):1}
    for v in sorted(fs,key=len):
        h=conv(h,v)
    return h

def report(h,rc):
    total=sum(h.values())
    empty=h.get((0,0),0)
    by=Counter()
    for key,k in h.items():
        if sum(key):by[ratio(key)]+=k
    n=total-empty
    assert sum(by.values())==n
    cutoff=None
    mass=0
    for s in sorted(by,reverse=True):
        if 20*(mass+by[s])>n:break
        cutoff=str(s)
        mass+=by[s]
    tail=sum(k for s,k in by.items() if s>=ratio(rc))
    mean=math.fsum(float(s)*k/n for s,k in by.items())
    sd=math.sqrt(math.fsum((float(s)-mean)**2*k/n for s,k in by.items()))
    return dict(total=total,empty=empty,bins=len(h),ratios=len(by),min=str(min(by)),max=str(max(by)),
                max_mass=by[max(by)],min_mass=by[min(by)],best_p=by[max(by)]/n,
                max_atom=max(by.values())/n,cut=cutoff,size=mass/n,rc=rc,mean=mean,sd=sd,
                ge=tail,ties=by[ratio(rc)],p=tail/n,min_pairs=min(map(sum,h)),max_pairs=max(map(sum,h)))

def tail(g,h,rc):
    a,b=rc
    d=Counter()
    for (r,c),k in g.items():d[b*r-a*c]+=k
    keys=sorted(d)
    f=[0]+list(accumulate(d[k] for k in keys))
    return sum(k*(f[-1]-f[bisect_left(keys,a*c-b*r)]) for (r,c),k in h.items())

def eyes():
    start=time.monotonic()
    read=lambda name:json.loads((OUT/(name+'.json')).read_text())
    z=read('eye')
    a=read('smaller')
    h=convolve([hist(row) for row in a])
    b=Counter()
    info=[]
    for j in range(2):
        data=read('w3_'+str(j))
        m=data['info']
        assert m['depth']==30 and m['factor']==9 and m['groups']==(m['total']+1-j)//2
        info.append(m)
        b.update(hist(data))
    assert sum(b.values())==z['sizes'][11] and tuple(z['local'][11]) in b
    c=conv(h,b)
    assert sum(c.values())==z['support']
    assert all(v in c for v in hist(z))
    pooled=report(c,z['rc'])
    assert pooled['ge']==tail(b,h,z['rc'])
    part=[sum(x[k] for i,x in enumerate(z['local']) if i!=11) for k in range(2)]
    out=dict(eye=pooled,w3=report(b,z['local'][11]),other=report(h,part),parts=info,
             conditional_w3_fixed=tail(h,{tuple(z['local'][11]):1},z['rc'])/sum(h.values()),
             conditional_other_fixed=tail(b,{tuple(part):1},z['rc'])/sum(b.values()))
    out['seconds']=time.monotonic()-start
    print(out,flush=True)
    save('exact',out)

def hubs():
    start=time.monotonic()
    groups=[3*((len(s)-1)//12) for s,end in rows()]
    q=sum(groups)
    # W550 joint returns counts WITH hub arcs; invert its two linear identities.
    h=Counter()
    for (a,b),m in joint(groups).items():
        c=b-2*q
        r=(a-2*c)//3
        assert r>=0 and c>=0 and 3*r+2*c==a
        h[r,c]+=m
    out=report(h,(q,0))
    assert out['empty']==1
    assert out['max_mass']+1==math.prod(math.comb(2*k,k)//(k+1) for k in groups)
    assert out['max_mass']==out['min_mass']
    controls=json.loads((OUT/'controls.json').read_text())
    assert out['total']*math.prod(math.factorial(k) for k in groups)==controls['hubpos'][0]['support']
    assert all(tuple(t['rc']) in h for a in ('hubpos','hubneg') for t in controls[a])
    out.update(groups=groups,seconds=time.monotonic()-start)
    save('hub_exact',out)
    print(out,flush=True)

if __name__=='__main__':
    if 'hubs' in sys.argv:hubs()
    else:eyes()
