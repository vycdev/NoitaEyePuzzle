from front import *
from geometry import hit,compatible
from bisect import bisect_left

def links(x):
    return [(i,x.index(v,i+1)) for i,v in enumerate(x) if v in x[i+1:]]

def build(x):
    a=links(x)
    g=[dict.fromkeys(range(len(a)),0) for _ in range(2)]
    for h,(i,j) in enumerate(a):
        for u,(k,l) in enumerate(a):
            if i<k<j:
                t=int(j>l)
                g[t][h]|=1<<u
                g[t][u]|=1<<h
    # Compare against a trace of unique arc tags, pop tag first.
    prior={}
    trace=[]
    ids={}
    m=0
    for i,v in enumerate(x):
        if v in prior:
            j=prior[v]
            trace.append(ids[j])
        if i!=len(x)-1-x[::-1].index(v):
            ids[i]=m
            trace.append(m)
            m+=1
        prior[v]=i
    h,c=sweep([(0,0,trace)])
    assert g==h
    return a,g,h

def play(x,route,s):
    lanes=[[] for _ in range(max(route.values(),default=-1)+1)]
    active={}
    ends=Counter(x)
    m=0
    for v in x:
        if v in active:
            d=active.pop(v)
            if not lanes[d] or lanes[d].pop(-1 if d<s else 0)!=v:return False
        ends[v]-=1
        if ends[v]:
            d=route[m]
            lanes[d].append(v)
            active[v]=d
            m+=1
    assert not active and not any(lanes)
    return True

def lis(a):
    t=[]
    for z in a:
        i=bisect_left(t,z)
        if i==len(t):t.append(z)
        else:t[i]=z
    return len(t)

def boundary(g,h,verify,a,record=True):
    def attempt(fn,graph,s,q):
        z=fn(graph,s,q,599 if s>=3 else .3)
        if z['status']!='UNKNOWN':return z
        if not s*q and len(clique(graph[q>0]))>s+q:
            return dict(status='UNSAT',method='clique',clique=clique(graph[q>0]))
        method=compatible if fn is first else hit
        print("fallback",len(a),s,q,method.__name__,flush=True)
        z=budget(method,a,s,q)
        z['method']=method.__name__
        return z
    memo={}
    def ask(s,q):
        if (s,q) not in memo:
            r=memo[s,q]=attempt(first,g,s,q)
            assert r['status']!='UNKNOWN'
            if r['status']=='SAT':
                assert verify(r['route'],s)
        return memo[s,q]['status']=='SAT'
    q=len(clique(g[1]))
    while not ask(0,q):q+=1
    curve=[]
    for s in range(len(g[0])+1):
        while q and ask(s,q-1):q-=1
        assert ask(s,q)
        curve.append(q)
        if not q:break
    cert={}
    for s,q in enumerate(curve):
        if not s or curve[s-1]>q:
            cert[f'{s},{q}']=memo[s,q]
        if q and curve[s+1]<q:
            z=attempt(second,h,s,q-1)
            assert z['status']=='UNSAT'
            cert[f'{s},{q-1}']=dict(memo[s,q-1],audit=z)
    return dict(curve=curve,proof=cert) if record else curve

def combine(curves):
    return [max(c[i] if i<len(c) else 0 for c in curves) for i in range(max(map(len,curves)))]

def cut(x,a,t):
    # Cut immediately after t. Rename surviving arcs by start order.
    labels=[]
    for v in x[:t+1][::-1]:
        if v not in labels and v in x[t+1:]:labels.append(v)
    labels.reverse()
    end=[x.index(v,t+1) for v in labels]
    assert end==[j for i,j in a if i<=t<j]
    seq=list(range(len(end)))+sorted(range(len(end)),key=end.__getitem__)
    g=conflicts([(0,0,seq)])[0]
    h=sweep([(0,0,seq)])[0]
    assert g==h
    c=boundary(g,h,lambda route,s:simulate([(0,0,seq)],route,s),links(seq),False)
    assert c[0]==lis(end[::-1]) and len(c)-1==lis(end)
    return c

def local(x):
    a,g,h=build(x)
    ans=boundary(g,h,lambda route,s:play(x,route,s),a)
    cuts=[cut(x,a,t) for t in range(len(x))]
    ans['cuts']=combine(cuts)
    ans['where']=[next(t for t,c in enumerate(cuts) if (c[s] if s<len(c) else 0)==q)
                  for s,q in enumerate(ans['cuts'])]
    ans['arcs']=len(a)
    return ans

def control():
    cases=Counter()
    for i in range(128):
        r=random.Random(int.from_bytes(hashlib.sha256(f'W653|arc|{i}'.encode()).digest(),'big'))
        x=[r.randrange(4) for _ in range(r.randint(1,8))]
        z=local(x)
        n=z['arcs']
        for k in range(min(n,4)+1):
            for s in range(k+1):
                ok=any(play(x,dict(enumerate(ds)),s) for ds in itertools.product(range(k),repeat=n))
                assert ok==(s>=len(z['curve']) or z['curve'][s]<=k-s)
                for fn in (compatible,hit):
                    witness=fn(links(x),s,k-s)
                    assert ok==(witness['status']=='SAT')
                    if ok:assert play(x,witness['route'],s)
                cases[str(ok)]+=1
    return cases

if __name__=='__main__':
    first=Native('typed')
    second=Native('partition')
    start=time.perf_counter()
    d=dict(test=control())
    print(d,flush=True)
    for name,runs in frames().items():
        z=d[name]=[]
        for p,i,x in runs:
            r=local(x)
            z.append(r)
            print(name,p,i,r['arcs'],r['curve'],r['cuts'],flush=True)
        for k in ('curve','cuts'):print(k,combine([r[k] for r in z]),flush=True)
        d['wall']=time.perf_counter()-start
        (out/'arcs.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
    first.close()
    second.close()
