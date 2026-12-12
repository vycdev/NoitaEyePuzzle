"""Exploratory post-selection check of the largest additive sign contribution."""
from folds import *

def train_fast(x,verify=False):
    # Compress training counts and follower incidence into separate lanes.
    # There are fewer than 512 edges, so floor(2^20*d/h) distinguishes any
    # unequal ratios (their separation is at least 1/511^2).
    assert sum(map(len,E))<512
    stat=[]
    for p in P:
        a=[0]*83; b=[0]*83
        for i in E[p]:
            m=x[p][i]; a[m]+=1; b[m]|=1<<x[p][i+1]
        stat.append((a,b))
    out=[]
    for tr,te in folds:
        (a,u),(b,v),(c,w),(d,y),(e,z)=(stat[p] for p in tr)
        choices=[]
        for i in range(83):
            h=a[i]+b[i]+c[i]+d[i]+e[i]
            if h>=4:
                div=bin(u[i]|v[i]|w[i]|y[i]|z[i]).count('1')
                choices.append(((div<<20)//h,-h,i))
        out.append(tuple(t[2] for t in sorted(choices)[:6]))
    if verify: assert out==[r[1] for r in train_all(x,True)]
    return out

def counts(out):
    w=[[0]*83 for p in P]
    for (_,te),c in zip(folds,out):
        if len(c)==6:
            for p in te:
                for a in c: w[p][a]+=1
    return w

def contribution(x,w,f):
    sums=[0]*83
    for p in P:
        for i in K[p]:
            a=x[p][i]
            sums[a]+=w[p][a]*(end[p] if i in f[p] else -other[p])
    return sums

def replay(x,out,f):
    totals=[0]*83
    for (_,te),c in zip(folds,out):
        if len(c)<6: continue
        for p in te:
            for a in c:
                h=sum(x[p][i]==a for i in f[p])
                b=sum(x[p][i]==a for i in K[p])-h
                m=len(f[p]); n=len(K[p])-m
                totals[a]+=(n*h-m*b)*scale//(m*n)
    return totals

def reference(x,case):
    r=rng('max-N',case)
    values=[]
    for i in range(999):
        y=[shuffle(w,p,r) for p,w in enumerate(x)]
        verify=i==0 or (case=='eye' and i%20==0)
        out=train_fast(y,verify)
        a=contribution(y,counts(out),F)
        if verify: assert replay(y,out,F)==a
        values.append(max(a))
    return values

def examine(x,case,arm,ref):
    out=train_fast(x,True)
    w=counts(out)
    v=contribution(x,w,F)
    assert v==replay(x,out,F)
    top=max(v); winner=v.index(top)
    r=rng('max-flags-'+arm,case)
    hits=0
    for i in range(999):
        f=[{i for g in G[p] for i in r.sample(g,len(F[p].intersection(g)))} for p in P]
        alt=contribution(x,w,f)
        if i==0 or (case=='eye' and i%20==0): assert replay(x,out,f)==alt
        hits+=max(alt)>=top
    pvals=[(1+sum(a>=top for a in ref))/1000,(1+hits)/1000]
    rows=[]
    for p in P:
        sites=[[i,i in F[p],x[p][i+1] if i in E[p] else None] for i in K[p] if x[p][i]==winner]
        score=w[p][winner]*sum(end[p] if flag else -other[p] for _,flag,_ in sites)
        rows.append([names[p],sites,w[p][winner],score])
    assert sum(t[-1] for t in rows)==top
    pos=sum(t[-1]>0 for t in rows)
    d=dict(winner=winner,score=top/(504*scale),p=pvals,pos=pos,call=pos>=3 and min(pvals)<=.025 and max(pvals)<=.05)
    if case=='eye':
        d.update(rows=rows,scale=504*scale)
        original=json.loads((OUT/'influence.json').read_text())['1']['by_rank']
        assert all(abs(original.get(str(i),0)-a/(504*scale))<1e-14 for i,a in enumerate(v))
    return d

def controls(case):
    r=rng('max-pair',case)
    a,b=r.sample(range(83),2); pool=sorted(set(range(83))-{a,b})
    pos=[]; neg=[]
    for p in P:
        bg=r.choices(pool,k=len(K[p])-2)
        for dest,edges in ((pos,sorted(F[p].intersection(E[p]))),(neg,E[p])):
            for _ in range(10000):
                j=r.choice(edges)
                y=X[p].copy()
                y[j:j+2]=a,b
                r.shuffle(bg)
                for i,v in zip(sorted(set(K[p])-{j,j+1}),bg): y[i]=v
                if legal(y): break
            else: raise RuntimeError('placement cap')
            dest.append(y)
        assert Counter(pos[p])==Counter(neg[p])
    return a,b,pos,neg

if __name__=='__main__':
    start=time.monotonic()
    part=int(sys.argv[1])
    rep={}
    if part==0:
        rep['eye']=examine(X,'eye','eye',reference(X,'eye'))
        print(rep['eye'],flush=True)
    for case in range(part,24,2):
        a,b,x,z=controls(case)
        ref=reference(x,case)
        pos=examine(x,case,'positive',ref); neg=examine(z,case,'negative',ref)
        rep[case]=dict(plant=[a,b],positive=pos,negative=neg)
        print(case,pos['call'],neg['call'],time.monotonic()-start,flush=True)
    rep['seconds']=time.monotonic()-start
    (OUT/f'maximum_{part}.json').write_text(json.dumps(rep,indent=1)+'\n')
