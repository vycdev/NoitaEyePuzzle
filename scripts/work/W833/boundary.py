"""Full 37-rank controls. Each panel group contains both languages."""
from model import *
import decision as D
from collections import Counter
from itertools import combinations

@lru_cache(1024)
def normal(s):
    # Pick a member to map to zero. This removes translation from the
    # enumeration. Return the least mask in this normalized orbit.
    return min(sum(1<<((x-y)*u%82) for x in s) for y in s for u in UNITS)

def place(s,tails):
    if not tails: return True
    y=next(iter(tails))
    # Every singleton must be contained in a lift of the common support.
    return any(all(((t-y)*u+x)%82 in s for t in tails) for u in UNITS for x in s)

def independent(candidates,tails):
    full=all(len(s)==37 for a,b,c,d,s in candidates)
    if full:
        ids=[normal(tuple(sorted(s))) for a,b,c,d,s in candidates]
    for i,j in combinations(range(len(candidates)),2):
        a,b,_,_,s=candidates[i]
        c,d,_,_,t=candidates[j]
        if math.gcd(a*d-b*c,82)!=1: continue
        if full:
            if ids[i]==ids[j] and place(s,tails): return True
        else:
            for u in UNITS:
                for r in range(82):
                    joined=s|{(u*x+r)%82 for x in t}
                    if len(joined)>37: continue
                    if any(len({(v*x+q)%82 for x in joined}|tails)<=37
                           for v in UNITS for q in range(82)): return True
    return False

def run(cell,par,xs):
    B=cell.deck
    zs=[forward(x,*par) for x in xs]
    msgs=[wire(cell,B,z,[B[p+74],66,5][:cell.h]) for p,z in enumerate(zs)]
    assert trace(cell,B,msgs)==(zs,[])
    h,hits,dur=D.both(zs)
    bank=list(D.candidates(zs,h,hits))
    for j in (0,2):
        k=D.row_index(h,par[0][j:j+2],par[1][j:j+2])
        assert hits[k,-1]==0
    tails=set(endpoints(zs))
    w=D.restore(bank,tails,82,37)
    assert bool(w)==independent(bank,tails)
    if w:
        D.replay(zs,w,82,37)
        for msg,z in zip(msgs,zs):
            assert wire(cell,B,forward(decode(z,*w),*w),msg[:cell.h])==msg
    return dict(sizes=dict(Counter(len(s) for *_,s in bank)),fit=bool(w))

def build(src,i,even=False):
    cell=CELLS[i%36]
    r=rng(f'boundary/{i}/{int(even)}')
    key=KEYS[i%8]
    wordbook=S.keyed(ALPHA['FI'],key)
    while True:
        M=tuple(r.randrange(82) for _ in range(4))
        if math.gcd(det(M),82)==1: break
    N=tuple(r.randrange(82) for _ in range(4))
    b=(r.randrange(82),r.randrange(82))
    par=(M,N,b)
    X=r.sample(range(0,82,2 if even else 1),37)
    xs=[]
    for p,size in enumerate((99,103,118,102,137,124,119,120,114)):
        lang=LANGS[(p+i)%2]
        text=src[lang][0]
        n=size-cell.h
        start=r.randrange(len(text)-n+1)
        vals=[X[wordbook.index(c)] for c in text[start:start+n]]
        xs.append(vals)
    # Force all values in each pair position, without fixing their pairing.
    for j in (0,1):
        for (p,t),v in zip(r.sample([(p,t+j) for p,x in enumerate(xs)
                                for t in range(0,len(x)-1,2)],37),r.sample(X,37)):
            xs[p][t]=v
    assert all({x[t+j] for x in xs for t in range(0,len(x)-1,2)}==set(X) for j in (0,1))
    good=run(cell,par,xs)
    assert good['fit']
    if even:
        pos=next(p for p,x in enumerate(xs) if len(x)%2)
        xs[pos][-1]=1
        assert {k%2 for k in endpoints(xs)}=={0,1}
    else:
        parity=Counter(v%2 for v in X)
        minority=min(parity,key=parity.get)
        old=next(x for x in X if x%2==minority)
        new=next(x for x in range(82) if x not in X and x%2!=minority)
        for x in xs:
            for t in range(1,len(x),2):
                if x[t]==old: x[t]=new
        assert sorted(parity.values())!=sorted(Counter(x%2 for x in set(X)-{old}|{new}).values())
    changed=run(cell,par,xs)
    return dict(cell=cell.tag,keyword=key,even=even,original=good,changed=changed)

if __name__=='__main__':
    start=time.perf_counter()
    src=S.sources()
    bank=[build(src,i) for i in range(48)]+[build(src,i,True) for i in range(12)]
    print(Counter((s['even'],s['changed']['fit']) for s in bank))
    save('boundary.json',dict(cases=bank,child_s=D.child(),**timed(start)))
