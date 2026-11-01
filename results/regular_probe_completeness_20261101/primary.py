"""Route A: product partition refinement, then canonical certificates."""
import itertools, json
from collections import deque
from pathlib import Path
D = Path(__file__).resolve().parent

def machines(profile):
    for ti, tb in enumerate(itertools.product(range(2), repeat=4)):
        for ei, eb in enumerate(itertools.product(range(2), repeat=4)):
            i=16*ti+ei
            if profile != 'main' and i % 17: continue
            yield {'id':f'S{i:03}', 'T':[list(tb[:2]),list(tb[2:])], 'E':[list(eb[:2]),list(eb[2:])], 'reset':0}
    yield from json.loads((D/'REFERENCES.json').read_text())

def grammars(m):
    k=len(m['T'][0])
    if m['id'].startswith('S'):
        for i,v in enumerate(itertools.product((-1,0,1), repeat=4)):
            yield f'G{i:02}', [list(v[:2]), list(v[2:])]
    else:
        yield 'ANY', [[0]*k]
        yield 'ALT', [[1]+[-1]*(k-1), [-1,0]+[-1]*(k-2)]

def classes(T,E,G):
    n=len(T); m=len(G); c=[0]*(n*m)
    while True:
        keys=[]
        for g in range(m):
            for s in range(n):
                keys.append((g,tuple(None if h<0 else (E[s][a],c[h*n+T[s][a]]) for a,h in enumerate(G[g]))))
        ids={}; nc=[ids.setdefault(x,len(ids)) for x in keys]
        if nc==c: return c
        c=nc

def graph(T,E,G):
    n=len(T); adj=[]
    for g,row in enumerate(G):
        for s in range(n):
            for t in range(n):
                adj.append([[a,(h*n+T[s][a])*n+T[t][a],int(E[s][a]!=E[t][a])] for a,h in enumerate(row) if h>=0])
    return adj

def certificate(adj,root,mode,target=None):
    queue=deque([(root,[]) ]); seen={root}
    while queue:
        node,word=queue.popleft()
        for a,v,diff in adj[node]:
            w=word+[a]
            if mode=='dist' and diff: return {'w':w}
            if mode=='silent' and diff: continue
            if mode!='dist' and target[v]: return {'w':w}
            if v not in seen:
                seen.add(v); queue.append((v,w))
    return {'closed':sorted(seen)}

def histories(T,G,reset):
    h={(0,reset):[]}; queue=deque([(0,reset)])
    while queue:
        g,s=queue.popleft()
        for a,gg in enumerate(G[g]):
            if gg<0: continue
            x=(gg,T[s][a])
            if x not in h: h[x]=h[g,s]+[a]; queue.append(x)
    return h

def padding(G,origin):
    reach={origin}; q=[origin]
    for g in q:
        for h in G[g]:
            if h>=0 and h not in reach: reach.add(h); q.append(h)
    good=[]
    for a in range(len(G[0])):
        if any(G[g][a]<0 for g in reach): continue
        ok=True
        for start in reach:
            path=[]; g=start
            while g not in path: path.append(g); g=G[g][a]
            if any(-1 in G[x] for x in path[path.index(g):]): ok=False
        if ok: good.append(a)
    return good

def produce(m,gid,G):
    T,E=m['T'],m['E']; n=len(T); nq=len(G)
    adj=graph(T,E,G); ua=graph(T,E,[[0]*len(T[0])])
    uc=classes(T,E,[[0]*len(T[0])]); rc=classes(T,E,G)
    ueq=[uc[s]==uc[t] for s in range(n) for t in range(n)]
    req=[rc[g*n+s]==rc[g*n+t] for g in range(nq) for s in range(n) for t in range(n)]
    ud=[certificate(ua,i,'dist') for i in range(n*n)]
    h=histories(T,G,m['reset']); rows=[]
    for g in range(nq):
        for s in range(n):
            for t in range(n):
                i=(g*n+s)*n+t; u=s*n+t
                dc=certificate(adj,i,'dist')
                assert ('closed' in dc)==req[i] and ('closed' in ud[u])==ueq[u]
                rows.append({'g':g,'s':s,'t':t,'u':ueq[u],'r':req[i], 'h':[h.get((g,s)),h.get((g,t))],
                    'joint':(g,s) in h and (g,t) in h,'g_reachable':any(x[0]==g for x in h),
                    'nonempty':any(x>=0 for x in G[g]),'ud':ud[u],'d':dc,
                    'm':{'na':True} if req[i] else certificate(adj,i,'merge',req),
                    'sm':{'na':True} if req[i] else certificate(adj,i,'silent',req),
                    'um':{'na':True} if ueq[u] else certificate(adj,i,'merge',[ueq[j%(n*n)] for j in range(len(adj))])})
    return {'id':m['id'],'gid':gid,'T':T,'E':E,'reset':m['reset'],'G':G,'graph':adj,'ugraph':ua,'rows':rows,
        'padding':[padding(G,g) for g in range(nq)],
        'pc':[all(r['u'] or not r['r'] for r in rows if r['g']==g) for g in range(nq)],
        'pc_reset':[all(r['u'] or not r['r'] for r in rows if r['g']==g and r['joint']) for g in range(nq)],
        'reversible':all(len({T[s][a] for s in range(n)})==n for a in range(len(T[0])))}

def run(profile):
    for m in machines(profile):
        for gid,G in grammars(m): yield produce(m,gid,G)
