"""Clean-room same-cell statistic, from prose definitions and public geometry.

No earlier column/profile implementation is imported. All indices are zero based.
The public equality graph is closed separately in every clock column.
"""
import hashlib, itertools, json, random
from m1r1210_bp_common import *

PUBLIC_PATH = ROOT/'results/famdiv2_1148_20261106/OPENINGTREE1148.json'
BIN_ENDS = [4,8,16,24,36,48]

def geometry():
    d=json.loads(PUBLIC_PATH.read_text()); names=d['names']; n=len(names)
    forks={}
    for p in d['pairwise_common_prefix']:
        a,b=names.index(p['a']),names.index(p['b'])
        forks[a,b]=p['length']
    edges=[]
    for t in range(49):
        col=[(a,b) for (a,b),f in forks.items() if t<f]
        if d['mask49'][t]:col.append((0,1))
        edges.append(col)
    return names,forks,edges

def components(n,edges):
    # Graph reachability, deliberately independent of the inherited union code.
    graph=[set() for _ in range(n)]
    for a,b in edges:graph[a].add(b);graph[b].add(a)
    labels=[None]*n
    for a in range(n):
        if labels[a] is not None:continue
        todo=[a];labels[a]=a
        while todo:
            v=todo.pop()
            for w in graph[v]:
                if labels[w] is None:labels[w]=a;todo.append(w)
    return labels

def eligible(n,forks,edges):
    cells=[]
    for t,col in enumerate(edges):
        comp=components(n,col)
        for a,b in itertools.combinations(range(n),2):
            f=forks[a,b]
            if t>f and comp[a]!=comp[b]:cells.append((a,b,t,t-f))
    return cells

def statistic(packet,names=None,forks=None,edges=None):
    if names is None:names,forks,edges=geometry()
    cells=eligible(len(names),forks,edges)
    k=0; kd=[0]*6; dd=[0]*6; clock_k=[0]*len(edges); clock_d=[0]*len(edges)
    side={s:[0,0] for s in ['same','cross']}
    subtree={s:[0,0] for s in ['A_A','A_B','B_B']}
    pairs={names[a]+'/'+names[b]:[0,0] for a,b in itertools.combinations(range(len(names)),2)}
    for a,b,t,d in cells:
        hit=int(packet[a][t]==packet[b][t]);k+=hit
        ib=next(i for i,e in enumerate(BIN_ENDS) if d<=e)
        kd[ib]+=hit;dd[ib]+=1;clock_k[t]+=hit;clock_d[t]+=1
        s='same' if names[a].startswith('east')==names[b].startswith('east') else 'cross'
        z='A_A' if b<3 else 'A_B' if a<3 else 'B_B'
        for row in [side[s],subtree[z],pairs[names[a]+'/'+names[b]]]:
            row[0]+=hit;row[1]+=1
    return dict(K=k,denominator=len(cells),Kd=kd,distance_denominators=dd,
                side=side,subtree=subtree,pairs=pairs,column_K=clock_k,column_denominators=clock_d,
                eligible_sha256=hashlib.sha256(json.dumps(cells,separators=(',',':')).encode()).hexdigest())

def legal_random_packet(rng,q=27):
    names,forks,edges=geometry();packet=[[0]*49 for _ in names]
    for t,col in enumerate(edges):
        comp=components(len(names),col);roots=sorted(set(comp))
        # Only first-fork inequalities are forced; later accidental matches are free.
        while True:
            values={r:rng.randrange(q) for r in roots}
            if all(values[comp[a]]!=values[comp[b]] for (a,b),f in forks.items() if f==t):break
        for a in range(len(names)):packet[a][t]=values[comp[a]]
    return packet
