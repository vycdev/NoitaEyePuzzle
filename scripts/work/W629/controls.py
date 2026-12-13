"""Exploratory controls for free inter-slot gaps."""
import time, json
from itertools import permutations, product
from collections import Counter, defaultdict
from gaps import data, lcs, OUT, pattern, intro, tail, failure
from screen import c, rng


def common(x,n):
    index=defaultdict(list)
    for p,row in x.items():
        for i in range(len(row)-n+1):
            index[tuple(row[i:i+n])].append((p,i))
    return [(p,i,q,j) for w,g in index.items() if len(g)>1
            for (p,i),(q,j) in permutations(g,2) if p!=q]


def hits(x,full=False):
    act=[z for z in common(x,5) if min(z[1],z[3])>=7]
    h=[]
    hist=Counter()
    if not act: return h,hist
    loc=defaultdict(list)
    for p,i,q,j in common(x,2):
        if min(i,j)>=5: loc[p,q].append((i,j))
    for p,i,q,j in act:
        a,b=x[p],x[q]
        for r,s in loc[p,q]:
            if r+2>i or s+2>j: continue
            w=a[r:r+2]+a[i:i+5]
            if len(set(w))<7: continue
            for f in range(r-4):
                if not full and a[f]!=w[3]: continue
                u=a[f:f+5]
                if len(set(u))!=5 or set(u)&set(w[:2]) or len(set(u)&set(w))!=1: continue
                for g in range(s-4):
                    if not full and b[g]!=u[1]: continue
                    v=b[g:g+5]
                    if len(set(v+w))!=12 or len(set(u+v))!=9: continue
                    new,=set(u)&set(v)
                    art,=set(u)&set(w)
                    key=u.index(new),v.index(new),u.index(art),w.index(art)-2
                    hist[key]+=1
                    if key==(1,0,0,1):
                        z=pattern([intro[0]]+tail,'words')+pattern([intro[1]]+tail,'words')
                        assert failure(z,u+w+v+b[s:s+2]+b[j:j+5])[1]==24
                        h.append([p,f+1,r+1,i+1,q,g+1,s+1,j+1])
    return h,hist


def draw(x,free,arm,i):
    r=rng(arm,i)
    y={}
    for p,row in x.items():
        v=row[:]
        while True:
            z=[row[j] for j in free[p]]
            r.shuffle(z)
            for j,u in zip(free[p],z): v[j]=u
            if all(a!=b for a,b in zip([66]+v,v)): break
        assert sorted(v)==sorted(row)
        y[p]=v
    return y


def main():
    start=time.monotonic()
    x=data()
    chart=sorted({66}.union(*map(set,x.values())))
    assert c.eyes()==[[chart.index(v) for v in row] for row in x.values()]
    bounds={p+q:lcs(x[p][19:],x[q][21:]) for p,q in permutations(x,2)}
    free={p:list(range(len(row))) for p,row in x.items()}
    protected={p:set(range(23)) for p in x}
    for p,i,q,j in common(x,5): protected[p].update(range(i,i+5))
    loose={p:sorted(set(free[p])-protected[p]) for p in x}
    h,hist=hits(x,True)
    assert h==hits(x)[0] and len(h)==2
    assert sum(hist.values())*6912==11930112
    assert not any(r==f+5 and i==r+2 and s==g+5 and j==s+2 for p,f,r,i,q,g,s,j in h)
    orders=Counter(hist[u,v,a,b] for u,v,a,b in product(range(5),repeat=4) if u!=a)
    out=dict(printed=h,orders=orders,trim=bounds,protected={p:len(w) for p,w in protected.items()})
    for arm,idx in [('gapN',free),('gapFixed',loose)]:
        counts=Counter()
        for i in range(1,1000):
            y=draw(x,idx,arm,i)
            count=len(hits(y)[0])
            if i<=3: assert count==len(hits(y,True)[0])
            counts[count]+=1
        out[arm]=counts
    out['seconds']=time.monotonic()-start
    print(h,orders,max(bounds.values()),out['protected'],out['gapN'],out['gapFixed'],out['seconds'])
    (OUT/'controls.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__': main()
