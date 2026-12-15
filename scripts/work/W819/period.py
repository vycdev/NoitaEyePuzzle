"""Implications of using the same two panels with different shifts."""
from overlap import *

def measurements(v,w,tx=None):
    if diag(v)[:2]!=diag(w)[:2]:
        return (0,0,0,0)
    lag=abs(diag(v)[2]-diag(w)[2])
    assert lag>0
    values=[]
    for col in (1,3):
        other=4-col
        # Maps from a shared position to the two positions it equates.
        def links(u):
            return {u[col]+k:u[other]+k for k in range(44) if k+1!=u[4]}
        a,b=links(v),links(w)
        both=sorted(a.keys()&b.keys())
        assert all(abs(a[x]-b[x])==lag for x in both)
        if tx:
            r=tx[v[other-1]]
            assert all(r[a[x]-1]==r[b[x]-1] for x in both)
        runs=[list(g) for _,g in groupby(enumerate(both),lambda r:r[1]-r[0])]
        actual=len(both),max((len(g) for g in runs),default=0)
        left,right=max(v[col],w[col]),min(v[col],w[col])+44
        cuts=sorted({u[col]+u[4]-1 for u in (v,w) if u[4] and left<=u[col]+u[4]-1<right})
        sizes=[max(0,y-x-1) for x,y in zip([left-1]+cuts,cuts+[right])]
        assert actual==(sum(sizes),max(sizes))
        values.append(actual)
    count,run=map(max,zip(*values))
    return count,run,count if lag<=8 else 0,run if lag<=8 else 0

def positives():
    total=0
    for lang,law in C.CELLS:
        for i in range(16):
            r,tx,key,size=from_key(lang,law,i,'W819-period')
            k=1+i%8
            p,q=r.sample([u for u,n in enumerate(L) if n>=110],2)
            period=[r.randrange(size) for _ in range(k)]
            target=[period[j%k] for j in range(44+2*k)]
            tx[p][49:93]=target[:44]
            edit=27
            target[edit]=(target[edit]+r.randrange(1,size))%size
            tx[q][50:50+len(target)]=target
            opts=[]
            for h in (0,k,2*k):
                a,b,z=50,51+h,edit-h+1
                opts.append([p,a,q,b,z] if p<q else [q,b,p,a,z])
            for v,w in combinations(opts,2):measurements(v,w,tx)
            rows=C.encode(law,key,tx,True)
            s=MENU[i%4]
            assert convert(convert(rows,D,BASE,s),D,BASE,s,True)==rows
            assert consistent(b''.join(rows),1,opts) and valid(prepare(rows,1),opts)
            assert all((*v,1) in options(rows,44,10,50) for v in opts)
            total+=1
    return total

def minimize(rows,first,opts,deadline):
    body=b''.join(rows)
    n=len(opts)
    dirs=[diag(v) for v in opts]
    values={}
    adj=[set() for _ in opts]
    for i,j in combinations(range(n),2):
        if dirs[i]==dirs[j]:continue
        if consistent(body,first,(opts[i],opts[j])):
            adj[i].add(j)
            values[i,j]=measurements(opts[i],opts[j])
    # Compute pairwise lower bounds once per independent combination of
    # cut sites. A triple cannot improve any measure it already exceeds.
    best=[45]*4
    example=[None]*4
    visited=called=0
    for i,neighbors in enumerate(adj):
        if time.perf_counter()>deadline:raise TimeoutError()
        for j in sorted(neighbors):
            a=values[i,j]
            if all(x>=y for x,y in zip(a,best)):continue
            for k in sorted(neighbors&adj[j]):
                visited+=1
                score=tuple(map(max,zip(a,values[i,k],values[j,k])))
                if all(x>=y for x,y in zip(score,best)):continue
                choices=[opts[i],opts[j],opts[k]]
                called+=1
                if consistent(body,first,choices):
                    for z,t in enumerate(score):
                        if t<best[z]:
                            best[z]=t
                            example[z]=choices
    ctx=prepare(rows,first)
    for items in example:assert items and valid(ctx,items)
    return dict(minima=best,witness=example,visited=visited,called=called)

if __name__=='__main__':
    t=time.perf_counter()
    meta=dict(controls=positives(),records=[])
    cand=json.loads((OUT/'candidates.json').read_text())['data']
    results=json.loads((OUT/'compiled.json').read_text())['settings']
    wire=b''.join(map(bytes,I.E))
    for (mode,delay,opts),(m,d,a,b) in zip(cand,results):
        assert mode==m and d==delay
        if not a['triple_example']:continue
        rows=bodies(decode(wire,mode,delay))
        r=minimize(rows,mode[1],opts,t+720)
        print(mode,delay,r['minima'],r['called'],time.perf_counter()-t,flush=True)
        meta['records'].append([mode,delay,r])
        meta['seconds']=time.perf_counter()-t
        save('period.json',meta)
    assert len(meta['records'])==11
