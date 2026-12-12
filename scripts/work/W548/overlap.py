"""Two-direction overlap score and exact conditional permutation distribution."""
from screen import *
from single import rename, timings
from itertools import permutations, product
from math import factorial

def groups(sets):
    return [(i,j,sorted(a&b)) for (i,a),(j,b) in combinations(enumerate(sets),2) if len(a&b)>=2]

def component(left,right,names):
    f=d=diff=0
    for u,v in combinations(names,2):
        a,b=left[0][u]<left[0][v],right[0][u]<right[0][v]
        c,e=left[1][u]<left[1][v],right[1][u]<right[1][v]
        first=2 if a==b else -2
        last=(1 if a==e else -1)+(1 if b==c else -1)
        f+=first
        d+=first-last
        diff+=(a!=c)+(b!=e)
    return f,d,diff

def measure(x,sets,blocks):
    table=timings(x,sets)
    return tuple(map(sum,zip(*(component(table[i],table[j],s) for i,j,s in blocks))))

def independent(x,sets):
    # Project actual strings in both directions. No pair groups needed.
    out=[0,0,0]
    for i,w in enumerate(x):
        for u,v in combinations(sorted(sets[i]),2):
            pair=(u,v)
            first=next(k for k in w if k in pair)
            for j,names in enumerate(sets):
                if i==j or u not in names or v not in names: continue
                sub=[k for k in x[j] if k in pair]
                out[0]+=1 if first==sub[0] else -1
                out[1]+=2*((first==sub[0])-(first!=sub[-1]))
                out[2]+=sub[0]==sub[-1]
    return tuple(out)

def convolve(a,b):
    out=Counter()
    for (f,d),n in a.items():
        for (u,v),m in b.items():
            out[f+u,d+v]+=n*m
    return out

def exact(x,sets,blocks,obs):
    hist=inv=Counter({(0,0):1})
    table=timings(x,sets)
    seen=set()
    size=1
    parts=[]
    for i,j,names in blocks:
        used=set(product([i,j],names))
        assert not used & seen
        seen.update(used)
        def orders(k):
            return [tuple({a:z[b] for a,b in zip(names,p)} for z in table[k]) for p in permutations(names)]
        local=Counter(component(a,b,names)[:2] for a,b in product(orders(i),orders(j)))
        parts.append([NAMES[i],NAMES[j],names,component(table[i],table[j],names)])
        size*=factorial(len(names))**2
        hist=convolve(hist,local)
        for k in range(len(names)):
            inv=convolve(inv,Counter({(2*k-4*j,0):1 for j in range(k+1)}))
    assert sum(hist.values())==size
    marginal=Counter()
    for (f,d),n in hist.items(): marginal[f,0]+=n
    assert marginal==Counter({p:n*sum(inv.values()) for p,n in inv.items()})
    return dict(blocks=parts,size=size,upper=[sum(v for k,v in hist.items() if k[i]>=obs[i]) for i in range(2)],
                lower_f=sum(v for (f,d),v in hist.items() if f<=obs[0]),
                hist=[[*k,v] for k,v in sorted(hist.items())])

def experiment(x,fixed,sets,blocks,key,m):
    obs=measure(x,sets,blocks)
    assert obs==independent(x,sets)
    plan=setup(x,fixed)
    laws={}
    for law in ('N','label'):
        hist=Counter()
        for j in range(m):
            g=rng(f'overlap-{key}-{law}',j)
            w=draw(plan,g) if law=='N' else rename(x,sets,g)
            score1=measure(w,sets,blocks)
            if j<2: assert score1==independent(w,sets)
            hist[score1[:2]]+=1
        laws[law]=dict(hits=[sum(v for k,v in hist.items() if k[i]>=obs[i]) for i in range(2)],
                        hist=[[*k,v] for k,v in sorted(hist.items())] if key=='eye' else None)
    p=[(max(r['hits'][i] for r in laws.values())+1)/(m+1) for i in range(2)]
    adj=[min(1,max(6*min(p),5*v)) for v in p]
    return dict(obs=obs,laws=laws,holm=adj,call=min(obs[:2])>0 and max(adj)<=.05)

def run():
    t=time.monotonic()
    x,fixed=load()
    sets=[{v for v in s if w.count(v)>=2} for w,s in zip(x,eligible(x,fixed))]
    blocks=groups(sets)
    obs=measure(x,sets,blocks)
    out=dict(exact=exact(x,sets,blocks,obs),eye=experiment(x,fixed,sets,blocks,'eye',999))
    print({k:v for k,v in out['exact'].items() if k!='hist'},obs,flush=True)
    for arm in ['common','independent']:
        cases=[]
        for i in range(24):
            y=plant(setup(x,fixed),sets,rng('overlap-'+arm,i),arm=='common')
            cases.append(experiment(y,fixed,sets,blocks,f'{arm}-{i}',199))
        out[arm]=cases
        print(arm,sum(c['call'] for c in cases),flush=True)
    out['seconds']=time.monotonic()-t
    (OUT/'overlap.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(out['seconds'])

if __name__=='__main__': run()
