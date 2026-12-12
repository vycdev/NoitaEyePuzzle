"""CSV reconstruction, integer four-cell determinants, exact held trace support."""
from main import *
from fractions import Fraction as F
from itertools import product
from support import count,each
from optimal import maximum_agreement
import csv

def source():
    data=list(csv.DictReader(open('data/derived/trigrams.csv')))
    masks=[set(range(24)) for k in LABELS]
    for row in json.loads(ATLAS.read_text())['rows']:
        for k,r in zip(row['bodies'],row['coordinates']):
            masks[LABELS.index(k)].update(range(*r))
    runs=[]
    for j,k in enumerate(LABELS):
        name=('east' if k[0]=='E' else 'west')+k[1]
        cells={int(r['index'])-1:int(r['digits_base5'],5) for r in data if r['message']==name}
        i=0
        while i<len(cells)-1:
            if i in masks[j]:
                i+=1
                continue
            start=i
            while i in cells and i not in masks[j]: i+=1
            runs.append((j,start,tuple(cells[q] for q in range(start,i))))
    assert runs==inputs()[1]
    return runs

def tables(runs,d):
    t=defaultdict(Counter)
    for j,a,w in runs:
        for i in range(1,len(w)-1):
            t[w[i]][(w[i-1]//(25,5,1)[d])%5==0,w[i+1]//5%5==0]+=1
    r=v=l=h=F(0)
    k=0
    cells={}
    for m,c in sorted(t.items()):
        A,B,C,D=[c[u] for u in product((1,0),repeat=2)]
        n=A+B+C+D
        f=(A+B)*(A+C)*(B+D)*(C+D)
        if f:
            cells[m]=[A,B,C,D]
            k+=1
            delta=F(A*D-B*C,n)
            r+=delta
            v+=F(f,n*n*(n-1))
            l+=delta-min(A,D)
            h+=delta+min(B,C)
    return dict(r=float(r),v=float(v),z=float(r)/math.sqrt(v) if v else 0.,
                low=float(l),high=float(h),informative=k),cells

def check(runs,ref):
    detail=[]
    for part,stats in zip([range(6),range(6,9),[6],[7],[8]],[ref['train'],ref['test']]+ref['panels']):
        rows=[p for p in runs if p[0] in part]
        detail.append([])
        for d in range(3):
            s,c=tables(rows,d)
            assert all(abs(s[k]-stats[d][k])<1e-12 for k in s)
            detail[-1].append(c)
    return detail

def support(runs):
    held=[r for r in runs if r[0]>=6]
    choices=[]
    for j,a,w in held:
        L=list(each(w))
        assert len(set(L))==len(L)==count(w)
        choices.append([(j,a,u) for u in L])
    T=[]
    for rr in product(*choices):
        row=evaluate(rr,True)
        check(rr,row)
        T.append([[row['test'][d]['z']]+[p[d]['r'] for p in row['panels']] for d in range(3)])
    summary=[]
    for d,s in product(range(3),(1,-1)):
        z=[s*t[d][0] for t in T]
        ok=[v for v,t in zip(z,T) if sum(s*x>EPS for x in t[d][1:])>=2]
        summary.append([d,s,len(ok),max(z),max(ok,default=None)])
    print(summary,len(T),flush=True)
    return dict(sizes=list(map(len,choices)),stats=T,oracle=summary)

def verify(runs):
    target=dict.fromkeys(range(125),0)
    opt=[]
    for d in range(3):
        opt.append([])
        for j,a,w in runs:
            b,_,_,v=maximum_agreement(w,d,target)
            if count(w)<10000:
                assert b==max(sum((x//(25,5,1)[d]%5==0)==(y//5%5==0) for x,y in zip(u,u[2:])) for u in each(w))
            opt[-1].append(b)
    gaps=[]
    for arm in ['positive','blank','eye']:
        for i,row in enumerate(json.load(open(OUT/(arm+'.json')))['rows']):
            rr=runs if arm=='eye' else euler(runs,rng(arm,i),i%3 if arm=='positive' else None)
            detail=check(rr,row)
            if arm=='positive':
                g=[b-sum((x//(25,5,1)[i%3]%5==0)==(y//5%5==0) for x,y in zip(w,w[2:])) for b,(_,_,w) in zip(opt[i%3],rr)]
                assert min(g)>=0
                gaps.append([sum(k for k,(j,a,w) in zip(g,rr) if (j>=6)==side) for side in range(2)])
    return dict(optima=opt,gaps=gaps,eyeTables=detail)

if __name__=='__main__':
    start=time.monotonic()
    runs=source()
    mode=sys.argv[1]
    ans={'support':support,'verify':verify}[mode](runs)
    ans.update(seconds=time.monotonic()-start)
    (OUT/(mode+'.json')).write_text(json.dumps(ans)+'\n')
