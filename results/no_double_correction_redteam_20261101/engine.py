"""Independent842 constructors: explicit edit balls A; ambient distance scan B.
No historical executable imports. Shared mathematical interface, not source code.
"""
from itertools import product, combinations
from collections import Counter, defaultdict
from math import comb

class Meter:
    def __init__(self):
        self.d = dict(labels=0, transitions=0, pairs=0, incidences=0, graph=0,
                      parser=0, physical=0)
    def add(self, key, n=1): self.d[key] += n

def valid(x, r, m):
    p = r
    for b in x:
        m.add('labels', 2); m.add('transitions')
        if b == p: return False
        p = b
    return True

def distance(x, y, m):
    m.add('labels', 2*len(x))
    return sum(a != b for a,b in zip(x,y))

def centers_a(N, n, r, m):
    def walk(prefix):
        if len(prefix) == n:
            yield prefix; return
        for b in range(N):
            m.add('labels', 2); m.add('transitions')
            if b != (prefix[-1] if prefix else r): yield from walk(prefix+(b,))
    return list(walk(()))

def centers_b(N, n, r, m):
    return [x for x in product(range(N), repeat=n) if valid(x,r,m)]

def edits(x, N):
    yield -1, -1
    for p in range(len(x)):
        for b in range(N):
            if b != x[p]: yield p, b

def apply(x, p, b, m, mutant=''):
    y = list(x); m.add('labels',len(x))
    if p >= 0:
        q = (p+1)%len(x) if mutant == 'edit_site' else p
        y[q] = b; m.add('labels')
    return tuple(y)

def code(a, naming, m):
    m.add('labels',3)
    return tuple(82-((a+i)%83) if naming else (a+i)%83 for i in (1,2,3))

def decode(y, A, naming, route, m):
    z = [(82-b if naming else b)-i for i,b in enumerate(y,1)]
    z = [b%83 for b in z]; m.add('labels',6)
    if route == 'A':
        counts = Counter(z)
        a = next((b for b,k in counts.items() if k>=2), -1)
    else:
        a = -1
        for i,j in ((0,1),(0,2),(1,2)):
            m.add('labels',2)
            if z[i] == z[j]: a=z[i]; break
    return a if 0 <= a < A else -1

def certificates(adj, vols, universe, route, m):
    count = len(adj)
    if route == 'A':
        lower=[]
        for v in range(count):
            m.add('graph',len(lower))
            if all(u not in adj[v] for u in lower): lower.append(v)
        cliques=[]
        for v in range(count):
            for group in cliques:
                m.add('graph',len(group))
                if all(u in adj[v] for u in group): group.append(v); break
            else: cliques.append([v])
    else:
        remaining=set(range(count)); lower=[]
        while remaining:
            v=min(remaining); lower.append(v)
            m.add('graph',len(adj[v])+1)
            remaining.difference_update(adj[v] | {v})
        remaining=set(range(count)); cliques=[]
        while remaining:
            v=min(remaining); group=[v]; remaining.remove(v)
            possible=remaining & adj[v]
            while possible:
                u=min(possible); group.append(u); remaining.remove(u)
                m.add('graph',len(possible))
                possible &= adj[u]; possible.discard(u)
            cliques.append(group)
    used=0; packing=0
    for v in sorted(vols):
        if used+v > universe: break
        used+=v; packing+=1
    return dict(lower=lower,cliques=cliques,packing=packing,
                upper=min(len(cliques),packing), volumes=vols)

def construct(route, domains, native=True, naming=False, fault='', capped=False):
    m=Meter(); rows=[]
    contract=dict(domains=domains,native=[27,30] if native else [],naming=naming,
        reset_rule='N-1' if naming else '0',capped=capped,
        channels=['F','K'],radius=1,framed_native=True,labels_per_source=3,
        upper_is_achievable=False,standalone_only=True)
    for N,n in domains:
        r=N-1 if naming else 0
        actual_r=(r+1)%N if fault=='reset' else r
        xs=(centers_a if route=='A' else centers_b)(N,n,actual_r,m)
        amb=list(product(range(N),repeat=n))
        if route=='A':
            bf=[]; bk=[]
            for x in xs:
                ball={apply(x,p,b,m) for p,b in edits(x,N)}
                bf.append(ball); bk.append({y for y in ball if valid(y,actual_r,m)})
            incidence=defaultdict(list)
            for i,ball in enumerate(bf):
                for y in ball: incidence[y].append(i); m.add('incidences')
            fi={y:sorted(incidence[y]) for y in amb}
        else:
            fi={}
            for y in amb:
                fi[y]=[i for i,x in enumerate(xs) if distance(x,y,m)<=1]
                m.add('incidences',len(xs))
            bf=[set() for x in xs]; bk=[set() for x in xs]
            for y,ids in fi.items():
                good=valid(y,actual_r,m)
                for i in ids:
                    bf[i].add(y)
                    if good: bk[i].add(y)
        ki={y:fi[y] if valid(y,actual_r,m) else [] for y in amb}
        for i,x in enumerate(xs):
            rows.append(['center',N,n,i,list(x),len(bf[i]),len(bk[i])+(fault=='neighbor')])
            for p,b in edits(x,N):
                y=apply(x,p,b,m,fault)
                good=valid(y,actual_r,m)
                fc=fi[y]; kc=ki[y]
                fs=list(xs[fc[0]]) if len(fc)==1 else []
                ks=list(xs[kc[0]]) if len(kc)==1 else []
                if fault=='decoder_state' and p>=0:
                    if len(fc)==1: fs=list(y)
                    if len(kc)==1: ks=list(y)
                rows.append(['edit',N,n,i,p,b,list(y),good,fc,kc,fs,ks])
                # coordinates() uses explicit row indices; zero/empty rows count.
                m.add('physical')
        for y in amb:
            rows.append(['received',N,n,list(y),valid(y,actual_r,m),fi[y],ki[y]])
        adj=[ [set() for x in xs] for k in range(2)]
        for i,j in combinations(range(len(xs)),2):
            x,z=xs[i],xs[j]; d=distance(x,z,m); m.add('pairs')
            if route=='A':
                shared=[sorted(bf[i]&bf[j]),sorted(bk[i]&bk[j])]
            else:
                sites=[p for p in range(n) if x[p]!=z[p]]
                if len(sites)==1:
                    p=sites[0]
                    full=[x[:p]+(b,)+x[p+1:] for b in range(N)]
                elif len(sites)==2:
                    p,q=sites
                    full=[x[:p]+(z[p],)+x[p+1:],x[:q]+(z[q],)+x[q+1:]]
                else: full=[]
                shared=[sorted(full),sorted(y for y in full if valid(y,actual_r,m))]
            for k in range(2):
                if shared[k]: adj[k][i].add(j); adj[k][j].add(i)
            rows.append(['pair',N,n,i,j,d,[list(y) for y in shared[0]],[list(y) for y in shared[1]]])
        for k,ch in enumerate(('F','K')):
            balls=(bf,bk)[k]
            universe=len(set().union(*balls)) if balls else 0
            if k==1: universe=len(xs)
            cert=certificates(adj[k],[len(b) for b in balls],universe,route,m)
            rows.append(['certificate',N,n,ch,cert])
    for A in contract['native']:
        for a in range(A):
            x=code(a,naming,m)
            for p,b in edits(x,83):
                y=apply(x,p,b,m,fault)
                dec=decode(y,A,naming,route,m)
                if fault=='decoder_state' and p>=0: dec=(dec+1)%A
                restored=code(dec,naming,m) if dec>=0 else ()
                rows.append(['native',A,a,p,b,list(y),dec,list(restored),y!=restored,
                             valid(y,82 if naming else 0,m)])
                m.add('physical')
        bad=[]
        for a,b in product(range(A),repeat=2):
            m.add('pairs'); m.add('labels',2)
            if code(a,naming,m)[-1]==code(b,naming,m)[0]: bad.append([a,b])
        rows.append(['boundary',A,bad,A*A])
    if fault=='omit_invalid': rows=[r for r in rows if not(r[0]=='edit' and not r[7])]
    if fault=='empty': rows=[r for r in rows if not(r[0] in ('center','edit','received','pair','certificate') and r[2]==0)]
    if fault=='nochange': rows=[r for r in rows if not(r[0]=='edit' and r[4]==-1)]
    if fault=='zero': rows=[r for r in rows if not(r[0]=='pair' and not r[7])]
    if fault=='upper_achieve': contract['upper_is_achievable']=True
    decision=dict(status='INCOMPLETE' if capped else 'COMPLETE',
        verdict='SYNTHETIC_CHANNEL_GEOMETRY',K_requires_distance3=fault=='distance3',
        physical=m.d['physical'],native_correct=sum(r[6]==r[2] for r in rows if r[0]=='native'),
        framing_charged=True,universal_concatenation=False,statistical_claim=False)
    if fault=='verdict': decision['verdict']='UPPER_BOUNDS_ARE_ACHIEVED'
    if fault=='cap_exact': contract['capped']=True; decision['status']='COMPLETE'
    return contract,rows,decision,m
