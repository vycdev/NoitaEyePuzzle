"""Run from root with python3 -B. Each device is identified by its list index."""
import sys, signal, time, itertools, json, hashlib, random
from pathlib import Path
from collections import Counter
sys.path.insert(0,'scripts/work/W628')
import sat
from main import screen, replay, clique, bits, size
sys.path.insert(0,str(Path(__file__).resolve().parent))
out=Path('generated/work_W653/reproduction') if __import__('os').getenv('W653_REPLAY')=='1' else Path('results/work/W653')
out.mkdir(exist_ok=True,parents=True)

def frames():
    body,holes,_=screen.load()
    assert replay.physical()[:2]==(body,holes)
    return dict(body=[(p,0,x) for p,x in enumerate(body)],
                payload=[(p,1,x[1:]) for p,x in enumerate(body)],
                M=[(p,a,body[p][a:b]) for p,a,b in screen.runs(body,holes)])

def conflicts(runs):
    # Each entry stores one witness or more, oriented by opening order.
    bank=[{},{}]
    vertices=set()
    n=0
    for p,a,x in runs:
        last={}
        arcs=[]
        for i,v in enumerate(x,a):
            if v in last:arcs.append((last[v],i,v))
            last[v]=i
        n+=len(arcs)
        vertices.update(x)
        for (i,k,v),(j,l,w) in itertools.combinations(sorted(arcs),2):
            if j<k:
                assert v!=w and k!=l
                bank[k>l].setdefault(tuple(sorted((v,w))),[]).append((p,i,j,k,l))
    g=[{v:0 for v in sorted(vertices)} for _ in bank]
    for t,b in enumerate(bank):
        for v,w in b:
            g[t][v]|=1<<w
            g[t][w]|=1<<v
    return g,bank,n

def sweep(runs):
    g=[{},{}]
    counts=[Counter(),Counter()]
    for p,a,x in runs:
        left=Counter(x)
        live=[]
        for v in x:
            for d in g:d.setdefault(v,0)
            if v in live:
                i=live.index(v)
                for j,w in enumerate(live):
                    if v==w:continue
                    t=int(j<i)
                    counts[t][tuple(sorted((v,w)))]+=1
                    g[t][v]|=1<<w
                    g[t][w]|=1<<v
                live.remove(v)
            left[v]-=1
            if left[v]:live.append(v)
        assert not live
    return g,counts

def simulate(runs,route,s):
    peak=[0]*(max(route.values(),default=-1)+1)
    pops=0
    for p,a,x in runs:
        devices=[[] for _ in peak]
        seen=set()
        for i,v in enumerate(x):
            d=route[v]
            lane=devices[d]
            if v in seen:
                if not lane or lane.pop(-1 if d<s else 0)!=v:return None
                pops+=1
            if v in x[i+1:]:
                lane.append(v)
                peak[d]=max(peak[d],len(lane))
            seen.add(v)
        assert not any(devices)
    return dict(pops=pops,peak=peak)

def budget(fn,*args):
    def expire(*unused):raise TimeoutError
    start=time.process_time()
    signal.signal(signal.SIGPROF,expire)
    signal.setitimer(signal.ITIMER_PROF,599)
    try: r=fn(*args)
    except TimeoutError:r=dict(status='UNKNOWN')
    finally:signal.setitimer(signal.ITIMER_PROF,0)
    return dict(r,cpu=time.process_time()-start)

def dsatur(g,s,q,pins=()):
    types=[0]*s+[1]*q
    degree={v:s*size(g[0][v])+q*size(g[1][v]) for v in g[0]}
    used=[0,0]
    route={}
    nodes=0
    def search(a):
        nonlocal nodes
        nodes+=1
        if not a:return True
        v=min(a,key=lambda w:(size(a[w]),-degree[w],w))
        avail=a.pop(v)
        for d in bits(avail):
            t=types[d]
            idx=d-s*t
            if idx>used[t]:continue
            fresh=idx==used[t]
            route[v]=d
            used[t]+=fresh
            b=a.copy()
            for u in bits(g[t][v]):
                if u in b:b[u]&=~(1<<d)
            if search(b):return True
            used[t]-=fresh
            del route[v]
        return False
    a=dict.fromkeys(g[0],(1<<(s+q))-1)
    if len(pins)>s+q:return dict(status="UNSAT",nodes=0,route=None)
    for i,v in enumerate(pins):
        del a[v]
        route[v]=i
        used[types[i]]+=1
        for u in bits(g[types[i]][v]):
            if u in a:a[u]&=~(1<<i)
    ok=search(a)
    return dict(status='SAT' if ok else 'UNSAT',nodes=nodes,route=route if ok else None)

def formula(g,s,q,pins):
    def var(v,d):return 1+v*(s+q)+d
    c=[tuple(var(v,d) for d in range(s+q)) for v in g[0]]
    for d in range(s+q):
        for v,m in g[d>=s].items():
            for w in bits(m):
                if v<w:c.append((-var(v,d),-var(w,d)))
    for i,v in enumerate(pins[:s+q]):c.append((var(v,i),))
    return c

def boolean(g,s,q,pins=()):
    c=formula(g,s,q,pins)
    model,proof=sat.cdcl(c,cap=10**9)
    rec=dict(clauses=len(c),learned=len(proof))
    if model is None:
        sat.rup(c,proof)
        return dict(rec,status='UNSAT')
    return dict(rec,status='SAT',route={v:next(d for d in range(s+q)
        if 1+v*(s+q)+d in model) for v in g[0]})

def check(r,runs,s,q,n):
    if r['status']=='SAT':
        assert all(0<=d<s+q for d in r['route'].values())
        r['events']=simulate(runs,r['route'],s)
        assert r['events']['pops']==n

def pure(g,h,runs,n,t):
    b=budget(lambda:dict(path=clique(g[t])))
    pin=b.get('path',[])
    assert all(g[t][v]>>w&1 for v,w in itertools.combinations(pin,2))
    bounds={}
    for k in range(len(pin),len(g[t])+1):
        s,q=(0,k) if t else (k,0)
        r=bounds[k]=budget(dsatur,g,s,q,pin)
        check(r,runs,s,q,n)
        if r['status']=='SAT':break
    else:raise TimeoutError
    z=budget(boolean,h,max(0,s-1),max(0,q-1),pin)
    check(z,runs,max(0,s-1),max(0,q-1),n)
    assert z['status']!='SAT' or bounds[k-1]['status']=='UNKNOWN'
    return dict(clique=b,search=bounds,below=z,upper=k)

def solve(runs):
    g,b,n=conflicts(runs)
    h,c=sweep(runs)
    assert g==h and c==[Counter({e:len(a) for e,a in d.items()}) for d in b]
    d=dict(vertices=len(g[0]),arcs=n,pairs=[sum(a.values()) for a in c],
           edges=list(map(len,c)),both=len(c[0].keys()&c[1].keys()),
           spans=[[p,a,a+len(x)] for p,a,x in runs])
    print(d,flush=True)
    for t,label in enumerate(['stack','queue']):
        d[label]=pure(g,h,runs,n,t)
        r=d[label]
        print(label,r['clique'],r['upper'],r['below'],flush=True)
    m=d['mixed']=[budget(dsatur,g,2,2),budget(boolean,h,2,2)]
    for r in m:check(r,runs,2,2,n)
    assert {r['status'] for r in m}!={'SAT','UNSAT'}
    print(m,flush=True)
    return d

def tiny():
    counts=Counter()
    for i in range(256):
        rng=random.Random(int.from_bytes(hashlib.sha256(f'W653|tiny|{i}'.encode()).digest(),'big'))
        a=rng.randint(1,5)
        runs=[(p,0,[rng.randrange(a) for _ in range(rng.randint(1,12))])
              for p in range(rng.randint(1,3))]
        g,b,n=conflicts(runs)
        assert g==sweep(runs)[0]
        v=list(g[0])
        for s,q in [(1,1),(1,2),(2,1),(2,2)]+[(s,0) for s in range(1,len(v)+1)]+[(0,q) for q in range(1,len(v)+1)]:
            feasible=False
            for ds in itertools.product(range(s+q),repeat=len(v)):
                route=dict(zip(v,ds))
                valid=all(route[x]!=route[y] or (route[x]>=s)!=t for t,d in enumerate(b) for x,y in d)
                assert valid==(simulate(runs,route,s)!=None)
                counts['assignments']+=1
                feasible|=valid
            pins=clique(g[q>0]) if not s*q else []
            for fn in (dsatur,boolean):
                r=fn(g,s,q,pins)
                check(r,runs,s,q,n)
                assert (r['status']=='SAT')==feasible,(i,s,q,fn,r,pins,runs)
            counts[f'{s}+{q} {feasible}']+=1
    return counts

if __name__=='__main__':
    start=time.process_time()
    data=dict(tiny=tiny())
    print(data,flush=True)
    for key,runs in frames().items():
        data[key]=solve(runs)
        data['cpu']=time.process_time()-start
        (out/'primary.json').write_text(json.dumps(data,indent=1)+'\n')
