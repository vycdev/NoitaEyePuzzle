"""Conservative training bounds and exact small held support on changed-edge plants."""
from hist import *
from support import possible

def bound(train,d):
    # The binary statistics depend only on (x,y,h), since n is fixed.
    options=defaultdict(list)
    for j,a,w in train:
        for m in set(w[1:-1]):
            S=set()
            for u in possible(w,m,d):
                assert len(u)==w[1:-1].count(m)
                S.add((len(u),sum(t>=5 for t in u),sum(t%5==0 for t in u),u.count(5)))
            options[m].append(S)
    lo=hi=lv=hv=F(0)
    for L in options.values():
        r=[]
        v=[]
        for setting in product(*L):
            n,x,y,h=map(sum,zip(*setting))
            r.append(h-F(x*y,n))
            v.append(F(x*y*(n-x)*(n-y),n*n*(n-1)) if n>1 else F(0))
        lo+=min(r)
        hi+=max(r)
        lv+=min(v)
        hv+=max(v)
    lower=lo**2/hv if lo>0 and hv else 0
    upper=max(lo**2,hi**2)/lv if lv else (0 if not hv else None)
    return lower,upper

def audit(rr,i):
    d=i%3
    train,held=rr[:-7],rr[-7:]
    B=[bound(train,k) for k in range(3)]
    guaranteed=all(B[k][1]!=None and B[d][0]>B[k][1] for k in range(3) if k!=d)
    t=tables(held,d)[0]['z']
    n=math.prod(count(w) for j,a,w in held)
    rec=dict(n=n,bounds=[[str(x),str(y)] for x,y in B],guaranteed=guaranteed,t=t)
    if n>200000: return rec
    L=[[(j,a,u) for u in each(w)] for j,a,w in held]
    assert math.prod(map(len,L))==n
    vals=[]
    for k,row in enumerate(product(*L)):
        v=score(w for j,a,w in row)[d]['z']
        if k<10: assert abs(v-tables(row,d)[0]['z'])<EPS
        vals.append(v)
    rec.update(ge=sum(v>=t-EPS for v in vals),lo=min(vals),hi=max(vals),states=len(set(round(v,10) for v in vals)))
    return rec

if __name__=='__main__':
    start=time.monotonic()
    runs=source()
    rows=[]
    for i in range(24):
        row=audit(packet(runs,i)[0],i)
        print(i,row['n'],row.get('ge'),row.get('states'),row['guaranteed'],flush=True)
        rows.append(row)
    (OUT/'retention.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start))+'\n')
