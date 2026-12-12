"""Placement probabilities and end-to-end sensitivity to lost ties."""
from screen import *
from math import comb,prod
from fractions import Fraction


def geometry(rows,masks,w):
    full,free=[[{s for p,s in places(rows,m,w) if p==i} for i in range(9)] for m in masks]
    ways=Counter({(0,0):1})
    for i in range(9):
        nxt=ways.copy()
        for (k,v),n in ways.items():
            nxt[k+1,v+1]+=n*len(free[i])
            nxt[k+1,v]+=n*(len(full[i])-len(free[i]))
        ways=nxt
    out={}
    for k in range(4,10):
        subset=Fraction()
        clock=Fraction()
        numer=denom=0
        for ids in combinations(range(9),k):
            n=prod(len(full[i]) for i in ids)
            ok=sum(prod(len(free[i]) if i in chosen else len(full[i])-len(free[i])
                        for i in ids)
                   for t in range(4,k+1) for chosen in combinations(ids,t))
            numer+=ok
            denom+=n
            subset+=Fraction(ok,n)
            starts=set.intersection(*(full[i] for i in ids))
            clock+=Fraction(sum(sum(s in free[i] for i in ids)>=4 for s in starts),len(starts))
        assert numer==sum(ways[k,v] for v in range(4,k+1))
        assert denom==sum(ways[k,v] for v in range(k+1))
        out[k]=dict(panel=float(subset/comb(9,k)),config=float(Fraction(numer,denom)),
                    common=float(clock/comb(9,k)),numer=numer,denom=denom)
    return out


def packet(rows,mask,eligible,n,kind,case,context=False):
    r=rng(f'dose-{n}-{kind}',case)
    ids=r.sample(list(eligible),n)
    roles=list(range(18))+list(range(6))
    while True:
        r.shuffle(roles)
        if no_doubles(roles):
            break
    shared=r.randrange(6)
    damaged=r.choice(ids)
    plants={}
    losses=[]
    for i in ids:
        lose={'clean':[], 'one':r.sample(range(6),1), 'two':r.sample(range(6),2),
              'shared':[shared], 'single':[shared] if i==damaged else []}[kind]
        x=roles.copy()
        for j,v in enumerate(lose):
            x[r.choice([a for a,y in enumerate(x) if y==v])]=18+j
        plants[i]=(r.choice(eligible[i]),code(x))
        losses.append(tuple(sorted(lose)))
    x=draw(rows,mask,r,plants)
    if context:
        return x,plants,roles,shared
    blocks=[x[i][s:s+24] for i,(s,_) in plants.items()]
    assert all(bij(u,key) for u,(_,key) in zip(blocks,plants.values()))
    exact=max(Counter(losses).values())>=4 and kind!='two'
    def seen(w,t):
        return any(w-len(set(u[t:t+w]))>=5 and
                   sum(bij(u[t:t+w],v[t:t+w]) for v in blocks)>=4 for u in blocks)
    assert exact==seen(24,0)
    return x,exact,any(seen(18,t) for t in range(7))


def main():
    start=time.perf_counter()
    rows,_,masks=inputs()
    mask=masks[1]
    result=dict(geometry={w:geometry(rows,masks,w) for w in W},arms={})
    starts=[places(rows,mask,w) for w in W]
    eligible=defaultdict(list)
    for i,s in starts[1]:
        eligible[i].append(s)
    assert len(eligible)==5
    for i in eligible:
        hist=Counter(v for j,v in enumerate(rows[i]) if j not in mask[i])
        assert len(hist)>=20 and sum(v>=2 for v in hist.values())>=6
    for n in (4,5):
        for kind in ('clean','one','two','shared','single'):
            tally=Counter()
            for case in range(256):
                x,exact,short=packet(rows,mask,eligible,n,kind,case)
                hit=[scan(x,mask,w,p)[0][0]>=4 for w,p in zip(W,starts)]
                assert (not exact or hit[1]) and (not short or hit[0])
                for name,flag in zip(('w18','w24','w28','exact','sub18','any','other'),
                                     hit+[exact,short,any(hit),any(hit) and not (exact or short)]):
                    tally[name]+=int(flag)
            rate={'clean':1,'shared':1,'single':int(n==5),'two':0,
                  'one':6*sum(comb(n,j)*5**(n-j) for j in range(4,n+1))/6**n}[kind]
            tally['exact_probability']=rate
            result['arms'][str(n)+'-'+kind]=tally
            print(n,kind,tally,flush=True)
    result['seconds']=time.perf_counter()-start
    (OUT/'power.json').write_text(json.dumps(result,indent=1)+'\n')
    print(result['seconds'])


if __name__=='__main__':
    main()
