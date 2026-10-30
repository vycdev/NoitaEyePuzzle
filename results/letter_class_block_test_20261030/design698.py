"""New small-register mechanics, finite public prototypes, and menu freeze."""
from common698 import *
import itertools, math, random
IDS=('DICE24','HARP83','LOCK18','DUET83')
def seed(*tags):return int.from_bytes(hashlib.sha256(json.dumps([698000000,*tags]).encode()).digest()[:8],'little')
def group(kind):
    if kind.startswith('C'):
        n=int(kind[1:]);els=list(range(n));mul=lambda a,b:(a+b)%n
    elif kind=='S4':
        els=list(itertools.permutations(range(4)));ix={v:i for i,v in enumerate(els)}
        mul=lambda a,b:ix[tuple(els[a][els[b][i]] for i in range(4))]
    elif kind=='S3C3':
        ps=list(itertools.permutations(range(3)));els=list(itertools.product(range(6),range(3)));ix={v:i for i,v in enumerate(els)};pi={v:i for i,v in enumerate(ps)}
        mul=lambda a,b:ix[pi[tuple(ps[els[a][0]][ps[els[b][0]][i]] for i in range(3))],(els[a][1]+els[b][1])%3]
    elif kind=='H27':
        els=list(itertools.product(range(3),repeat=3));ix={v:i for i,v in enumerate(els)}
        mul=lambda a,b:ix[(els[a][0]+els[b][0])%3,(els[a][1]+els[b][1])%3,(els[a][2]+els[b][2]+els[a][0]*els[b][1])%3]
    elif kind=='D16':
        els=list(itertools.product(range(2),range(16)));ix={v:i for i,v in enumerate(els)}
        mul=lambda a,b:ix[els[a][0]^els[b][0],(els[a][1]+(-1)**els[a][0]*els[b][1])%16]
    else:raise ValueError(kind)
    n=len(els);tab=[[mul(a,b) for b in range(n)] for a in range(n)]
    assert tab[0]==list(range(n)) and [x[0] for x in tab]==list(range(n))
    inv=[next(b for b in range(n) if tab[a][b]==tab[b][a]==0) for a in range(n)]
    return dict(kind=kind,n=n,elements=els,mul=tab,inv=inv)
def parity(p):return sum(p[i]>p[j] for i in range(len(p)) for j in range(i+1,len(p)))%2
def prototype(name,A,toyN=None,replica=0):
    r=random.Random(seed('prototype',name,A,toyN,replica));route=[];read=[];voices=[];actions=[]
    if toyN is not None:
        sizes=[toyN//2,toyN-toyN//2];kinds=['C'+str(n) for n in sizes];counts=[1,1]
    elif name in ('DICE24','DP24'):kinds=['S4']*3+['C11'];counts=[8,8,8,3] if A==27 else [9,9,9,3]
    elif name=='HARP83':kinds=['H27','S4','D16'];counts=[9,9,9] if A==27 else [9,10,11]
    elif name=='LOCK18':kinds=['S3C3']*4+['C11'];counts=[6,6,6,6,3] if A==27 else [7,7,7,6,3]
    elif name=='DUET83':kinds=['C41','C42'];counts=[13,14] if A==27 else [15,15]
    else:raise ValueError(name)
    off=0
    for j,(kind,c) in enumerate(zip(kinds,counts)):
        g=group(kind)
        if toyN is not None:pool=list(range(g['n']))
        elif name=='DICE24' and kind=='S4':pool=[i for i,p in enumerate(g['elements']) if not parity(p)]
        elif name=='HARP83' and kind=='S4':pool=[i for i,p in enumerate(g['elements']) if not parity(p)]
        elif name=='HARP83' and kind=='H27':pool=[i for i,p in enumerate(g['elements']) if p[0]==0]
        elif name=='HARP83' and kind=='D16':pool=list(range(16))
        else:pool=list(range(g['n']))
        if kind=='C11':R=list(range(c))
        else:R=r.sample(pool,c)
        voices.append(dict(**g,offset=off,readers=R));off+=g['n']
        for p in R:route.append(j);read.append(p)
    order=list(range(A));r.shuffle(order);route=[route[i] for i in order];read=[read[i] for i in order]
    steps=[]
    for a in range(A):
        hs=[]
        for j,g in enumerate(voices):
            if toyN is None and name=='LOCK18' and j not in (route[a],(route[a]+1)%len(voices)):
                hs.append(0);continue
            pool=list(range(g['n']))
            if toyN is None and name=='DICE24' and g['kind']=='S4':pool=[i for i,p in enumerate(g['elements']) if parity(p)]
            if toyN is None and name in ('DICE24','DP24') and g['kind']=='C11':pool=list(range(3,9))
            if toyN is None and name=='HARP83' and g['kind']=='H27':pool=[i for i,p in enumerate(g['elements']) if p[0]!=0]
            if toyN is None and name=='HARP83' and g['kind']=='S4':pool=[i for i,p in enumerate(g['elements']) if parity(p)]
            if toyN is None and name=='HARP83' and g['kind']=='D16':pool=list(range(16,32))
            if toyN is None and name=='DP24' and g['kind']=='S4':pool=list(range(1,g['n']))
            if j==route[a]:pool=[h for h in pool if all(g['mul'][h][p]!=read[a] for p in g['readers'])]
            assert pool,(name,A,j,a)
            hs.append(r.choice(pool))
        steps.append(hs)
        actions.append([g['offset']+g['mul'][hs[j]][p] for j,g in enumerate(voices) for p in range(g['n'])])
    reads=[voices[j]['offset']+p for j,p in zip(route,read)]
    assert all(actions[a][p]!=reads[a] for a in range(A) for p in reads)
    return dict(id=name,A=A,N=off,voices=voices,route=route,read=read,steps=steps,actions=actions,read_global=reads,initial=[0]*len(voices),state_count=math.prod(g['n'] for g in voices))
