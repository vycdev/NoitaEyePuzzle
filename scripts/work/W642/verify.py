"""Audit of frozen primary draws and population power at one and two matches."""
import random, hashlib, time, sys, json, math
from collections import Counter
from decimal import Decimal, localcontext
from pathlib import Path
sys.path.insert(0,'scripts/work/W536')
from replay import physical
OUT=Path('results/work/W642')

def seed(label,i):
    a=hashlib.sha256(('W642|%s|%d'%(label,i)).encode()).hexdigest()
    return random.Random(int(a,16))

def uniform(g,n):
    while True:
        t=g.getrandbits(n.bit_length())
        if t<n: return t

def shuffle(packet,label,i):
    g=seed(label,i)
    trial=[]
    for p,m in enumerate(packet):
        w=list(m)
        I=cells[p]
        while True:
            for a in range(len(I),1,-1):
                u=I[a-1]
                v=I[uniform(g,a)]
                w[u],w[v]=w[v],w[u]
            if not any(w[t]==w[t-1] for t in range(1,len(w))): break
        trial.append(w)
    return trial

def calc(p,m):
    out=[]
    for left,right in spans[p]:
        for v in possible[p]:
            loc=[q for q in range(left,right) if m[q]==v]
            for i,j,k in zip(loc,loc[1:],loc[2:]):
                def depth(start,end):
                    mask=0
                    for t in range(start+1,end): mask|=1<<m[t]
                    return bin(mask).count('1')
                out.append((p,v,i,j,k,depth(i,j),depth(j,k)))
    return out

def count(rows):
    return sum(d==e and j-i!=k-j for p,v,i,j,k,d,e in rows)

def edit(x,i,row):
    g=seed('edit',i)
    log=[]
    base=sum(count(calc(p,m)) for p,m in enumerate(x))
    assert base==row['start']
    for step in range(1,151):
        options=[(p,a,b) for p,m in enumerate(x) if possible[p] for a in cells[p]
                 for b in cells[p] if a<b and (m[a] in possible[p] or m[b] in possible[p])]
        old=[count(calc(p,m)) for p,m in enumerate(x)]
        moves=[]
        for _ in range(64):
            p,a,b=options[uniform(g,len(options))]
            m=x[p][:]
            m[a],m[b]=m[b],m[a]
            if any(m[u]==m[t] for u in (a,b) for t in [u-1,u+1] if t<len(m)): continue
            gain=count(calc(p,m))-old[p]
            if gain>0: moves.append((gain,p,a,b,m))
        if moves:
            delta,p,a,b,m=max(moves,key=lambda r:r[0])
            log.append([step,p,a,b,delta])
            x[p]=m
            if sum(old)+delta>=base+6: break
    assert log==row['edits'] and step==row['steps']

def evaluate(x,label,n,row):
    TR=lambda y:sorted(t for p,m in enumerate(y) for t in calc(p,m))
    t=TR(x)
    h=count(t)
    assert row['counts'][:3]==[h,len(t),sum(j-i!=k-j for p,v,i,j,k,d,e in t)]
    if label=='eye': assert row['triples']==list(map(list,t))
    H=[TR(shuffle(x,label+'-M',j)) for j in range(n)]
    hist=Counter(map(count,H))
    assert {str(k):v for k,v in hist.items()}==row['hist']
    assert (1+sum(v for k,v in hist.items() if k>=h))/(n+1)==row['tail']
    if label=='eye':
        for name,index in [('panel',0),('rank',1)]:
            for key,(c,ref,tail) in row[name].items():
                reduce=lambda T: count(t for t in T if t[index]!=int(key))
                assert c==reduce(t)
                alt=Counter(map(reduce,H))
                assert {str(k):v for k,v in alt.items()}==ref and tail==1

def cdf(n,k,p):
    return math.fsum(math.exp(math.lgamma(n+1)-math.lgamma(i+1)-math.lgamma(n-i+1)+i*math.log(p)+(n-i)*math.log1p(-p)) for i in range(k+1))

def bounds(n,x):
    result=[]
    for k,target in [(x-1,.99875),(x,.00125)]:
        lo,hi=0.,1.
        for _ in range(40):
            mid=(lo+hi)/2
            if dec(n,k,mid)>target: lo=mid
            else: hi=mid
        for p in (lo,hi):
            assert (dec(n,k,p)>target)==(p==lo)
            assert abs(cdf(n,k,p)-target)<1e-8
        result.append(lo if k<x else hi)
    return result

def dec(n,k,p):
    with localcontext() as ctx:
        ctx.prec=60
        f=Decimal(p)
        w=(1-f)**n
        z=w
        for j in range(1,k+1):
            w=w*f*(n+1-j)/((1-f)*j)
            z+=w
        return float(z)

def power(P):
    S=json.loads((OUT/'conditional.json').read_text())['spans']['hist']
    M=Counter(P['eye']['hist'])
    for h,w,d,v in json.loads((OUT/'cache.json').read_text())['base1']['joint']: M[str(h)]+=v
    result={}
    for law,H in [('M',M),('S',S)]:
        n=sum(H.values())
        for h in (1,2):
            x=sum(v for k,v in H.items() if int(k)>=h)
            interval=bounds(n,x)
            row=dict(n=n,x=x,interval=interval)
            if law=='M':
                for N in (199,999):
                    k=(N+1)//20-1
                    row[N]=[dec(N,k,p) for p in reversed(interval)]
                    for p in interval:
                        assert math.isclose(cdf(N,k,p),dec(N,k,p),rel_tol=1e-10)
            result[law+str(h)]=row
    print(result)
    return result

if __name__=='__main__':
    start=time.perf_counter()
    x,mask,_=physical()
    P=json.loads((OUT/'primary.json').read_text())
    cells=[[t for t in range(len(m)) if t not in mask[p]] for p,m in enumerate(x)]
    spans=[[(a,next((t for t in range(a+1,len(m)) if t in mask[p]),len(m)))
            for a in cells[p] if a-1 in mask[p]] for p,m in enumerate(x)]
    possible=[{v for v,k in Counter(m[t] for t in cells[p]).items() if k>2} for p,m in enumerate(x)]
    assert P['eye']['runs']==[[p,a,b] for p,F in enumerate(spans) for a,b in F]
    for label in ('pos','neg'):
        for i,row in enumerate(P[label]):
            y=shuffle(x,label,i)
            if label=='pos': edit(y,i,row)
            evaluate(y,label+str(i),199,row)
        print(label,'OK',flush=True)
    evaluate(x,'eye',999,P['eye'])
    out=dict(checked=48*199+999,plants=24,power=power(P),seconds=time.perf_counter()-start)
    (OUT/'audit.json').write_text(json.dumps(out,indent=1)+'\n')
