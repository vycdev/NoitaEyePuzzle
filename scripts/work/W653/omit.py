from local import *
from core import reduce_core

def generic(fn,g,cap):
    v=sorted(g[0])
    rows=[''.join(str((g[0][i]>>j&1)+2*(g[1][i]>>j&1)) for j in v) for i in v]
    t=subprocess.check_output([tmp/fn],text=True,input=' '.join(map(str,[len(v),cap]+rows)))
    a,b,c,*z=t.splitlines()[0].split()
    route={v[i%len(v)]:i//len(v) for i in map(int,z)}
    assert len(route)==len(z)
    rec=dict(complete=int(a),nodes=int(b),cpu=float(c),route=route)
    if fn=='cover':
        ct,cq,upper,ps,pq,*w=map(int,t.splitlines()[1].split())
        rec.update(classes=[ct,cq],upper=upper,prices=[ps,pq],weights=dict(zip(v,w)))
    return rec

def extend(g,m,route):
    # Reconstruct a peeling order from the original graph and reinsert backwards.
    allv=sum(1<<i for i in g[0])
    order=[]
    while m!=allv:
        v=next(i for i in bits(allv^m) if min(size(d[i]&allv) for d in g)<2
               or size((g[0][i]|g[1][i])&allv)<4)
        order.append(v)
        allv^=1<<v
    for v in reversed(order):
        route[v]=next(d for d in range(4) if not any(route.get(w)==d for w in bits(g[d//2][v])))

def solve_case(fn,runs,cap=599,peel=True):
    g=conflicts(runs)[0] if fn=='omit' else sweep(runs)[0]
    m=reduce_core(g) if peel else sum(1<<v for v in g[0])
    r=generic(fn,limit(g,m),cap) if m else dict(complete=1,cpu=0,route={},nodes=0)
    extend(g,m,r['route'])
    r['size']=len(r['route'])
    z=proj(runs,sum(1<<v for v in r['route']))
    check(dict(r,status='SAT'),z,2,2,conflicts(z)[2])
    r['events']=simulate(z,r['route'],2)
    return r

def controls(fn):
    checked=Counter()
    for i in range(64):
        r=random.Random(int.from_bytes(hashlib.sha256(f'W653|omit|{i}'.encode()).digest(),'big'))
        a=r.randint(2,5)
        z=[(j,0,[r.randrange(a) for _ in range(r.randint(3,14))]) for j in range(3)]
        if i%4==0:z+=[(3,0,list(range(5))*2),(4,0,list(range(5))+list(range(4,-1,-1)))]
        v=list(conflicts(z)[0][0])
        best=0
        for ds in itertools.product(range(5),repeat=len(v)):
            route={i:d for i,d in zip(v,ds) if d<4}
            if len(route)<=best:continue
            if simulate(proj(z,sum(1<<j for j in route)),route,2):best=len(route)
        for do in (False,True):
            b=solve_case(fn,z,peel=do)
            assert b['complete'] and b['size']==best
        checked[best]+=1
    return checked

if __name__=='__main__':
    fn=sys.argv[1]
    d=dict(test=controls(fn))
    print(d,flush=True)
    for name,runs in reversed(list(frames().items())):
        d[name]=solve_case(fn,runs,float(sys.argv[2]) if len(sys.argv)>2 else 599)
        print(name,d[name],flush=True)
        if len(sys.argv)<3:(out/(fn+'.json')).write_text(json.dumps(d,indent=1)+'\n')
