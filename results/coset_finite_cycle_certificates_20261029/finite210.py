import itertools, json, random, time, hashlib
from pathlib import Path
import baseline210 as old
K=(-5,1,2,8)
R=Path(__file__).resolve().parent

def edges(ms):
    out=[]
    for i in range(4):
        for j in range(4):
            if i==j: continue
            inv={v:x for x,v in ms[i].items()}
            for x,z in sorted(ms[j].items()):
                if z in inv: out.append((x,inv[z],K[j]-K[i],i,j,z))
    return out

def graph(ms,n):
    es=edges(ms); vertices=sorted(set().union(*(set(m) for m in ms))); adj={x:[] for x in vertices}
    for idx,(x,y,e,*_) in enumerate(es): adj[x].append((y,e,idx)); adj[y].append((x,-e,idx))
    unseen=set(vertices); comps=[]
    while unseen:
        root=min(unseen); unseen.remove(root); t={root:0}; paths={root:[]}; q=[root]
        for x in q:
            for y,e,idx in adj[x]:
                if y not in t:
                    t[y]=t[x]+e; paths[y]=paths[x]+[[idx, 1 if es[idx][0]==x and es[idx][1]==y and es[idx][2]==e else -1]]; q.append(y); unseen.remove(y)
        arrows=[(i,x,z) for i,m in enumerate(ms) for x,z in sorted(m.items()) if x in t]
        eliminations={}; admissible=[]
        for d in range(1,n+1):
            witness=None
            for idx,(x,y,e,*_) in enumerate(es):
                if x in t and (t[y]-t[x]-e)%d: witness={'kind':'edge','edge':idx}; break
            if witness is None:
                for x,y in itertools.combinations(sorted(t),2):
                    if (t[x]-t[y])%d==0: witness={'kind':'sites','x':x,'y':y}; break
            if witness is None:
                for a,b in itertools.combinations(arrows,2):
                    i,x,z=a; j,y,w=b
                    if (z==w) != ((t[x]+K[i]-t[y]-K[j])%d==0): witness={'kind':'outputs','a':list(a),'b':list(b)}; break
            if witness: eliminations[str(d)]=witness
            else: admissible.append(d)
        comps.append({'root':root,'potentials':t,'paths':paths,'admissible':admissible,'eliminations':eliminations})
    return {'edges':es,'components':comps,'general_reject':any(not c['admissible'] for c in comps),'cycle_reject':any(n not in c['admissible'] for c in comps)}

def verify(ms,n,result):
    # Independent witness verification: reconstruct each path by walking original arrows.
    es=result['edges']; sites=set().union(*(set(m) for m in ms)); visited=set()
    for c in result['components']:
        ts={}; root=c['root']
        for key,path in c['paths'].items():
            x=int(key); cur=root; t=0
            for idx,sign in path:
                a,b,e,i,j,z=es[idx]
                assert i!=j and ms[j].get(a)==z and ms[i].get(b)==z and e==K[j]-K[i] and sign in (-1,1)
                if sign==1: assert cur==a; cur=b; t+=e
                else: assert cur==b; cur=a; t-=e
            assert cur==x; ts[x]=t
        assert root in ts and not (visited & ts.keys()); visited.update(ts)
        assert {int(k):v for k,v in c['potentials'].items()}==ts
        for d,w in c['eliminations'].items():
            d=int(d); kind=w['kind']
            if kind=='edge':
                a,b,e,i,j,z=es[w['edge']]; assert ms[j].get(a)==z and ms[i].get(b)==z and e==K[j]-K[i] and a in ts and b in ts and (ts[b]-ts[a]-e)%d
            elif kind=='sites':
                a,b=w['x'],w['y']; assert a!=b and a in ts and b in ts and (ts[a]-ts[b])%d==0
            elif kind=='outputs':
                i,a,z=w['a']; j,b,v=w['b']; assert ms[i].get(a)==z and ms[j].get(b)==v and a in ts and b in ts and ((z==v)!=((ts[a]+K[i]-ts[b]-K[j])%d==0))
            else: raise AssertionError(kind)
        assert sorted(map(int,c['eliminations']))==[d for d in range(1,n+1) if d not in c['admissible']]
    assert visited==sites
    assert result['general_reject']==any(not c['admissible'] for c in result['components'])
    assert result['cycle_reject']==any(n not in c['admissible'] for c in result['components'])

def direct(ms,n):
    # Separate modular closure, reconstructed from output equalities, without graph potentials.
    sites=set().union(*(set(m) for m in ms)); relations=[]
    for i in range(4):
        for j in range(i+1,4):
            for x,z in ms[j].items():
                for y,w in ms[i].items():
                    if z==w: relations.append((x,y,K[j]-K[i]))
    groups=[]; todo=set(sites)
    while todo:
        members={min(todo)}
        while True:
            more=members | {v for a,b,e in relations if a in members or b in members for v in (a,b)}
            if more==members: break
            members=more
        todo-=members; allowed=[]
        for d in range(1,n+1):
            r={min(members):0}; changed=True; bad=False
            while changed:
                changed=False
                for a,b,e in relations:
                    if a not in members: continue
                    if a in r and b in r:
                        if (r[b]-r[a]-e)%d: bad=True
                    elif a in r: r[b]=(r[a]+e)%d; changed=True
                    elif b in r: r[a]=(r[b]-e)%d; changed=True
            if bad or len(set(r.values()))<len(members): continue
            arr=[(i,x,z) for i,m in enumerate(ms) for x,z in m.items() if x in members]
            if any((z==w)!=((r[x]+K[i]-r[y]-K[j])%d==0) for (i,x,z),(j,y,w) in itertools.combinations(arr,2)): continue
            allowed.append(d)
        groups.append((tuple(sorted(members)),allowed))
    return sorted(groups)

def checked(ms,n):
    a=graph(ms,n); verify(ms,n,a); b=direct(ms,n)
    assert sorted((tuple(sorted(c['potentials'])),c['admissible']) for c in a['components'])==b
    return a

def power(g,k):
    if k<0: g=[g.index(i) for i in range(len(g))]; k=-k
    p=list(range(len(g)))
    for _ in range(k): p=[g[x] for x in p]
    return p

def plant(h,g,dom): return [{x:h[power(g,k)[x]] for x in d} for k,d in zip(K,dom)]
def save(name,obj): (R/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
def capability():
    start=time.monotonic(); result={}; fixture=None
    for n in (3,4):
        perms=list(itertools.permutations(range(n))); dom=[list(range(n)) if i%2==0 else list(range(n-1)) for i in range(4)]
        for h in perms:
            for g in perms: assert not checked(plant(h,g,dom),n)['general_reject']
        result[f'n{n}_positive']=len(perms)**2
    perms=list(itertools.permutations(range(3))); dom=[range(3)]*4
    feasible={tuple(tuple(m[x] for x in range(3)) for m in plant(h,g,dom)) for h in perms for g in perms}
    counts={'feasible':len(feasible),'false_rejections':0,'infeasible_rejected':0,'infeasible_unresolved':0}
    candidates=[]
    for tup in itertools.product(perms,repeat=4):
        ms=[dict(enumerate(p)) for p in tup]; z=checked(ms,3); rej=z['general_reject']
        if tup in feasible: counts['false_rejections']+=rej
        elif rej: counts['infeasible_rejected']+=1; candidates.append(ms)
        else: counts['infeasible_unresolved']+=1
    for ms in candidates:
        if old.engine(ms)['certificate'] is None: fixture=(3,ms); break
    result['full_n3']=counts; assert not counts['false_rejections']
    # Domain trap and noncommuting legal full coset, multi-cycle, zero loop and periodic potentials.
    assert old.compose({0:1,1:2},{1:0})=={1:1}
    a=plant((1,0,2),(1,2,0),[range(3)]*4); assert a[2][a[0][0]]!=a[0][a[2][0]]; assert not checked(a,3)['general_reject']
    for g in ([1,0,3,2],[1,2,3,0],[0,1,2,3]): assert not checked(plant(list(range(4)),g,[range(4)]*4),4)['general_reject']
    if fixture is None:
        rng=random.Random(210000001)
        for trial in range(20000):
            n=4; ms=[dict(zip(rng.sample(range(n),rng.randrange(1,n+1)),rng.sample(range(n),rng.randrange(1,n+1)))) for _ in []] # generated below
            ms=[]
            for _ in range(4):
                size=rng.randrange(1,n+1); ms.append(dict(zip(rng.sample(range(n),size),rng.sample(range(n),size))))
            z=checked(ms,n)
            if z['general_reject'] and old.engine(ms)['certificate'] is None:
                feasible_here=any(all(all(plant(h,g,[range(n)]*4)[i][x]==v for x,v in m.items()) for i,m in enumerate(ms)) for h in itertools.permutations(range(n)) for g in itertools.permutations(range(n)))
                assert not feasible_here; fixture=(n,ms); result['fixture_search_trial']=trial; break
    result['seconds']=time.monotonic()-start
    if fixture:
        n,ms=fixture; z=checked(ms,n); save('STRICT_WITNESS.json',{'n':n,'maps':ms,'certificate':z,'baseline_unresolved':old.engine(ms)['certificate'] is None,'direct_exhaustive_hg_feasible':False})
        # Mutations are rejected by direct witness verifier.
        import copy
        broken=copy.deepcopy(z); c=next(c for c in broken['components'] if not c['admissible']); c['eliminations']['1']={'kind':'sites','x':c['root'],'y':c['root']}
        try: verify(ms,n,broken); raise RuntimeError('mutation accepted')
        except AssertionError: pass
        result['strict_improvement']=True; result['mutation_rejected']=True
    else: result['strict_improvement']=False
    save('CAPABILITY.json',result)
    print(json.dumps(result),flush=True)
if __name__=='__main__': capability()
