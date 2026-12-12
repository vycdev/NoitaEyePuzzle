"""Simultaneous 5/4 partitions, refitting both selectors on each packet."""
from screen import *
from itertools import combinations
from functools import lru_cache

P=range(9)
folds=[(s,tuple(p for p in P if p not in s)) for s in combinations(P,5)]
scale=math.lcm(*(x for p in P for x in (len(F[p]),len(K[p])-len(F[p]))))
end=[scale//len(f) for f in F]
other=[scale//(len(q)-len(f)) for q,f in zip(K,F)]
assert len(folds)==126

@lru_cache(None)
def key(h,d):
    return Fraction(d,h),-h

def train_all(x,verify):
    edges=[]; hist=[]
    for p in P:
        a=[0]*83; b=[0]*83
        for i in E[p]:
            m=x[p][i]; a[m]+=1; b[m]|=1<<x[p][i+1]
        hist.append(a); edges.append(b)
    rows=[]
    for tr,te in folds:
        a,b,c,d,e=(hist[p] for p in tr)
        u,v,w,y,z=(edges[p] for p in tr)
        pairs=[]
        for i in range(83):
            h=a[i]+b[i]+c[i]+d[i]+e[i]
            if h>=4:
                div=bin(u[i]|v[i]|w[i]|y[i]|z[i]).count('1')
                pairs.append((key(h,div),i))
        divs=tuple(i for k,i in sorted(pairs)[:6])
        freq=tuple(i for k,i in sorted((k[1],i) for k,i in pairs)[:6])
        nr=min(6,sum(k[0]<1 for k,i in pairs))
        if verify:
            pool=defaultdict(list)
            for p in tr:
                for j in K[p]:
                    if j+1 in K[p]: pool[x[p][j]].append(x[p][j+1])
            eligible=[i for i in pool if len(pool[i])>=4]
            alt=sorted(eligible,key=lambda i:(len(set(pool[i]))/len(pool[i]),-len(pool[i]),i))
            assert list(divs)==alt[:6]
            assert list(freq)==sorted(eligible,key=lambda i:(-len(pool[i]),i))[:6]
            assert nr==sum(len(set(pool[i]))<len(pool[i]) for i in divs)
        rows.append((te,divs,freq,nr))
    return rows

def weights(x,rows):
    # Number of training sets nominating each label when panel p is out.
    a=[[0]*83 for p in P]; b=[[0]*83 for p in P]
    for te,c,f,_ in rows:
        if len(c)<6: continue
        for p in te:
            for i in c: a[p][i]+=1
            for i in f: b[p][i]+=1
    val=[]
    for p in P:
        val.append([(a[p][i],a[p][i]-b[p][i]) for i in x[p]])
    return val

def aggregate(val,flags):
    t=u=0
    for p in P:
        a=b=0
        for i in K[p]:
            d,f=val[p][i]
            a+=d; b+=f
        t-=a*other[p]; u-=b*other[p]
        for i in flags[p]:
            d,f=val[p][i]
            t+=d*(end[p]+other[p]); u+=f*(end[p]+other[p])
    return t,u

def direct(x,rows,flags):
    a=b=0; report=[]
    for te,c,f,nr in rows:
        v=[]
        if len(c)==6:
            for rule in (c,f):
                z=[]
                for p in te:
                    n=len(flags[p]); m=len(K[p])-n
                    h=sum(x[p][i] in rule for i in flags[p])
                    t=sum(x[p][i] in rule for i in K[p])
                    z.append((h*(n+m)-n*t)*scale//(n*m))
                v.append(z)
            a+=sum(v[0]); b+=sum(v[1])
        report.append((te,c,f,nr,v))
    return (a,a-b),report

def evaluate_folds(x,arm,case,reps=999):
    rows=train_all(x,True)
    val=weights(x,rows)
    obs=aggregate(val,F)
    check,info=direct(x,rows,F)
    assert check==obs
    hits=[0]*4
    for j in range(2):
        r=rng('fold-'+arm+('-N' if j==0 else '-flags'),case)
        for k in range(reps):
            verify=arm=='eye' or k==0
            if j==0:
                y=[shuffle(w,p,r) for p,w in enumerate(x)]
                choices=train_all(y,verify)
                result=aggregate(weights(y,choices),F)
                if verify: assert direct(y,choices,F)[0]==result
            else:
                f=[{i for g in G[p] for i in r.sample(g,len(F[p].intersection(g)))} for p in P]
                result=aggregate(val,f)
                if verify: assert direct(x,rows,f)[0]==result
            for t in (0,1): hits[2*j+t]+=result[t]>=obs[t]
    prob=[(1+h)/(1+reps) for h in hits]
    call=min(obs)>0 and all(p*(4-j)<=.05 for j,p in enumerate(sorted(prob)))
    report=dict(raw=obs,mean=[t/(504*scale) for t in obs],p=prob,call=call,defined=sum(len(c)==6 for _,c,_,_ in rows))
    if arm=='eye': report.update(folds=info,scale=scale)
    return report

def place(p,r,maximize):
    """Count suffix matchings, then sample exactly by their sizes."""
    e=E[p]
    @lru_cache(None)
    def dp(i,n):
        if not n: return (0,1)
        if i>=len(e): return (-100,0)
        a,s=dp(i+1,n)
        b,t=dp(i+1+(e[i]+1 in e),n-1)
        b+=int(maximize and e[i] in F[p])
        return max(a,b),s*(a>=b)+t*(b>=a)
    i=0; n=6; sites=[]
    goal,count=dp(i,n)
    assert count>0
    while n:
        best,num=dp(i,n)
        a,s=dp(i+1,n)
        if r.randrange(num)<s*(a==best): i+=1
        else:
            sites.append(e[i]); n-=1; i+=1+(e[i]+1 in e)
    assert not maximize or len(set(sites)&F[p])==goal
    r.shuffle(sites)
    return sites

def packets(case):
    r=rng('fold-controls',case)
    bank=r.sample(range(83),12)
    rest=sorted(set(range(83))-set(bank))
    x=[]; z=[]
    for p in P:
        bg=r.choices(rest,k=len(K[p])-12)
        for data,maximize in ((x,True),(z,False)):
            for _ in range(10000):
                sites=place(p,r,maximize)
                y=X[p].copy()
                r.shuffle(bg)
                for i,v in zip(sorted(set(K[p])-set(sites)-{i+1 for i in sites}),bg): y[i]=v
                for j,i in enumerate(sites): y[i:i+2]=[bank[j],bank[6+j]]
                if legal(y): break
            else: raise RuntimeError('placement cap')
            data.append(y)
        assert Counter(x[p])==Counter(z[p])
    return bank,x,z,[shuffle(w,p,r) for p,w in enumerate(X)]

if __name__=='__main__':
    start=time.monotonic()
    arm=sys.argv[1]
    result={}
    if arm=='eye':
        result=evaluate_folds(X,arm,0)
        print({k:v for k,v in result.items() if k!='folds'})
    else:
        for i in range(int(arm),24,2):
            bank,x,z,h=packets(i)
            result[i]=dict(bank=bank)
            for label,w in zip(('positive','negative','uniform'),(x,z,h)):
                result[i][label]=evaluate_folds(w,label,i)
            print(i, [result[i][k]['call'] for k in ('positive','negative','uniform')],time.monotonic()-start,flush=True)
    result['seconds']=time.monotonic()-start
    (OUT/('folds_'+arm+'.json')).write_text(json.dumps(result,separators=(',',':'))+'\n')
