"""All-length passage bounds under the same per-block free axes."""
import itertools as it
import subprocess
from bounds import BANKS
from trial import *


def batch(cases):
    lines=subprocess.check_output([ROOT/'frontier'],input=''.join(f'{d} {s}\n' for d,s in cases),text=True)
    out=[]
    for line in lines.splitlines():
        p=list(map(int,line.split()))
        out.append((p[::2],p[1::2]))
    assert len(out)==len(cases)
    return out


def brute(d,s):
    n=len(s)
    win=[999]*(n+1)
    pre=win.copy()
    routes=set()
    for x,y in it.product(it.permutations(range(d)),repeat=2):
        for f in it.product((0,1),repeat=d):
            order=tuple(sorted(range(n),key=lambda j:(x[j%d],(-1)**f[j%d]*y[j//d])))
            routes.add(order)
    for order in routes:
        p=[0]*n
        for i,v in zip(order,s):p[i]=int(v)
        z=[0]+list(it.accumulate(p))
        for i,x in enumerate(z):
            pre[i]=min(pre[i],x)
            for j in range(i+1):
                win[i-j]=min(win[i-j],x-z[j])
    return win,pre


def join(w):
    (left,suffix),*other=w
    if not other:return left
    right,prefix=other[0]
    return [min(suffix[k-j]+prefix[j] for j in range(max(0,k+1-len(suffix)),min(k+1,len(prefix))))
            if k>=len(left) else min(left[k],right[k] if k<len(right) else 999,
                                     min(suffix[k-j]+prefix[j] for j in range(min(k+1,len(prefix)))))
            for k in range(len(left)+len(right)-1)]


def main():
    start=time.perf_counter()
    cases=[(d,''.join(rng(f'frontier-{d}-{n}',j).choices('01',k=n)))
           for d in (2,3,4) for n in range(1,d*d+1) for j in range(3)]
    for (d,s),p in zip(cases,batch(cases)):
        assert p==brute(d,s),(s,p,brute(d,s))
    wires=load()[2]
    control=json.loads((OUT/'relax.json').read_text())['panels']
    result={}
    for name,b in BANKS.items():
        items=[(10,''.join('01'[(v-SHIFT[t%7])%83 not in b] for t,v in enumerate(w[i:i+100])))
               for w in wires for i in range(0,len(w),100)]
        profiles=iter(batch(items))
        allcosts=[]
        for i,n in enumerate(SIZES):
            costs=join([next(profiles) for _ in range(1+(n>100))])
            assert len(costs)==n+1 and all(y-x in (0,1) for x,y in zip(costs,costs[1:]))
            if name=='L':
                assert all(costs[int(k)]==v for k,v in control[i]['miss'].items())
                assert costs.count(0)-1==control[i]['longest']
            allcosts.append(costs)
        limits=[[max(t for t,x in enumerate(c) if 100*x<=p*t) for p in (0,5,10)] for c in allcosts]
        result[name]=dict(limits=limits,miss=allcosts)
        print(name,limits,flush=True)
    result['seconds']=time.perf_counter()-start
    print(result['seconds'])
    (OUT/'frontier.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
