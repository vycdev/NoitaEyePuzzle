"""Head-bank coverage on the exact same windows as likelihood.py."""
import math, json, time
from itertools import product
from functools import lru_cache
from screen import OUT, ARMS, eye
from likelihood import conv, add, scale, mass, optimal

@lru_cache(None)
def run(n,forced,k,w,missing):
    # Coefficients by internal return count, dropping paths touching a
    # forbidden sign without renormalizing any step.
    others=k-1-missing
    if forced:
        yes,no=[1.],[0.]
    else:
        yes,no=[0.,w/(w+k-1)],[others/(w+k-1)]
    for _ in range(1,n):
        yes,no=[0.]+scale(no,w/(w+k-2)),add(scale(yes,others/(k-1)),scale(no,max(0,others-1)/(w+k-2)))
    return add(yes,no)

@lru_cache(None)
def signature(a,b,k,w,missing):
    if not b: return run(a,True,k,w,missing)
    return conv(signature(a,b[:-1],k,w,missing),run(b[-1],False,k,w,missing))

def panel(d,k,w,missing):
    ans=[]
    for (a,b),m in d.items():
        ans=add(ans,scale(signature(a,b,k,w,missing),m))
    return scale(ans,1/sum(d.values()))

def tests():
    for k,n,forced in product([3,4,5],range(1,6),[False,True]):
        for w in [1,9*(k-1)]:
            weights=[w]+[1]*(k-1)
            direct=[[0.]*(n+1) for _ in range(k)]
            for a in product(range(k),repeat=n):
                if (forced and a[0]) or any(x==y for x,y in zip(a,a[1:])): continue
                p=1 if forced else weights[a[0]]/sum(weights)
                for x,y in zip(a,a[1:]): p*=weights[y]/(sum(weights)-weights[x])
                for j in range(k-max(a)):
                    direct[j][a.count(0)-int(forced)]+=p
            for j in range(k):
                got=run(n,forced,k,w,j)
                assert max(abs(mass(got,i)-v) for i,v in enumerate(direct[j]))<1e-10

def condition(lang,fit,tab):
    t=time.monotonic()
    tests()
    e=eye()
    report={}
    for arm in ARMS:
        dist=[]
        scalar=0.
        joint=0.
        for (h,k),(prior,panels) in fit[arm].items():
            terms=[(1,panels)]
            if arm=='rotate':
                terms.append((-1,[[sum(m for (a,b),m in d.items() if a+sum(b)<k)/sum(d.values())] for d in tab[h]]))
            else:
                w=1 if arm=='uniform' else 9*(k-1)
                for j in range(1,k):
                    terms.append(((-1)**j*math.comb(k-1,j),[panel(d,k,w,j) for d in tab[h]]))
            subtotal=0.
            for coef,parts in terms:
                u=[coef*prior]
                for p in parts: u=conv(u,p)
                dist=add(dist,u)
                subtotal+=coef*math.prod(map(sum,parts))
                joint+=coef*prior*math.prod(mass(p,x) for p,x in zip(parts,e))
            assert -1e-10<=subtotal<=1+1e-10
            scalar+=prior*subtotal
        assert min(dist)>-1e-12 and abs(sum(dist)-scalar)<1e-10
        dist=scale([max(0.,x) for x in dist],1/scalar)
        interval=[next(i for i in range(len(dist)) if sum(dist[:i+1])>=p) for p in (.025,.975)]
        report[arm]=dict(coverage=scalar,interval=interval,eye_total=dist[sum(e)],eye_vector=joint/scalar,pmf=dist)
    for a in ARMS[1:]:
        report['rotate_vs_'+a]=optimal(report['rotate']['pmf'],report[a]['pmf'])
    report['seconds']=time.monotonic()-t
    (OUT/(lang+'-coverage.json')).write_text(json.dumps(report,indent=2)+'\n')
    print(lang,'head coverage',report['seconds'],flush=True)
