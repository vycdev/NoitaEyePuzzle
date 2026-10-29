#!/usr/bin/env python3
"""Independent step279 synthetic-only reconstruction. No historical driver imports."""
import collections, itertools, json, math, random, sys, time
from fractions import Fraction
from pathlib import Path

NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
CUT=[24,24,24,5,9,5,20,20,20]
EDGES=[(0,4),(4,8),(8,16),(16,32),(32,64)]
ROOT=Path(__file__).resolve().parent

def lcp(a,b):
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y:return i
    return min(len(a),len(b))

def detector(bodies,ids):
    cuts={i:max([lcp(bodies[i],bodies[j]) for j in ids if j<i] or [0]) for i in ids}
    out=[]
    for i,j in itertools.combinations(ids,2):
        x,y=bodies[i],bodies[j]
        for off in range(1-len(x),len(y)):
            lo=max(cuts[i],cuts[j]-off,0,-off); hi=min(len(x),len(y)-off)
            if hi-lo<24:continue
            e=lo; last=-1; f={}; rev={}; ct=collections.Counter(); eq=0
            for s in range(lo,hi):
                while e<hi:
                    a,b=x[e],y[e+off]
                    if (a in f and f[a]!=b) or (b in rev and rev[b]!=a):break
                    f[a]=b;rev[b]=a;ct[a]+=1;eq+=a==b;e+=1
                length=e-s
                if e>last and length>=24 and 4*eq<=length and length-len(f)>=3:
                    out.append(dict(i=i,j=j,start=s,other_start=s+off,length=length,offset=off,arrows=sorted([a,b] for a,b in f.items())))
                last=e
                a,b=x[s],y[s+off];ct[a]-=1;eq-=a==b
                if not ct[a]:del f[a];del rev[b]
    return cuts,out

def verify_passage(bodies,p,cuts):
    i,j,s,t,L=p['i'],p['j'],p['start'],p['other_start'],p['length']; x,y=bodies[i],bodies[j]
    def bij(a,b):return len(set(zip(a,b)))==len(set(a))==len(set(b))
    a,b=x[s:s+L],y[t:t+L]
    assert s>=cuts[i] and t>=cuts[j] and len(a)==len(b)==L and bij(a,b)
    assert L>=24 and sum(v==w for v,w in zip(a,b))*4<=L and L-len(set(a))>=3
    assert p['offset']==t-s and p['arrows']==sorted([v,w] for v,w in set(zip(a,b)))
    if s>cuts[i] and t>cuts[j]:assert not bij(x[s-1:s+L],y[t-1:t+L])
    if s+L<len(x) and t+L<len(y):assert not bij(x[s:s+L+1],y[t:t+L+1])

def masks(bodies,ids,passages):
    m={i:set(range(min(CUT[i],len(bodies[i])))) for i in ids}
    for p in passages:
        for i,s in ((p['i'],p['start']),(p['j'],p['other_start'])):
            if i in m:m[i].update(range(s,s+p['length']))
    return m

def hist(bodies,ids,mask):
    c=[0]*83;t=[0]*6806;per={}
    for i in ids:
        h=[0]*83; a=bodies[i]; m=mask.get(i,set())
        for k,v in enumerate(a):
            if k not in m:c[v]+=1;h[v]+=1
            if k and k not in m and k-1 not in m and a[k-1]!=v:
                u=a[k-1];t[u*82+v-(v>u)]+=1
        per[i]=h
    return c,t,per

def pearson(c):
    B=len(c); n=sum(c)
    if not n:return None
    a=Fraction(B*sum(x*x for x in c)-n*n,n)
    b=Fraction(sum((B*x-n)**2 for x in c),B*n)
    assert a==b
    return str(a)

def rank(v):
    d={}; order=sorted(range(len(v)),key=v.__getitem__); out=[0]*len(v)
    for _,g in itertools.groupby(order,key=v.__getitem__):
        ix=list(g); mid=Fraction(sum(order.index(k) for k in ix),len(ix))
        for k in ix:out[k]=mid
    return out

def ew(per):
    a=[sum(h[k] for i,h in per.items() if i%2==0) for k in range(83)]
    b=[sum(h[k] for i,h in per.items() if i%2==1) for k in range(83)]
    a=rank(a);b=rank(b);am=sum(a)/83;bm=sum(b)/83
    aa=sum((x-am)**2 for x in a);bb=sum((x-bm)**2 for x in b)
    return float(sum((x-am)*(y-bm) for x,y in zip(a,b)))/math.sqrt(float(aa*bb)) if aa and bb else None

def c6(per):
    n=sum(map(sum,per.values()))
    if not n:return None
    # Difference-of-squares expansion of centered cross-products.
    centered=[[83*x-sum(h) for x in h] for h in per.values()]
    num=sum(sum(h[k] for h in centered)**2-sum(h[k]**2 for h in centered) for k in range(83))
    return str(Fraction(num,83*n))

def pairs(bodies,ids):
    hit=[0]*64;opp=[0]*64;runs=[]; rows=[]
    for i,j in itertools.combinations(ids,2):
        x,y=bodies[i],bodies[j];d=lcp(x,y); end=min(len(x),len(y)); bits=[]
        if 0<d<end:
            for k in range(1,65):
                p=d+k
                if p>=end:bits.append(None);continue
                opp[k-1]+=1; v=int(x[p]==y[p]);hit[k-1]+=v;bits.append(v)
        else:bits=[None]*64
        for v,g in itertools.groupby(bits):
            n=sum(1 for _ in g)
            if v==1:runs.append(n)
        rows.append([i,j,d,bits])
    C=[sum(hit[a:b]) for a,b in EDGES]; O=[sum(opp[a:b]) for a,b in EDGES];s=sum(C[:4])
    marg=[None]*4
    if s and all(O[:4]):
        xs=[2.5,6.5,12.5,24.5];ys=[math.log((C[k]+.5)/O[k]) for k in range(4)];w=O[:4]
        xm=sum(x*z for x,z in zip(xs,w))/sum(w);ym=sum(y*z for y,z in zip(ys,w))/sum(w)
        slope=sum(z*(x-xm)*(y-ym) for x,y,z in zip(xs,ys,w))/sum(z*(x-xm)**2 for x,z in zip(xs,w))
        plateau=Fraction(sum(C[1:4]),sum(O[1:4])); near=Fraction(sum(C[1:3]),sum(O[1:3]))
        early=Fraction(C[0],O[0])/plateau if plateau else None
        flat=Fraction(C[3],O[3])/near if near else None
        ratio=str(early/flat) if early is not None and flat else ('inf' if early and flat==0 else None)
        marg=[str(Fraction(C[0],s)),str(Fraction(C[3],s)),slope,ratio]
    return dict(counts=C,opportunities=O,S2=[s,sum(O[:4])],E8=str(Fraction(sum(C[:2]),s)) if s else None,marginals=marg,Lmax=max(runs,default=0),N4=sum(n>=4 for n in runs),N8=sum(n>=8 for n in runs),RF=[sum(n for n in runs if n>=2),sum(runs)],pairs=rows)

def build(bodies):
    ids=list(range(9));cuts,full=detector(bodies,ids)
    outputs=[]
    for removed in [None]+ids:
        sub=[i for i in ids if i!=removed]; subcuts,ps=detector(bodies,sub)
        for p in ps:verify_passage(bodies,p,subcuts)
        mm={'all':{i:set() for i in sub},'b':{i:set(range(min(CUT[i],len(bodies[i])))) for i in sub},'bc':masks(bodies,sub,full),'subset_bc':masks(bodies,sub,ps)}
        h={}; stats={}; pers={}
        for name,m in mm.items():
            c,t,per=hist(bodies,sub,m);h[name]={'characters':c,'transitions':t};pers[name]=per
            stats[name]={'characters':sum(c),'transitions':sum(t),'doubles':sum(1 for i in sub for k in range(1,len(bodies[i])) if k not in m[i] and k-1 not in m[i] and bodies[i][k]==bodies[i][k-1]),'flat':pearson(c),'transition_flat':pearson(t)}
        outputs.append(dict(removed=None if removed is None else NAMES[removed],cuts=subcuts,passages=ps,induced=[p for p in full if p['i'] in sub and p['j'] in sub],masks={k:{str(i):sorted(v) for i,v in m.items()} for k,m in mm.items()},histograms=h,per_b=pers['b'],stats=stats,C6=c6(pers['b']),EW=ew(pers['b']),lag=pairs(bodies,sub)))
    return outputs

def pilot():
    random.seed(279000000); lengths=[98,102,117,101,136,123,118,119,113]
    b=[[random.randrange(83) for _ in range(n)] for n in lengths]
    # A shifted isomorphic endpoint and an eligible 13-run, both with explicit breaking controls.
    seq=[random.randrange(30) for _ in range(30)]
    b[0][50:80]=seq;b[2][60:90]=[(x+40)%83 for x in seq]
    b[0][:25]=[0]*24+[1];b[1][:25]=[0]*24+[2];b[1][36:49]=b[0][36:49]
    t=time.monotonic(); out=build(b); elapsed=time.monotonic()-t
    assert len(out)==10 and out[0]['lag']['Lmax']>=13
    assert set(out[3]['masks']['bc']['0'])-set(out[3]['masks']['subset_bc']['0'])
    for c in ([0]*83,[1]*83,[10000]+[0]*6805):pearson(c)
    # Adjacent clipping and empty/constant return checks.
    c,t,_=hist([[0,1,2]], [0], {0:{1}});assert sum(t)==0 and sum(c)==2
    assert pairs([[1,2],[1,3]],[0,1])['RF']==[0,0]
    (ROOT/'generated/pilot.json').write_text(json.dumps(out,separators=(',',':')))
    print(json.dumps({'status':'partial','seconds':elapsed,'forecast_seconds':3*elapsed+1200,'sets':len(out)}))

if __name__=='__main__':
    if sys.argv[1]=='pilot':pilot()
