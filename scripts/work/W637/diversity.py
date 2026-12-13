"""Necessary conditions for arbitrary permutations with the same letter totals."""
from screen import sources,base,rng,pattern,OUT,link
from replay import windows,read,source
from collections import Counter
import itertools as it,time,json
from functools import lru_cache

def packs(a,b):
    ca,cb=Counter(a),Counter(b)
    return tuple(sorted(((ca[v],cb[v]) for v in set(ca)|set(cb)),key=lambda z:(sum(z),z),reverse=True))

@lru_cache(maxsize=300000)
def fits(items,bins):
    if not items:return not any(a+b for a,b,n in bins)
    if sum(min(a+b,n) for a,b,n in bins)<len(items):return False
    x,y=items[0]
    for i,(a,b,n) in enumerate(bins):
        if i and bins[i]==bins[i-1]:continue
        if n and x<=a and y<=b and (n>1 or (x,y)==(a,b)):
            new=list(bins);new[i]=a-x,b-y,n-1
            if fits(items[1:],tuple(sorted(new))):return True
    return False

def startfit(w,x,y):
    # Enumerate one letter per start class, using intersections of printed word inventories.
    g={};body=[];starts=[]
    for group,z in zip(w,[x,y]):
        off=0;t=[];h=[]
        for word in group:
            assert len(word)>1
            r=z[off];h.append(r)
            g[r]=g.get(r,set(word))&set(word)
            t+=z[off+1:off+len(word)]
            off+=len(word)
        body.append(t);starts.append(h)
    if set(g).intersection(sum(body,[])):return False
    items=packs(*body)
    keys=sorted(g,key=lambda r:len(g[r]))
    def rec(names):
        if len(names)==len(keys):
            residual=[]
            for group,h in zip(w,starts):
                counts=Counter(''.join(group))
                counts.subtract(names[r] for r in h)
                if min(counts.values())<0:return False
                residual.append(list(counts.elements()))
            bins=tuple(sorted((a,b,2) for a,b in packs(*residual)))
            return fits(items,bins)
        r=keys[len(names)]
        for c in sorted(g[r]-set(names.values())):
            names[r]=c
            if rec(names):return True
            del names[r]
        return False
    return rec({})

def run():
    start=time.monotonic()
    w=source();s,t=map(''.join,w)
    X,Y=[windows(read(),len(v)) for v in [s,t]]
    stats=[]
    for m in range(2):
        cap=m+2
        limits=[sum(min(k,cap) for k in Counter(v).values()) for v in (s,t,s+t)]
        bins=tuple(sorted((a,b,cap) for a,b in packs(s,t)))
        for i in range(1,25):
            r=rng('budget'+str(m),i)
            perm=link.scrambled(w,i)
            tags=[pattern(z,m)[0] for z in perm]
            names=dict(zip(dict.fromkeys(sum(tags,[])),r.sample(range(83),83)))
            a,b=[[names[c] for c in group] for group in tags]
            assert fits(packs(a,b),bins) and (not m or startfit(w,a,b))
        hist=Counter();n=Counter()
        L=[(p,x,set(x)) for p,i,x in X];R=[(q,y,set(y)) for q,j,y in Y]
        for p,x,a in L:
            for q,y,b in R:
                if p==q:continue
                k=len(a|b);hist[k]+=1
                if k>limits[2] or len(a)>limits[0] or len(b)>limits[1]:continue
                n['diversity']+=1
                if not fits(packs(x,y),bins):continue
                n['frequency']+=1
                if m and startfit(w,x,y):n['interior']+=1
        stats.append(dict(limits=limits,passed=n,hist=hist,local_min=[min(len(z) for _,_,z in seq) for seq in (L,R)]))
    # Independent union cardinality using integer bit masks on sorted ranks.
    a,b=sources()[1];assert w==[a,b]
    rows=base.eyes()
    U,V=[[(p,sum(1<<r for r in set(z))) for p,j,z in windows(dict(enumerate(rows)),l)] for l in [len(s),len(t)]]
    freq=Counter(bin(u|v).count('1') for p,u in U for q,v in V if p!=q)
    assert all(freq==d['hist'] for d in stats)
    d=dict(stats=stats,seconds=time.monotonic()-start)
    print(d)
    (OUT/'diversity.json').write_text(json.dumps(d,indent=1)+'\n')
if __name__=='__main__':run()
