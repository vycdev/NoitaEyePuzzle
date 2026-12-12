"""Contributions by multiplicity and exact conditioning on rank extents."""
from main import *
from support import histogram
from audit import project
from itertools import permutations

def split(s):
    f=Counter(s)
    n,c=quad(s)
    two=quad([t for t in s if f[t]==2])
    many=quad([t for t in s if f[t]>2])
    mixed=n-two[0]-many[0],c-two[1]-many[1]
    # Check via sweep on each induced set.
    assert two==sweep([t for t in s if f[t]==2])
    assert many==sweep([t for t in s if f[t]>2])
    assert min(mixed)>=0 and (n,c)==sweep(s)
    return two,mixed,many

def pool(paths):
    rows=[split(s) for s in paths]
    totals=[tuple(map(sum,zip(*col))) for col in zip(*rows)]
    den=sum(map(sum,totals))
    return totals,[(a-b)/den for a,b in totals]

def enumerate_positions(s):
    first={v:s.index(v) for v in set(s)}
    last={v:i for i,v in enumerate(s)}
    slots=[i for i,v in enumerate(s) if first[v]<i<last[v]]
    labels=[s[i] for i in slots]
    edges=Counter(zip(s,s[1:]))
    h=Counter()
    d=Counter()
    seen=set()
    y=list(s)
    left=Counter(labels)
    def visit(t):
        if t==len(slots):
            z=quad(y)
            assert z==sweep(y)==project(y)
            h[z]+=1
            if Counter(zip(y,y[1:]))==edges: d[z]+=1
            seen.add(tuple(y))
            return
        i=slots[t]
        for v in left:
            if not left[v] or not first[v]<i<last[v] or y[i-1]==v: continue
            if i+1 not in slots and y[i+1]==v: continue
            left[v]-=1
            y[i]=v
            visit(t+1)
            left[v]+=1
    visit(0)
    # Independent labelled assignment replay, collapsed by exact words.
    assert len(labels)<=9
    check=set()
    for vals in permutations(labels):
        y=list(s)
        for i,v in zip(slots,vals):y[i]=v
        if any(a==b for a,b in zip(y,y[1:])): continue
        if all(y.index(v)==a and len(y)-1-y[::-1].index(v)==last[v] for v,a in first.items()):
            check.add(tuple(y))
    assert tuple(s) in seen and check==seen and sum(h.values())==len(check)
    return slots,h,d

def summary(hist,N,C):
    size=sum(hist.values())
    top=sum(m for (n,c),m in hist.items() if n*C>=c*N)
    ties=hist[N,C]
    vals=[score(n,c) for n,c in hist]
    return dict(size=size,ge=top,at_observed_pair=ties,p=top/size,bins=len(vals),
                minimum=min(vals),maximum=max(vals),mean=math.fsum(score(n,c)*m/size for (n,c),m in hist.items()))

def main():
    start=time.monotonic()
    x,_,runs=load()
    obs=[tuple(x[p][a:b]) for p,a,b in runs]
    nc,parts=pool(obs)
    N,C=map(sum,zip(*nc))
    assert (N,C)==(317,303)
    out=dict(nc=nc,parts=parts,rows=[])
    totals=[Counter({(0,0):1}),Counter({(0,0):1})]
    for s,(p,a,b) in zip(obs,runs):
        slots,h,d=enumerate_positions(s)
        out['rows'].append(dict(panel=names[p],start=a,slots=slots,all=histogram(h),D=histogram(d)))
        for j,extra in enumerate((h,d)):
            z=Counter()
            for (u,v),m in totals[j].items():
                for (i,k),t in extra.items():z[u+i,v+k]+=m*t
            totals[j]=z
    out.update(all=summary(totals[0],N,C),D=summary(totals[1],N,C))
    samplers=list(map(EulerSampler,obs))
    vals=[]
    for j in range(999):
        r=rng('eye.0.D',j)
        _,z=pool([o.draw(r) for o in samplers])
        vals.append(z)
    out.update(D_parts=list(map(statistics.fmean,zip(*vals))),seconds=time.monotonic()-start)
    assert abs(sum(out['D_parts'])-json.loads((OUT/'main.json').read_text())['eye']['D']['mean'])<1e-14
    print({k:v for k,v in out.items() if k!='rows'})
    (OUT/'interior.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
