from arcs import *
from local import limit

def trace(runs,v):
    # Number each exceptional opening and separately expand its pop and
    # push when one return ends where another starts.
    r=[]
    tag=100
    for p,a,x in runs:
        t=[]
        waiting=None
        for i,u in enumerate(x):
            if u!=v:
                t.append(u)
                continue
            if waiting is not None:t.append(waiting)
            if v in x[i+1:]:
                t.append(tag)
                waiting=tag
                tag+=1
        r.append((p,a,t))
    return r,tag

def binary(runs,v):
    g=conflicts(runs)[0]
    h=limit(g,sum(1<<j for j in g[0] if j!=v))
    bans=[]
    for p,a,x in runs:
        ar=links(x)
        for i,j in ar:
            if x[i]!=v:continue
            cross,nest=set(),set()
            for u,w in ar:
                if i<u<j<w or u<i<w<j:cross.add(x[u])
                if i<u<w<j or u<i<j<w:nest.add(x[u])
            bans.append((cross,nest))
    return h,bans

def options(s):
    return [(0,1),(0,2*s-1),(2*s-1,2*s-2)]

def test(runs,v,s,i,control=False):
    a,b=options(s)[i]
    h,bans=binary(runs,v)
    z,top=trace(runs,v)
    l=sweep(z)[0]
    keys=sorted(h[0])
    assert len(bans)==top-100
    assert min(len(keys),s)>0
    for t,bad in enumerate(bans,100):
        for kind in (0,1):
            assert set(bits(l[kind][t]))==bad[kind]
    pairs=set()
    for conflict in bans:
        pairs.update(itertools.product(conflict[a>=s],conflict[b>=s]))
    rows=[''.join('1' if (u,w) in pairs else '0' for w in keys) for u in keys]
    r=first(h,s,s,599,[a,b,*rows])
    assert r['status']!='UNKNOWN'
    n=sum(len(x)-len(set(x)) for p,i,x in runs)
    if r['status']=='SAT':
        route=r['route']
        for t,bad in enumerate(bans,100):
            route[t]=next(d for d in (a,b) if all(route[w]!=d for w in bad[d>=s]))
        check(r,z,s,s,n)
    if control or r['status']=='UNSAT':
        y=second(l,s,s,599,[len(keys),a,b])
        assert y['status']==r['status'],(v,s,i,r,y)
        check(y,z,s,s,n)
        r['audit']=y
    return r

def controls():
    counts=Counter()
    for i in range(80):
        rng=random.Random(int.from_bytes(hashlib.sha256(f'W653|switch|{i}'.encode()).digest(),'big'))
        z=[(j,0,[rng.randrange(5) for _ in range(rng.randint(6,12))]) for j in range(2)]
        if i%4==0:z=[(0,0,list(range(5))*2),(1,0,list(range(5))+list(reversed(range(5))))]
        v=rng.choice(z[0][2])
        tags,top=trace(z,v)
        free=sorted(set(u for p,a,x in z for u in x)-{v})
        for j,pair in enumerate(options(2)):
            d=test(z,v,2,j,True)
            possible=any(simulate(tags,dict(zip(free+list(range(100,top)),ds)),2)
                         for ds in itertools.product(*([range(4)]*len(free)+[pair]*(top-100))))
            assert possible==(d['status']=='SAT')
            counts[str(possible)]+=1
    return counts

if __name__=='__main__':
    first=Native('typed','switch')
    second=Native('partition','switch')
    start=time.perf_counter()
    d=dict(test=controls(),tests={})
    print(d,flush=True)
    data=json.loads((out/'necessary.json').read_text())['tests']
    z=frames()['body']
    for k,r in data.items():
        if r['status']=='SAT':
            a=d['tests'][k]=[]
            for i in range(3):
                y=test(z,int(k),8,i)
                a.append(y)
                print(k,i,y['status'],y['cpu'],flush=True)
                if y['status']=='SAT':break
            d['wall']=time.perf_counter()-start
            (out/'switch.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
    first.close()
    second.close()
