"""Primary arithmetic checker; no historical implementation imported."""
from itertools import combinations
from time import process_time

LOWER=(1,2,3,6,9,14,15,16,17,18,22,23,26,29,31,33,37,38,41,47,49,53,54,56,57,60,61,63,64,68)
MENUS=(LOWER[:27],LOWER)
SMALL=((7,5),(11,7),(13,11))
PILOT_PAIRS=((0,1),(0,2),(0,41),(0,82),(1,2),(1,82),(40,41),(81,82))

def specs(pilot=False):
    out=[]
    if not pilot:
        for p,n in SMALL:
            for b in range(2,p):
                out.append(dict(id=f'{p}-{n}-{b}',p=p,n=n,menus=[[1,b]],b=b))
    out.append(dict(id='101-83-native',p=101,n=83,menus=[list(x) for x in MENUS]+[[1,14]],b=14))
    return out

def bank(p,n,letters):
    out={}
    for b in letters:
        row=[]
        for x in range(n):
            y=(x+b)%p
            while y>=n:y=(y+b)%p
            row.append(y)
        out[b]=row
    return out

def partition(trace):
    d={};out=[]
    for x in trace:
        if x not in d:d[x]=len(d)
        out.append(d[x])
    return out

def rotations(maps,menu,n):
    out=[]
    for d in range(n):
        fail=None
        for b in menu:
            for x in range(n):
                if maps[b][(x+d)%n]!=(maps[b][x]+d)%n and fail is None:fail=[b,x]
        out.append([d,fail is None,fail])
    return out

def row(maps,n,b,s,t):
    d=(t-s)%n
    qs=[q for q in range(n) if maps[b][(t+q)%n]!=(maps[b][(s+q)%n]+d)%n]
    q=qs[0] if qs else None
    length=n+(q if q is not None else 0)+1
    traces=[]
    for start in (s,t):
        x=start;trace=[]
        for i in range(length):
            x=maps[1 if i<length-1 else b][x];trace.append(x)
        traces.append(trace)
    parts=[partition(x) for x in traces]
    j=(traces[0][-1]-s-1)%n if q is not None else None
    return dict(pair=[s,t],delta=d,q=q,index=j,length=length,traces=traces,
                partitions=parts,transport=q is None)

def build(pilot=False):
    base=process_time(); cells=[];cache={}
    for spec in specs(pilot):
        p,n=spec['p'],spec['n']
        if (p,n) not in cache:
            letters=range(1,p) if p!=101 else LOWER
            cache[p,n]=bank(p,n,letters)
        maps=cache[p,n];menu=sorted(set(sum(spec['menus'],[])))
        selected={b:maps[b] for b in menu}
        cent=[rotations(selected,m,n) for m in spec['menus']]
        collisions=[[x,a,b] for a,b in combinations(menu,2) for x in range(n)
                    if selected[a][x]==selected[b][x]]
        cells.append(dict(**spec,maps=[[b,selected[b]] for b in menu],rotations=cent,
                          collisions=collisions,naming=list(range(n)),rows=[],
                          universal_all_pairs=all(r[1] for r in cent[-1])))
    base=process_time()-base;begin=process_time()
    for c in cells:
        pairs=PILOT_PAIRS if pilot else combinations(range(c['n']),2)
        maps=dict(c['maps'])
        c['rows']=[row(maps,c['n'],c['b'],s,t) for s,t in pairs]
    witness=process_time()-begin
    return dict(version=1,pilot=pilot,capped=False,disagreement=False,cells=cells),dict(base_cpu=base,witness_cpu=witness)
