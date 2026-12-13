"""Exact rational handling of zeros, signs and ties."""
from common import OUT,CELLS,t
from statistics import mean
from math import lcm
from fractions import Fraction
from random import Random
import hashlib,json,time

def sign(tag,groups):
    # groups contain integer score differences, one list per key
    scale=lcm(*(len(g) or 1 for g in groups))
    x=[sum(g)*(scale//(len(g) or 1)) for g in groups]
    obs=sum(x)
    r=t.rng('flip-'+tag,0)
    ge=0
    for _ in range(9999):
        bits=r.getrandbits(len(x))
        ge+=sum(a if bits>>j&1 else -a for j,a in enumerate(x))>=obs
    # Second implementation, subsets of negated entries by byte lookup.
    n=len(x)
    assert n%8==0
    g=Random(int(hashlib.sha256(('W635|flip-'+tag+'|0').encode()).hexdigest(),16))
    sums=[]
    for i in range(0,n,8):
        chunk=[0]
        for a in x[i:i+8]: chunk+= [v+a for v in chunk]
        sums.append(chunk)
    check=sum(sum(table[255-b] for table,b in zip(sums,g.getrandbits(n).to_bytes(n//8,'little')))<=0
              for _ in range(9999))
    assert ge==check
    avg=mean(Fraction(sum(v),len(v) or 1) for v in groups)
    assert avg==Fraction(obs,n*scale)
    return dict(delta=float(avg)/199,ge=ge,p=(ge+1)/10000,
                keys=[sum(a>0 for a in x),sum(a==0 for a in x),sum(a<0 for a in x)])
def holm(rows):
    prev=0
    for i,rec in enumerate(sorted(rows.values(),key=lambda z:z['p'])):
        prev=max(prev,min(1,(len(rows)-i)*rec['p']))
        rec['holm']=round(prev,6)
    for rec in rows.values():
        assert rec['holm']==round(min(1,max(sum(z['p']>=q['p'] for z in rows.values())*q['p']
                              for q in rows.values() if q['p']<=rec['p'])),6)
def vowel(tag): return 'AEIOU' if tag.startswith('EN') else 'AEIOUYÄÖ'
def desc(samples):
    if not samples: return dict(n=0)
    return dict(n=len(samples),true=mean(x for x,y in samples)/199,false=mean(y for x,y in samples)/199,
                diff=mean(x-y for x,y in samples)/199,wins=sum(x>y for x,y in samples),ties=sum(x==y for x,y in samples))
def describe(tag,rows,j):
    flat=sum(rows,[])
    vv=vowel(tag)
    bins={}
    for x in flat:
        k=('V' if x[2] in vv else 'C')+'-'+''.join(sorted('V' if v in vv else 'C' for v in x[3]))
        bins.setdefault(k,[]).append(x[j:j+2])
    dc=[abs(x[4]-x[6])+abs(x[5]-x[7]) for x in flat]
    dr=[x[8]-x[9] for x in flat]
    return dict(empty=sum(not row for row in rows),countExact=dc.count(0),countMax=max(dc),countL1=mean(dc),
                signedCounts=[mean(x[k]-x[k+2] for x in flat) for k in (4,5)],
                trainGap=mean(dr)/199,trainAbs=mean(map(abs,dr))/199,trainMax=max(map(abs,dr))/199,
                held=desc([x[j:j+2] for x in flat]),strata={k:desc(v) for k,v in sorted(bins.items())})
def report():
    tic=time.monotonic()
    out={}
    for tag in CELLS:
        data=json.loads((OUT/(tag+'.json')).read_text())['rows']
        for z,h,j in [('A','B',10),('A','C',12),('D','E',10)]:
            k=tag+'-'+h
            rows=[v[z] for v in data]
            out[k]={**sign(k,[[x[j]-x[j+1] for x in a] for a in rows]),**describe(tag,rows,j)}
    holm(out)
    for k,v in out.items():
        print(k,v['held']['n'],v['empty'],v['keys'],*[round(v[q],5) for q in ('delta','p','holm','countL1','trainGap','trainAbs')])
    (OUT/'summary.json').write_text(json.dumps(dict(seconds=time.monotonic()-tic,tests=out),indent=1)+'\n')
if __name__=='__main__': report()
