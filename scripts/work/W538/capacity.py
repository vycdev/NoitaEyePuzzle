"""Majorization certificates using the whole panel as capacity."""
from collections import Counter
import itertools,json,time
from screen import OUT,NAMES,tags,PH,data,rng,prepare,canon

def levels(x):
    return [sum(c>=i for c in x) for i in range(1,max(x)+1)]

def bounds(x,y):
    a=sorted(x,reverse=True)
    b=sorted(y,reverse=True)
    deficits=[sum(a[:k])-sum(b[:k]) for k in range(1,len(a)+1)]
    bad=max(0,max(deficits))
    la,lb=levels(a),levels(b)
    assert deficits==[sum(min(k,i) for i in la)-sum(min(k,i) for i in lb) for k in range(1,len(a)+1)]
    need=sum(max(0,u-v) for u,v in itertools.zip_longest(a,b,fillvalue=0))
    assert need==sum(max(0,u-v) for u,v in itertools.zip_longest(la,lb,fillvalue=0))
    return dict(max_deficit=bad,k=deficits.index(bad)+1 if bad else None,injective_deficit=need)

def main():
    start=time.perf_counter()
    h,seqs,ends=data()
    for k in range(120):
        g=rng('capacity',k)
        x=g.choices(range(1,6),k=4)
        y=g.choices(range(1,6),k=6)
        b=bounds(x,y)
        assert b['injective_deficit']==min(sum(max(0,i-j) for i,j in zip(x,p)) for p in itertools.permutations(y,4))
        if b['max_deficit']:
            assert not any(all(sum(x[i] for i,r in enumerate(seq) if r==j)<=y[j] for j in range(len(y))) for seq in itertools.product(range(len(y)),repeat=len(x)))
        t='IV'[k%2]
        a,z=[tags(w,t) for w in PH]
        v=canon(a+z)
        u=g.sample([i for i in range(83) if i!=h],80)
        p=[u[i] for i in v]+u[60:]
        while True:
            g.shuffle(p)
            if prepare.legal(p,h):break
        assert bounds(Counter(v).values(),Counter(p).values())['injective_deficit']==0
    out=dict(capacity={n:sorted(Counter(p).values(),reverse=True) for n,p in zip(NAMES,seqs)})
    print('top capacities',[v[:5] for v in out['capacity'].values()])
    for t in 'VI':
        a,z=[tags(w,t) for w in PH]
        for l,x in [('A',a),('B',z),('joint',a+z),('separate',[(s,c) for s,w in enumerate((a,z)) for c in w])]:
            demand=sorted(Counter(x).values(),reverse=True)
            rows={n:bounds(demand,v) for n,v in out['capacity'].items()}
            print(t,l,demand[:6],[(r['max_deficit'],r['injective_deficit']) for r in rows.values()])
            out[t+l]=dict(demand=demand,rows=rows)
    out['seconds']=time.perf_counter()-start
    print(out['seconds'])
    (OUT/'capacity.json').write_text(json.dumps(out,indent=1)+'\n')
if __name__=='__main__':main()
