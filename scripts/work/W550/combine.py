"""Exact pooled D reference and leave-one-out means, without expansion to wires."""
from main import *
from bisect import bisect_left
from itertools import accumulate

def distribution(row):
    return {(a,b):k for a,b,k in row['hist']}

def moments(rows):
    # For each denominator n+c keep total frequency, first and second moments of n-c.
    h={0:(1,0,0)}
    for row in rows:
        part=defaultdict(lambda:[0,0,0])
        for a,b,k in row['hist']:
            t=part[a+b]
            t[0]+=k
            t[1]+=k*(a-b)
            t[2]+=k*(a-b)**2
        g=defaultdict(lambda:[0,0,0])
        for i,(l,m,q) in h.items():
            for j,(u,v,w) in part.items():
                t=g[i+j]
                t[0]+=l*u
                t[1]+=l*v+u*m
                t[2]+=l*w+u*q+2*m*v
        h=g
    assert min(h)>0
    size=sum(k for k,_,_ in h.values())
    mean=math.fsum(t[1]/(v*size) for v,t in h.items())
    second=math.fsum(t[2]/(v*v*size) for v,t in h.items())
    n,c=map(sum,zip(*(r['nc'] for r in rows)))
    return dict(S=score(n,c),mean=mean,delta=score(n,c)-mean,sd=math.sqrt(second-mean**2),
                min_pairs=min(h),max_pairs=max(h),size=size)

def tail(rows):
    n,c=map(sum,zip(*(r['nc'] for r in rows)))
    # Integer test a/(a+b)>=n/(n+c) iff c*a-n*b >= 0.
    h=Counter({0:1})
    ordered=sorted(rows,key=lambda r:len(r['hist']))
    for row in ordered[:-1]:
        g=Counter()
        for a,b,k in row['hist']:
            z=c*a-n*b
            for i,l in h.items():
                g[i+z]+=l*k
        h=g
    keys=sorted(h)
    sums=[0]+list(accumulate(h[t] for t in keys))
    size=math.prod(r['size'] for r in rows)
    top=ties=0
    for a,b,k in ordered[-1]['hist']:
        z=n*b-c*a
        top+=k*(sums[-1]-sums[bisect_left(keys,z)])
        ties+=k*h[z]
    return dict(numerator=top,ties=ties,denominator=size,p=top/size)

def main():
    start=time.monotonic()
    path=Path('generated/work_W550/hist.json')
    rows=json.loads(path.read_text())
    res=dict(pooled=moments(rows),loo={p:moments([r for r in rows if r['panel']!=p]) for p in names})
    res['pooled'].update(tail(rows))
    print(res['pooled'])
    print([(p,z['delta']) for p,z in res['loo'].items()])
    # Replicate the original 999 D wires individually and check all local supports.
    x,_,runs=load()
    samplers=[EulerSampler(x[p][a:b]) for p,a,b in runs]
    hists=[distribution(r) for r in rows]
    local=[Counter() for r in rows]
    pooled=Counter()
    for j in range(999):
        r=rng('eye.0.D',j)
        pairs=[quad(o.draw(r)) for o in samplers]
        for bin_,h,f in zip(pairs,hists,local):
            assert bin_ in h
            f[bin_]+=1
        pooled[tuple(map(sum,zip(*pairs)))]+=1
    assert [[a,b,k] for (a,b),k in sorted(pooled.items())]==json.loads((OUT/'main.json').read_text())['eye']['D']['hist']
    for row,h,f in zip(rows,hists,local):
        del row['hist']
        scores=[score(a,b) for a,b in h if a+b]
        row.update(bins=len(h),empty=h.get((0,0),0),S_range=[min(scores),max(scores)] if scores else None,
                   sampled_bins=len(f),sample_mean=statistics.fmean(score(*z) for z in f.elements()) if scores and (0,0) not in f else None,
                   exact_mean=math.fsum(score(*z)*k/row['size'] for z,k in h.items()) if scores and (0,0) not in h else None)
    res.update(rows=rows,seconds=time.monotonic()-start)
    (OUT/'exact.json').write_text(json.dumps(res,indent=1)+'\n')
if __name__=='__main__': main()
