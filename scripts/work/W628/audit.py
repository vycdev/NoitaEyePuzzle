from solve import *

def cnf(g,q,k):
    # A vertex may select several slots, as any one would work.
    # Name the first |q| slots by the clique. Omit impossible choices.
    free=[v for v in g if v not in q]
    literals={(v,i):1+k*v+i for v in free for i in range(k)
              if i>=len(q) or not g[v]>>q[i]&1}
    clauses=[tuple(literals[v,i] for i in range(k) if (v,i) in literals) for v in free]
    clauses+=[(-literals[v,i],-literals[w,i]) for v,w in itertools.combinations(free,2)
              if g[v]>>w&1 for i in range(k) if (v,i) in literals and (w,i) in literals]
    return clauses

def refute(clauses):
    # Tree labelled with a splitting variable. Zero means unit contradiction.
    while True:
        units={c[0] for c in clauses if len(c)==1}
        if () in clauses or any(-u in units for u in units):return 0
        if not units:break
        clauses=[tuple(x for x in c if -x not in units) for c in clauses if units.isdisjoint(c)]
    assert clauses,'satisfiable'
    v=abs(Counter(abs(x) for c in clauses for x in c).most_common(1)[0][0])
    return [v,refute(clauses+[(v,)]),refute(clauses+[(-v,)])]

def check(clauses,proof,facts=frozenset()):
    if proof:
        v,left,right=proof
        return check(clauses,left,facts|{v})+check(clauses,right,facts|{-v})
    a=set(facts)
    while True:
        n=len(a)
        for c in clauses:
            if any(x in a for x in c):continue
            u=[x for x in c if -x not in a]
            if not u:return 1
            if len(u)==1:a.add(u[0])
        assert len(a)>n

def audit(xs,d):
    q,groups=d['clique'],d['groups']
    verify(xs,q,groups)
    g,p=events(xs)
    assert p==d['peaks']
    if len(groups)>len(q):
        formula=cnf(g,q,len(groups)-1)
        tree=refute(formula)
        return dict(clauses=len(formula),leaves=check(formula,tree),tree=tree)

def partitions(seq):
    if not seq:
        yield []
    else:
        v=seq[-1]
        for p in partitions(seq[:-1]):
            yield p+[[v]]
            for i,c in enumerate(p):
                yield p[:i]+[c+[v]]+p[i+1:]

def brute(xs):
    g,_=events(xs)
    ok=lambda a:all(not g[v]>>w&1 for v,w in itertools.combinations(a,2))
    n=min(len(p) for p in partitions(list(g)) if all(map(ok,p)))
    w=max(r for r in range(len(g)+1) if any(all(g[v]>>u&1 for v,u in itertools.combinations(s,2))
          for s in itertools.combinations(g,r)))
    d=solve(xs)
    audit(xs,d)
    assert (w,n)==(len(d['clique']),len(d['groups']))
    return int(w<n)

def tiny():
    words=[s for r in range(1,5) for s in itertools.product(range(3),repeat=r)]
    a=sum(brute(xs) for xs in itertools.combinations_with_replacement(words,2))
    edges=list(itertools.combinations(range(5),2))
    b=sum(brute([[v] for v in range(5)]+[[v,w,v] for j,(v,w) in enumerate(edges) if i>>j&1])
          for i in range(1024))
    return {'pairs':len(words)*(len(words)+1)//2,'pair_gaps':a,'graphs':1024,'graph_gaps':b}

def plant(i):
    rng=seed('plant',i)
    k=3+i
    ranks=list(range(3*k))
    rng.shuffle(ranks)
    allocation=[ranks[j::k] for j in range(k)]
    xs=[]
    for _ in range(9):
        # Three successive waves, random member of each slot in each wave.
        for c in allocation:rng.shuffle(c)
        s=[]
        for wave in zip(*allocation):
            a=list(wave)
            rng.shuffle(a)
            if s and s[-1]==a[0]:a.reverse()
            s.extend(a)
            rng.shuffle(a)
            if s[-1]==a[0]:a.reverse()
            s.extend(a)
        xs.append(s)
    verify(xs,list(wave),allocation)
    d=solve(xs)
    assert k==len(d['clique'])==len(d['groups'])==max(d['peaks'])[0]
    return k

if __name__=='__main__':
    t=time.perf_counter()
    saved=json.loads((OUT/'allocations.json').read_text())
    proofs={k:audit(xs,saved[k]) for k,xs in cases(inputs())}
    print(proofs,flush=True)
    results=dict(proofs=proofs,tiny=tiny(),plants=[plant(i) for i in range(24)])
    (OUT/'checks.json').write_text(json.dumps(results)+'\n')
    print(results['tiny'],results['plants'],time.perf_counter()-t)
