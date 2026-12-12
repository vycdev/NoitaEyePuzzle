"""One-sided certificate by counting only a disjoint subset of W3 trails."""
from census import *
from combine import tail

def subset(s,depth,limit):
    z=[v for i,v in enumerate(s) if i in (0,len(s)-1) or s.count(v)>1]
    packet=[len(z)]+[sorted(set(z)).index(v) for v in z]
    lines=subprocess.check_output(['generated/work_W550/bounded',str(depth),str(limit)],
        input=' '.join(map(str,packet))+'\n',text=True,timeout=1250).splitlines()
    g,m,l,r,t=lines[0].split()
    div=math.prod(math.factorial(k) for k in Counter(zip(s,s[1:])).values())
    assert div==1 or limit==0
    h={}
    for line in lines[1:]:
        a,b,v=map(int,line.split())
        assert v%div==0
        h[a,b]=v//div
    assert sum(h.values())*div==int(m)
    return h,dict(groups=int(g),left=int(l),right=int(r),seconds=float(t),mass=int(m)//div,bins=len(h))

def main():
    start=time.monotonic()
    x,_,runs=load()
    s=x[5][24:]
    h,summary=subset(s,28,2000000)
    print(summary,flush=True)
    if summary['groups']==2000000: assert summary['mass']==17712785395
    assert summary['mass']<count(s)
    rows=json.loads((OUT/'support.json').read_text())['rows']
    for (p,a,b),row in zip(runs,rows):
        if row['size']==1:continue
        if p==5:
            row['hist']=histogram(h)
            continue
        z=x[p][a:b]
        full=native(z)[0]
        if p==3:assert subset(z,20,0)[0]==full
        else: assert histogram(full)==row['hist']
        row['hist']=histogram(full)
    # Full size fields kept even for the partial W3 row.
    exact=tail(rows)
    total=math.prod(z['size'] for z in rows)
    assert total==exact['denominator']
    miss=(count(s)-summary['mass'])*(total//count(s))
    summary.update(lower=exact['p'],upper=(exact['numerator']+miss)/total,
                   full=total,qualifying=exact['numerator'],unvisited=miss,
                   ties_inside=exact['ties'],total_seconds=time.monotonic()-start)
    print(summary)
    (OUT/'bound.json').write_text(json.dumps(summary,indent=1)+'\n')
if __name__=='__main__':main()
