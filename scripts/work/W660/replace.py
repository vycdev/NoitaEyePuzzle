"""One arbitrary replacement. Index outer flanks by their first/last 12 total letters."""
from source import *
from itertools import product,groupby
from functools import lru_cache

def variants(w,p,q):
    left=flags([w[:p]])
    right=flags([w[len(w)-q:]])
    z=0
    while z<q and right[z].upper()==right[0].upper():z+=1
    return sorted({left+right,left+right[:z].swapcase()+right[z:]})

def build(x):
    d=defaultdict(list)
    for h in range(13):
        for i,r in enumerate(x):
            for s in range(len(r)-11):
                for t in (range(s+12,len(r)+1) if 0<h<12 else [s+12]):
                    v=r[s:s+h]+r[t-(12-h):t]
                    d[h,code(v)].append((i,s,t))
    return d

def search(x):
    index=build(x)
    @lru_cache(32)
    def local(p,u):
        q=len(u)-p
        h=min(p,11) if q else 12
        sig=code(u[:h]+u[len(u)-(12-h):])
        key=code(u)
        out=[]
        for i,s,t in index[h,sig]:
            if p==0:s=t-q
            if q==0:t=s+p
            if s<0 or t>len(x[i]) or t-s<len(u):continue
            w=x[i][s:s+p]+x[i][t-q:t]
            if code(w)==key:
                assert pair(u,w)[0]==len(u)
                out.append((i,s,t,w))
        return out
    def solve(w,p,q):
        forms=variants(w,p,q)
        h=Counter();first=None
        for a,b in product(forms,repeat=2):
            u,v=local(p,a),local(p,b)
            if not u or not v:continue
            # Every common token must have the same rank on both sides.
            # Index all such equalities jointly before checking inequalities.
            common=sorted(set(a)&set(b))
            l,r=[tuple(t.index(c) for c in common) for t in (a,b)]
            d=defaultdict(list)
            for e in v:d[bytes(e[3][k] for k in r)].append(e)
            c=code(a+b)
            for i,s,t,g in u:
                for j,y,z,f in d.get(bytes(g[k] for k in l),()):
                    if i==j:continue
                    ok=code(g+f)==c
                    assert ok==(pair(a+b,g+f)[0]==len(c))
                    if ok:
                        if not first:first=[i,s,t,j,y,z,a,b]
                        h['all']+=1
                        h['late']+=min(s,y)>=23
                        h['sameFlag']+=a==b
        return h,first
    return solve

def tests():
    for k in range(1,25):
        r=rng('wild',k)
        p=r.randrange(1,12);q=12-p+r.randrange(5)
        w=''.join(r.choices('ABCDEFG',k=p+q+2))
        a,b=variants(w,p,q)[0],variants(w,p,q)[-1]
        keys=sorted(set(a+b))
        d=dict(zip(keys,r.sample(range(60),len(keys))))
        x,y=[bytes(map(d.get,t[:p]))+bytes([70]*n)+bytes(map(d.get,t[p:])) for n,t in enumerate((a,b),1)]
        assert search([x,y])(w,p,q)[0]['all']>0
        v=bytes([82 if c==d[a[0]] else c for c in y])
        assert pair(a+b,x[:p]+x[-q:]+v[:p]+v[-q:])[0]<len(a+b)
        assert not search([bytes(map(d.get,a)),bytes(82 if c==a[0] else d[c] for c in b)])(w,p,q)[0]['all']

def run():
    t0=time.perf_counter()
    tests()
    arms,lines,d,_=roster()
    solve=search(physical()[0])
    counter=defaultdict(Counter)
    examples={};tallies=defaultdict(Counter)
    target=Counter()
    for i,j in arms['word']:
        a,b=lines[i][0],lines[j][0]
        k,=[l for l,(v,z) in enumerate(zip(a,b)) if v!=z]
        target[i,len(''.join(a[:k])),len(''.join(a[k+1:]))]+=1
    for i,(r,a) in d.items():
        if r!=4:continue
        w=''.join(a)
        whole={(len(''.join(a[:k])),len(''.join(a[k+1:]))) for k in range(len(a))}
        for p in range(len(w)+1):
            for q in range(max(0,12-p),len(w)-p+1):
                h,ex=solve(w,p,q)
                for tag,n in [('all',1),('whole',int((p,q) in whole)),('original',target[i,p,q])]:
                    if not n:continue
                    counter[tag]['menus']+=n
                    if not ex:continue
                    counter[tag]['survivors']+=n
                    for k,v in h.items():counter[tag][k]+=v*n
                    tallies[tag][p+q]+=n*h['all']
                    if tag not in examples or p+q>sum(examples[tag][1:3]):examples[tag]=[i,p,q,ex]
    assert counter['original']['menus']==len(arms['word'])
    print(counter,tallies,examples,flush=True)
    save('replace',dict(counts=counter,lengths=tallies,first=examples,seconds=time.perf_counter()-t0))
if __name__=='__main__':run()
