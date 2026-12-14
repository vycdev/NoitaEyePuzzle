from front import *
import importlib.util
spec=importlib.util.spec_from_file_location('sampler','scripts/work/W606/main.py')
sampler=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sampler)
X,R=sampler.load()
B=sampler.blocks(R,'M')

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W653|{arm}|{i}'.encode()).digest(),'big'))

def spans(x):
    return [(p,a,x[p][a:b]) for p,a,b in R]

def draw(arm,i):
    x=sampler.shuffle(X,B,rng(arm,i))
    audit(x)
    return x

def audit(x):
    for p,I in B:
        assert sorted(x[p])==sorted(X[p])
        assert all(x[p][j]==X[p][j] for j in range(len(x[p])) if j not in I)
        assert sampler.legal(x[p])

def plant(i):
    x=draw('pos',i)
    r=rng('edit',i)
    keys=list(range(83))
    r.shuffle(keys)
    table={v:k%4 for k,v in enumerate(keys)}
    def bad(panel):
        # Record all four endpoint clocks per violation.
        invalid=[]
        for p,a,b in R:
            if p!=panel:continue
            live=[{} for _ in range(4)]
            for j in range(a,b):
                v=x[p][j]
                d=table[v]
                if v in live[d]:
                    start=live[d].pop(v)
                    for w,left in live[d].items():
                        if (left>start)==(d<2):
                            invalid.extend([left,start,j,x[p].index(w,j+1,b)])
                if v in x[p][j+1:b]:live[d][v]=j
        return invalid
    err=[bad(p) for p in range(9)]
    start=sum(map(len,err))//4
    accepted=0
    for attempt in range(10001):
        if not any(err):break
        if attempt==10000:raise TimeoutError((i,err))
        p=r.choice([p for p in range(9) if err[p]])
        a=r.choice(err[p])
        b=r.choice(B[p][1])
        m=x[p]
        if m[a]==m[b]:continue
        m[a],m[b]=m[b],m[a]
        if sampler.legal(m):
            new=bad(p)
            if len(new)<len(err[p]) or (len(new)==len(err[p]) and r.random()<.25):
                err[p]=new
                accepted+=1
                continue
        m[a],m[b]=m[b],m[a]
    audit(x)
    assert simulate(spans(x),table,2)
    return x,dict(attempts=attempt,accepted=accepted,start=start)

def compact(g):
    v=[i for i in g[0] if g[0][i] or g[1][i]]
    return [{i:d[i] for i in v} for d in g]

def cost(x):
    runs=spans(x)
    g,_,n=conflicts(runs)
    h,_=sweep(runs)
    assert g==h
    a,b=compact(g),compact(h)
    assert a[0]
    def feasible(k):
        for s in sorted(range(k+1),key=lambda j:abs(k-2*j)):
            r=first(a,s,k-s)
            assert r['status']!='UNKNOWN'
            if r['status']=='SAT':
                r['route'].update(dict.fromkeys(g[0].keys()-a[0].keys(),0))
                check(r,runs,s,k-s,n)
                return True
        return False
    k=6
    if feasible(k):
        while feasible(k-1):k-=1
    else:
        k+=1
        while not feasible(k):k+=1
    for s in range(k):
        assert second(b,s,k-1-s)['status']=='UNSAT'
    return k

def group(x,arm,n):
    t=cost(x)
    hist=Counter(cost(draw(arm,j)) for j in range(n))
    count=1+sum(v for k,v in hist.items() if k<=t)
    return dict(cost=t,hist=hist,p=count/(n+1),call=20*count<=n+1)

if __name__=='__main__':
    first=Native('typed')
    second=Native('partition')
    start=time.perf_counter()
    d=dict(pos=[],neg=[])
    for i in range(24):
        x,z=plant(i)
        y=draw('neg',i)
        a=group(x,f'pos{i}-M',199)
        b=group(y,f'neg{i}-M',199)
        d['pos'].append(dict(z,**a))
        d['neg'].append(b)
        print(i,z,a,b,round(time.perf_counter()-start,2),flush=True)
    d['eye']=group(X,'eye-M',999)
    d['wall']=time.perf_counter()-start
    print(d['eye'],d['wall'])
    (out/'sensitivity.json').write_text(json.dumps(d,indent=1)+'\n')
    first.close()
    second.close()
