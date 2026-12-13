"""Joint count vectors under free transposition (no sign chart fitted)."""
from fold import *
from itertools import combinations,permutations

def vectors(x,y):
    return sorted((x[t],y[t]) for t in x.keys()|y.keys())

def common(x,y):
    shared=x.keys()&y.keys()
    return Counter((x[t],y[t]) for t in shared)

def tiny():
    count=0
    pairs=[(Counter(dict(enumerate(t[:3]))),Counter(dict(enumerate(t[3:]))))
           for t in product(range(3),repeat=6) if all(t[j]+t[j+3] for j in range(3))]
    for a,b in pairs:
        for c,d in pairs:
            if sorted(a.values())!=sorted(c.values()) or sorted(b.values())!=sorted(d.values()):continue
            expected=any(all(a[i]==c[j] and b[i]==d[j] for i,j in enumerate(p)) for p in permutations(range(3)))
            assert expected==(vectors(a,b)==vectors(c,d))
            assert expected==(common(+a,+b)==common(+c,+d))
            count+=1
    return count

def plants(h):
    for k,(i,j) in enumerate(combinations(range(9),2)):
        g=rng('joint',k)
        deck=list(range(83))
        g.shuffle(deck)
        a,b=[Counter({deck[t]:n for t,n in h[q].items()}) for q in (i,j)]
        want=vectors(h[i],h[j])
        assert vectors(a,b)==want and common(a,b)==common(h[i],h[j])
        for u,v in combinations(deck,2):
            if a[u]==a[v] or b[u]==b[v]:continue
            d=b.copy()
            d[u],d[v]=b[v],b[u]
            d=+d
            assert sorted(d.values())==sorted(b.values())
            assert vectors(a,d)!=want and common(a,d)!=common(a,b)
            break
        else:raise AssertionError

def hits(x,y):
    # Base 256 counts how many types have exactly k copies, no carry.
    f=[0]+[1<<(8*k) for k in range(1,len(y)+1)]
    want=sum(f[n] for n in y.values())
    size=sum(y.values())
    if len(f)<=size:f.extend(1<<(8*k) for k in range(len(f),size+1))
    seen=[0]*(max(x)+1)
    sig=0
    for i,t in enumerate(x):
        if i>=size:
            z=x[i-size]
            n=seen[z]
            sig+=f[n-1]-f[n]
            seen[z]-=1
        n=seen[t]
        sig+=f[n+1]-f[n]
        seen[t]+=1
        if sig==want:yield i+1-size

def main():
    start=perf_counter()
    count=tiny()
    _,yy,_=eyes()
    h=list(map(Counter,yy))
    plants(h)
    inv=json.loads((OUT/'inventory.json').read_text())['rows']
    found=[[] for _ in yy]
    for lang in BOOKS:
        vv=verse(lang)
        for s,r in product(range(2),repeat=2):
            key=f'{lang}-{s}{r}'
            stats=[[0]*9 for _ in range(2)]
            for q,w in enumerate(vv,1):
                x,b=literal(w,s,r)
                z=codes(x)
                for k,wire in enumerate(yy):
                    for i in hits(z,h[k]):
                        c=int(i not in b or i+len(wire) not in b)
                        stats[c][k]+=1
                        bag=Counter(x[i:i+len(wire)])
                        assert sorted(bag.values())==sorted(h[k].values())
                        found[k].append(([key,c,q,i],bag))
            assert stats==[[v[3] for v in group] for group in inv[key]]
    rows={}
    for s in '01':
        for lang in ['EN','FI','*']:
            for r in ('01*' if lang!='*' else '*'):
                key=lang+'-'+s+r
                g=[[(a,b) for a,b in group if (lang=='*' or a[0][:2]==lang) and a[0][3]==s and
                    (r=='*' or a[0][-1]==r)] for group in found]
                tests=[]
                for i,j in combinations(range(9),2):
                    exact=0
                    histogram=Counter()
                    vec=vectors(h[i],h[j])
                    target=common(h[i],h[j])
                    for (_,x),(_,y) in product(g[i],g[j]):
                        ok=vectors(x,y)==vec
                        assert ok==(common(x,y)==target)
                        exact+=ok
                        histogram[len(x)+len(y)-len(x.keys()&y.keys())]+=1
                    tests.append([i,j,len(g[i])*len(g[j]),exact,sum(v for q,v in histogram.items() if q<=83)])
                rows[key]=dict(placements=list(map(len,g)),pairs=tests)
                print(key,list(map(len,g)),[sum(t[j] for t in tests) for j in [2,3,4]],flush=True)
    save('joint',dict(rows=rows,elapsed=perf_counter()-start,tiny=count,plants=36,
                      starts=[[a for a,_ in g] for g in found]))
if __name__=='__main__':
    main()
