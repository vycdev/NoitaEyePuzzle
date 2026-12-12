"""Count joint local table projections of labelled Euler circuits."""
from support import *
from fractions import Fraction

def signature(w,M):
    return tuple(tuple(table([(x,y) for x,t,y in zip(w,w[1:],w[2:]) if t==m],d)
                       for d in range(3)) for m in M)

def contracted(w,M):
    A=(-1,)+w+(-1,)
    E=list(zip(A,A[1:]))
    ins=defaultdict(list)
    outs=defaultdict(list)
    for i,(x,y) in enumerate(E):
        ins[y].append(i)
        outs[x].append(i)
    denom=math.prod(math.factorial(k) for k in Counter(E).values())
    free=sorted(x for x in outs if x==-1 or (x not in M and len(outs[x])>1))
    factor=math.prod(math.factorial(len(outs[x])-1) for x in free)
    starts=[(x,i) for x in free for i in outs[x]]
    fixed={ins[x][0]:outs[x][0] for x in outs if x not in free and x not in M}
    menus=[]
    for x in M:
        menu=[]
        for perm in permutations(outs[x]):
            route=dict(zip(ins[x],perm))
            pairs=[(E[i][0],E[j][1]) for i,j in route.items()]
            menu.append((route,tuple(table(pairs,d) for d in range(3))))
        menus.append(menu)
    counts=Counter()
    for setting in product(*menus):
        r=fixed.copy()
        for route,_ in setting:
            r.update(route)
        reduced=Counter()
        used=0
        for x,i in starts:
            used+=1
            while i in r:
                i=r[i]
                used+=1
            reduced[x,E[i][1]]+=1
        if used<len(E) or not connected(reduced,-1):
            continue
        nodes=free[1:]
        t=determinant([[len(outs[x])*(x==y)-reduced[x,y] for y in nodes] for x in nodes])
        counts[tuple(z for _,z in setting)]+=factor*t
    assert all(v%denom==0 for v in counts.values())
    return Counter({k:v//denom for k,v in counts.items()})

def project(runs):
    s=json.load(open(OUT/'support.json'))['records']
    result=[]
    for idx,(rec,(j,a,w)) in enumerate(zip(s,runs)):
        M=sorted({int(m) for f in rec['features'] for m in f['active']})
        if not M:
            continue
        c=contracted(w,M)
        assert sum(c.values())==rec['orders'] and signature(w,M) in c
        if rec['enumerated']:
            assert c==Counter(signature(v,M) for v in each(w))
        print(j,a,len(c),sum(c.values()),flush=True)
        result.append((idx,M,c))
    return result

if __name__=='__main__':
    start=time.monotonic()
    P=project(inputs()[1])
    path=Path('generated/work_W487/project.json')
    path.write_text(json.dumps([(idx,M,list(c.items())) for idx,M,c in P],separators=(',',':'))+'\n')
    res=dict(seconds=time.monotonic()-start,size=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
             states=[[idx,len(c),sum(c.values())] for idx,M,c in P])
    (OUT/'projection.json').write_text(json.dumps(res,indent=2)+'\n')
