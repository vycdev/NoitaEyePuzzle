from front import *

def limit(g,m):
    return [{v:d[v]&m for v in bits(m)} for d in g]

def parents(k):
    for i in bits(k):yield k^(1<<i)

def proj(runs,mask):
    return [(p,i,[v for v in x if mask>>v&1]) for p,i,x in runs]

def paired(g,h,runs,n,s,q):
    r=f(g,s,q)
    check(r,runs,s,q,n)
    if r['status']=='UNSAT':
        z=other(h,s,q)
        assert z['status']=='UNSAT'
        r['audit']=z
    else:assert r['status']=='SAT'
    return r

def frontier(runs):
    g,b,n=conflicts(runs)
    h,c=sweep(runs)
    assert h==g
    memo={}
    def ask(s,q):
        if (s,q) not in memo:memo[s,q]=paired(g,h,runs,n,s,q)
        return memo[s,q]['status']=='SAT'
    q=0
    while not ask(0,q):q+=1
    curve=[]
    for s in range(len(g[0])+1):
        while q and ask(s,q-1):q-=1
        assert ask(s,q)
        curve.append(q)
        if not q:break
    return dict(curve=curve,proof={f'{s},{q}':r for (s,q),r in memo.items()
                if (q==curve[s] and (s==0 or curve[s-1]>q)) or
                (q==curve[s]-1 and curve[s+1]<curve[s])})

def family(runs):
    d={}
    fail=set()
    panels={}
    for mask in sorted(range(1,512),key=size):
        if any(m in fail for m in parents(mask)):
            fail.add(mask)
            continue
        z=[r for r in runs if mask>>r[0]&1]
        g,b,n=conflicts(z)
        h,_=sweep(z)
        assert g==h
        r=d[mask]=paired(g,h,z,n,2,2)
        if r['status']=='UNSAT':fail.add(mask)
    mini=[m for m in d if m in fail]
    maxi=[m for m in d if m not in fail and all((m|1<<j) in fail for j in bits(511^m))]
    print('minimal',mini,'maximal',maxi,flush=True)
    for i in range(9):
        panels[i]=frontier([r for r in runs if r[0]==i])
    curves=[p['curve'] for p in panels.values()]
    common=[max(c[s] if s<len(c) else 0 for c in curves) for s in range(max(map(len,curves)))]
    print(curves,common,flush=True)
    return dict(minimal=mini,maximal=maxi,panels=panels,common=common,
                proofs={m:d[m] for m in mini+maxi},tested=len(d))

def intervals(runs):
    # At each left endpoint use monotonicity on the right, and across starts.
    best=[]
    calls=0
    for p,a,x in runs:
        j=0
        for i in range(len(x)):
            j=max(i+1,j)
            while j<=len(x):
                z=[(p,a+i,x[i:j])]
                g,b,n=conflicts(z)
                h,_=sweep(z)
                assert g==h
                calls+=1
                if paired(g,h,z,n,2,2)['status']=='UNSAT':
                    best.append((j-i,p,a+i,a+j))
                    break
                j+=1
            if j>len(x):break
    # Second proof, all windows one shorter and all ties.
    short=min((v[0] for v in best),default=1+max(len(x) for _,_,x in runs))
    ties=[]
    for p,a,x in runs:
        for i in range(len(x)):
            for k in (short-1,short):
                if i+k>len(x) and i:continue
                z=[(p,a+i,x[i:i+k])]
                g,b,n=conflicts(z)
                r=other(g,2,2)
                check(r,z,2,2,n)
                if r['status']!='SAT':
                    assert r['status']=='UNSAT' and k==short and i+k<=len(x)
                    ties.append((k,p,a+i,a+i+k))
    assert sorted(ties)==sorted(v for v in best if v[0]==short)
    return dict(ties=ties,calls=calls)

if __name__=='__main__':
    f=Native('typed')
    other=Native('partition')
    d={}
    for name,runs in frames().items():
        t=time.perf_counter()
        d[name]=family(runs)
        if name=='M':
            d[name]['spans']=[frontier([r]) for r in runs]
            d[name]['intervals']=intervals(runs)
            print(d[name]['intervals'])
        d[name]['wall']=time.perf_counter()-t
        (out/'local.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
    f.close()
    other.close()
