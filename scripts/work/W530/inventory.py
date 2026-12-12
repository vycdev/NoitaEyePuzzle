"""Matched inventories with imperfect motifs and actual selection error."""
from itertools import combinations
from screen import *

stock=[Counter(w[i] for i in q) for w,q in zip(X,K)]
pool=sorted(a for a,n in sum(stock[:5],Counter()).items() if n>=4)
doses=(1,4,8,16)

def training(r,c):
    for attempt in range(1,10001):
        rem=[s.copy() for s in stock[:5]]
        fixed=[{} for _ in train]
        for a in c:
            where=[p for p in train for _ in range(rem[p][a])]
            p,q=r.sample(where,2)
            options=sorted(b for b in rem[p] if b not in c and rem[p][b]>=1+(p==q) and rem[q][b]>0)
            if not options: break
            b=r.choice(options)
            for t in (p,q):
                sites=[j for j in E[t] if j not in fixed[t] and j+1 not in fixed[t]]
                if not sites: break
                j=r.choice(sites)
                fixed[t][j]=a; fixed[t][j+1]=b
                rem[t][a]-=1; rem[t][b]-=1
        if sum(map(len,fixed))!=24: continue
        x=[]
        for p in train:
            w=X[p].copy()
            for i,v in fixed[p].items(): w[i]=v
            free=sorted(set(K[p])-fixed[p].keys()); z=list(rem[p].elements())
            assert len(z)==len(free)
            for _ in range(40):
                r.shuffle(z)
                for i,v in zip(free,z): w[i]=v
                if legal(w): break
            else: break
            x.append(w)
        if len(x)<5: continue
        succ={a:[x[p][i+1] for p in train for i in E[p] if x[p][i]==a] for a in c}
        if min(map(len,succ.values()))<4: continue
        assert all(len(set(v))<len(v) for v in succ.values())
        return x,attempt
    raise RuntimeError('training cap')

def held(r,c,dose,p):
    a=[v for v in stock[p].elements() if v in c]
    b=[v for v in stock[p].elements() if v not in c]
    ends=sorted(F[p]); other=sorted(set(K[p])-F[p])
    mass=[math.comb(len(ends),h)*math.comb(len(other),len(a)-h)*dose**h
          for h in range(min(len(a),len(ends))+1)]
    for _ in range(10000):
        j=r.randrange(sum(mass))
        h=0
        while j>=mass[h]:
            j-=mass[h]; h+=1
        hits=r.sample(ends,h)+r.sample(other,len(a)-h)
        rest=sorted(set(K[p])-set(hits))
        r.shuffle(a); r.shuffle(b)
        w=X[p].copy()
        for i,v in zip(hits+rest,a+b): w[i]=v
        if legal(w):
            assert h==sum(w[i] in c for i in F[p])
            return w
    raise RuntimeError('held cap')

def one(case):
    r=rng('inventory-train',case)
    c=r.sample(pool,6)
    x,attempt=training(r,c)
    chosen=select(x)
    data=[]
    for d in doses:
        r=rng('inventory-'+str(d),case)
        y=x+[held(r,c,d,p) for p in test]
        for p in range(9):
            assert legal(y[p]) and Counter(y[p])==Counter(X[p])
            assert all(y[p][i]==X[p][i] for i in range(len(X[p])) if i not in K[p])
        data.append(y)
    observed=[score(y,chosen,F) for y in data]
    vals=[sum(t[-1] for t in rows) for rows in observed]
    nref=rng('inventory-N',case); rand=rng('inventory-flags',case)
    nh=[1]*4; fh=[1]*4
    for _ in range(999):
        z=[shuffle(w,p,nref) for p,w in enumerate(data[0])]
        cls=select(z)
        v=sum(t[-1] for t in score(z,cls,F))
        f=flags(rand)
        for j,y in enumerate(data):
            nh[j]+=len(cls)<6 or v>=vals[j]
            fh[j]+=sum(t[-1] for t in score(y,chosen,f))>=vals[j]
    results=[]
    for j,y in enumerate(data):
        pos=sum(t[-1]>0 for t in observed[j])
        oracle=sum(t[-1]>0 for t in score(y,c,F))
        ok=pos>=3 and max(nh[j],fh[j])<=50 and min(nh[j],fh[j])<=25
        results.append([pos,oracle,nh[j],fh[j],int(ok)])
    coverage=[sum(stock[p][a] for a in c) for p in test]
    return [c,chosen,coverage,attempt,results]

if __name__=='__main__':
    part=int(sys.argv[1])
    start=time.monotonic()
    cases=[]
    for i in range(part,512,2):
        cases.append(one(i))
        if len(cases)%32==0: print(len(cases),time.monotonic()-start,flush=True)
    rep=dict(pool=pool,doses=doses,cases=cases,seconds=time.monotonic()-start)
    (OUT/f'inventory_{part}.json').write_text(json.dumps(rep,separators=(',',':'))+'\n')
