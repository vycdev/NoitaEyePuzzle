"""Average exactly across all D components except W3."""
from census import *
from combine import moments
from itertools import accumulate

def direct(s):
    z=[v for i,v in enumerate(s) if i in (0,len(s)-1) or s.count(v)>1]
    packet=[len(z)]+[sorted(set(z)).index(v) for v in z]
    lines=subprocess.check_output(['generated/work_W550/direct'],
         input=' '.join(map(str,packet))+'\n',text=True).splitlines()
    div=math.prod(math.factorial(k) for k in Counter(zip(s,s[1:])).values())
    h={}
    for line in lines:
        a,b,v=map(int,line.split())
        assert v%div==0
        h[a,b]=v//div
    assert sum(h.values())==count(s)==1387968 and quad(s) in h
    return h

def main():
    start=time.monotonic()
    x,_,runs=load()
    obs=[x[p][a:b] for p,a,b in runs]
    n,c=map(sum,zip(*(quad(s) for s in obs)))
    rows=json.loads((OUT/'support.json').read_text())['rows']
    small=[row for row in rows if row['panel']!='W3']
    i=next(i for i,row in enumerate(rows) if row['panel']=='W2')
    h=direct(obs[i])
    assert h==native(obs[i])[0]
    rows[i]['hist']=histogram(h)
    res=dict(W2_bins=len(h),W2_seconds=time.monotonic()-start,omit=moments(small))
    print(res,flush=True)
    # Histogram of c*N - n*C from all the smaller panels.
    h={0:1}
    for row in sorted(small,key=lambda r:len(r['hist'])):
        g=defaultdict(int)
        for a,b,w in row['hist']:
            z=c*a-n*b
            for i,j in h.items():g[i+z]+=w*j
        h=g
    total=math.prod(r['size'] for r in small)
    keys=sorted(h)
    sums=[0]+list(accumulate(h[t] for t in keys))
    assert sums[-1]==total
    def numer(a,b):
        return total-sums[bisect_left(keys,n*b-c*a)]
    w3=x[names.index('W3')][24:]
    obsnum=numer(*quad(w3))
    o=EulerSampler(w3)
    B=32768
    nums=[]
    meanNC=[]
    sampled=set()
    for i in range(B):
        s=o.draw(rng('H.W3',i))
        a,b=sweep(s)
        assert quad(s)==(a,b)
        nums.append(numer(a,b))
        meanNC.append((a,b))
        sampled.add(bytes(s))
    p=sum(nums)/(B*total)
    err=math.sqrt(math.log(200)/(2*B))
    res.update(conditional=dict(numerator=obsnum,denominator=total,p=obsnum/total),
               draws=B,unique=len(sampled),mean_nc=list(map(statistics.fmean,zip(*meanNC))),
               p=p,interval=[p-err,p+err],seconds=time.monotonic()-start)
    print(res)
    (OUT/'average.json').write_text(json.dumps(res,indent=1)+'\n')
if __name__=='__main__': main()
