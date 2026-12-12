"""Independent CSV replay and exact product certificate (standard library)."""
import csv,json,math,time
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations,product
from pathlib import Path
out=Path('results/work/W487')

def load():
    rows=json.load(open('results/eye_passage_context_atlas_20261029/ATLAS.json'))['rows']
    mask=defaultdict(list)
    for r in rows:
        for i,k in enumerate(r['bodies']):
            mask[k].append(r['coordinates'][i])
    panel=defaultdict(dict)
    for r in csv.DictReader(open('data/derived/trigrams.csv')):
        name=r['message']
        k=name[0].upper()+name[-1]
        i=int(r['index'])-1
        if i>=24 and not any(l<=i<h for l,h in mask[k]):
            panel[k][i]=r['digits_base5']
    return [panel[k] for k in ('E1','W1','E2','W2','E3','W3','E4','W4','E5')]

def ratio(train,test):
    t=Counter(train)
    val=F(1)
    for (z,y),freq in Counter(test).items():
        base=F(1+t[True,y]+t[False,y],5+len(train))
        alt=(5*base+t[z,y])/(5+sum(num for (b,_),num in t.items() if z==b))
        val*=(alt/base)**freq
    return val

def actual(P,d):
    tr=defaultdict(list)
    vals=[]
    for j,p in enumerate(P):
        r=F(1)
        for i,m in p.items():
            if i-1 in p and i+1 in p:
                record=(p[i-1][d]=='0',p[i+1][1])
                if j<6:
                    tr[m].append(record)
                else:
                    r*=ratio(tr[m],[record])
        if j>=6:
            vals.append(math.log(r))
    return vals

def options(panels,d,m):
    factors=[]
    for p in panels:
        clusters=defaultdict(list)
        for i,x in p.items():
            if x==m:
                start=i
                while start-1 in p:
                    start-=1
                clusters[start].append(i)
        for start,L in clusters.items():
            neutral=sum(p[i-1][d]=='0' for i in L if i>start)
            opts=set()
            # Attach a possible missing predecessor to one occurrence,
            # then choose the slots that receive neutral predecessors.
            for absent in (L if start in L else [None]):
                slots=set(L)-{absent}
                for zeros in combinations(slots,neutral):
                    opts.add(tuple(sorted((i in zeros,p[i+1][1]) for i in slots if i+1 in p)))
            factors.append(opts)
    return {tuple(sorted(sum(s,()))) for s in product(*factors)}

def certificate(P,d,baseline):
    res=[F(1)]*4
    for m in set().union(*(set(p.values()) for p in P)):
        panelopts=[options([p],d,m) for p in P[6:]]
        best=[F(0)]*4
        for tr in options(P[:6],d,m):
            row=[max(ratio(tr,t) for t in items) for items in panelopts]
            row.append(math.prod(row))
            best=list(map(max,best,row))
        for j,r in enumerate(best):
            assert abs(math.log(r)-baseline[str(int(m,5))][j])<1e-10
            res[j]*=r
    assert all(0<r<1 for r in res)
    return list(map(str,res))

if __name__=='__main__':
    start=time.monotonic()
    P=load()
    B=json.load(open(out/'bounds.json'))
    A=json.load(open(out/'primary.json'))
    gains=[actual(P,d) for d in range(3)]
    for x,y in zip(sum(gains,[]),sum(A['eye']['gains'],[])):
        assert abs(x-y)<1e-10
    cert=[certificate(P,d,B['by_value'][d]) for d in range(3)]
    print(gains,cert)
    (out/'exact.json').write_text(json.dumps(dict(gains=gains,ceiling_ratios=cert,seconds=time.monotonic()-start),indent=2)+'\n')
