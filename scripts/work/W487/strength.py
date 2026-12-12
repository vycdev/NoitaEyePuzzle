"""Interval certificate over the full positive split strength axis."""
from fractions import Fraction as F
from bounds import choices
from screen import inputs,OUT,time,json
import exact

def terms(tr,ts):
    row=[]
    for v in ts:
        k=sum(x//5==v//5 for x in tr)
        if k:
            n=sum(x%5==v%5 for x in tr)
            row.append((F(tr.count(v)*(len(tr)+5),n+1)-k,k-1))
    return tuple(sorted(row))

def build(chart,runs,d):
    data=[]
    for m in chart:
        tr=choices(runs,m,d,lambda j:j<6)
        tests=[choices(runs,m,d,lambda j:j==k) for k in (6,7,8)]
        data.append({tuple(frozenset(terms(t,u) for u in test) for test in tests) for t in tr})
    return data

def independent(P,chart,d):
    data=[]
    for v in chart:
        m=''.join(str(v//k%5) for k in (25,5,1))
        opts=[exact.options([p],d,m) for p in P[6:]]
        rows=set()
        for tr in exact.options(P[:6],d,m):
            def replay(ts):
                r=[]
                for b,y in ts:
                    z=[k for j,k in tr if j==b]
                    if z:
                        p=F(1+sum(k==y for j,k in tr),5+len(tr))
                        r.append((z.count(y)/p-len(z),len(z)-1))
                return tuple(sorted(r))
            rows.add(tuple(frozenset(replay(ts) for ts in panel) for panel in opts))
        data.append(rows)
    return data

def upper(data,a,b):
    def val(row):
        return sum(x/(1+k*(a if x>=0 else b)) for x,k in row)
    totals=[F(0)]*4
    for items in data:
        rows=[]
        for t in items:
            r=[max(map(val,p)) for p in t]
            rows.append(r+[sum(r)])
        totals=[x+max(col) for x,col in zip(totals,zip(*rows))]
    return totals

def certify(data,a,b,depth=0):
    u=upper(data,a,b)
    if min(u)<0 or depth>=14 or min(upper(data,a,a))>=0 or min(upper(data,b,b))>=0:
        return [dict(interval=[str(a),str(b)],bounds=list(map(str,u)),proved=min(u)<0)]
    mid=(a+b)/2
    return certify(data,a,mid,depth+1)+certify(data,mid,b,depth+1)

if __name__=='__main__':
    start=time.monotonic()
    P=exact.load()
    chart,runs=inputs()
    rows=[]
    for d in range(3):
        data=build(chart,runs,d)
        assert independent(P,chart,d)==data
        c=certify(data,F(0),F(1))
        print(d,len(c),c[:4])
        rows.append(c)
    (OUT/'strength.json').write_text(json.dumps(dict(rows=rows,seconds=time.monotonic()-start),indent=2)+'\n')
