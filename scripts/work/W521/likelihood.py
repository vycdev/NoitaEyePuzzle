"""Finite K window mixture for the unfiltered diagnostic."""
import json, math, re, time
from functools import lru_cache
from collections import Counter
from itertools import product
from screen import L, ARMS, OUT, eye
from bounds import parse

def add(a,b):
    if len(a)<len(b): a,b=b,a
    return [x+y for x,y in zip(a,b)]+a[len(b):]

def conv(a,b):
    t=[0.]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        if x:
            for j,y in enumerate(b): t[i+j]+=x*y
    return t

def scale(a,f):
    return [x*f for x in a]

def mass(a,x):
    return a[x] if x<len(a) else 0.

@lru_cache(None)
def runlaw(n,forced,k,arm):
    first=9*(k-1) if arm=='prefer' else 1
    # Starts with 66 when forced. Track number of subsequent 66s.
    if forced:
        yes,no=[1.],[0.]
    else:
        p=first/(first+k-1)
        yes,no=[0.,p],[1-p]
    q=first/(first+k-2)
    for _ in range(1,n):
        yes,no=[0.]+scale(no,q),add(yes,scale(no,1-q))
    return add(yes,no)

@lru_cache(None)
def histlaw(spec,k,arm):
    a,b=spec
    if arm=='rotate':
        return [0.]*((a+sum(b)-1)//k)+[1.]
    law=runlaw(a,True,k,arm)
    for n in b: law=conv(law,runlaw(n,False,k,arm))
    return law

def tests():
    for k,n,forced,arm in product((3,4,5),range(1,7),(False,True),ARMS[1:]):
        weights=[9*(k-1) if arm=='prefer' else 1]+[1]*(k-1)
        law=runlaw(n,forced,k,arm)
        check=Counter()
        for a in product(range(k),repeat=n):
            if (forced and a[0]) or any(x==y for x,y in zip(a,a[1:])): continue
            p=1 if forced else weights[a[0]]/sum(weights)
            for x,y in zip(a,a[1:]): p*=weights[y]/(sum(weights)-weights[x])
            check[a.count(0)-int(forced)]+=p
        assert all(abs(mass(law,j)-check[j])<1e-10 for j in range(n+1))

def tables(runs):
    heads=Counter(''.join(s[:-135] for s in runs))
    tab={h:[Counter() for n in L] for h in heads}
    patterns={h:re.compile(h+'+') for h in heads}
    for s in runs:
        for i,h in enumerate(s[:-97]):
            if h not in heads: continue
            # One scan of longest eligible prefix, then trim for each length.
            spans=[(m.start()-i,m.end()-i) for m in patterns[h].finditer(s,i,i+136)]
            for d,n in zip(tab[h],L):
                if i+n>len(s): continue
                spec=(spans[0][1],tuple(sorted(min(v,n)-u for u,v in spans[1:] if u<n)))
                d[spec]+=1
    return heads,tab

def laws(runs,heads,tab):
    assert len(heads)==len(set(''.join(runs)))
    low,r=divmod(83,len(heads))
    out={a:{} for a in ARMS}
    for h,ds in tab.items():
        assert sum(ds[4].values())==heads[h]
        for k,m in [(low,len(heads)-r),(low+1,r)]:
            weight=heads[h]/sum(heads.values())*m/len(heads)
            for arm in ARMS:
                panels=[]
                for d in ds:
                    p=[]
                    for spec,n in d.items():
                        p=add(p,scale(histlaw(spec,k,arm),n))
                    p=scale(p,1/sum(d.values()))
                    assert abs(sum(p)-1)<1e-10
                    panels.append(p)
                out[arm][h,k]=weight,panels
    return out

def prob(law,counts,condition=None):
    if condition:
        return math.prod(mass(p,x) for x,p in zip(counts,law[condition][1]))
    return sum(w*math.prod(mass(p,x) for x,p in zip(counts,panels)) for w,panels in law.values())

def pooled(law):
    dist=[]
    for weight,panels in law.values():
        u=[weight]
        for p in panels: u=conv(u,p)
        dist=add(dist,u)
    assert abs(sum(dist)-1)<1e-10
    return dist

def optimal(total1,total2):
    return sum(max(mass(total1,i),mass(total2,i)) for i in range(max(len(total1),len(total2))))/2

def vector(data,fit,arms,given):
    correct=[0,0]
    best=[]
    for j,a in enumerate(arms):
        for h,k,internal,x in data[a][256:]:
            p,q=[prob(fit[b],x,(h,k) if given else None) for b in arms]
            assert (p,q)[j]>0
            if a=='rotate': assert [t//k for t in internal]==x
            correct[j]+=int(q>p)==j
            best.append(max(p,q)/(p+q))
    score=sum(best)/512
    return dict(correct=correct,posterior=score,upper=min(1.,score+.5*math.sqrt(math.log(8/.05)/1024)))

def solve(lang,fit):
    e=eye()
    totals={a:pooled(fit[a]) for a in ARMS}
    report={}
    for a,d in totals.items():
        cdf=[]
        for p in d: cdf.append((cdf[-1] if cdf else 0)+p)
        report[a]=dict(interval=[next(i for i,v in enumerate(cdf) if v>=q) for q in (.025,.975)],
                       eye_total=d[sum(e)],eye_vector=prob(fit[a],e),pmf=d)
    data={a:json.loads((OUT/(lang+'-'+a+'.json')).read_text())['free'] for a in ARMS}
    for a in ARMS[1:]:
        report['rotate_vs_'+a]=dict(total_optimal=optimal(totals['rotate'],totals[a]),
            vector=vector(data,fit,('rotate',a),False),given=vector(data,fit,('rotate',a),True))
    return report

if __name__=='__main__':
    tests()
    for lang in ('EN','FI'):
        t=time.monotonic()
        runs=parse(lang)
        heads,tab=tables(runs)
        fit=laws(runs,heads,tab)
        # Keep the conditional laws for independent checks of the count statistics.
        cache={arm:[[h,k,w,p] for (h,k),(w,p) in law.items()] for arm,law in fit.items()}
        for arm,vals in cache.items():
            (OUT/(lang+'-'+arm+'-law.json')).write_text(json.dumps(vals,separators=(',',':'))+'\n')
        report=solve(lang,fit)
        report['seconds']=time.monotonic()-t
        (OUT/(lang+'-likelihood.json')).write_text(json.dumps(report,indent=2)+'\n')
        print(lang,report['seconds'],report['rotate_vs_prefer'],flush=True)
        from head_coverage import condition
        condition(lang,fit,tab)
