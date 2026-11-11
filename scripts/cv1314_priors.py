"""Frozen pure predecessor definitions for Noita puzzle practice plants."""

def readers(n=83,a=27): return [n*i//a for i in range(a)]

def banks(n=83,a=27):return list(range(0,81,3)) if (n,a)==(83,27) else readers(n,a)

def defect(p):
    unseen=set(range(len(p))); cycles=0
    while unseen:
        j=next(iter(unseen));cycles+=1
        while j in unseen:unseen.remove(j);j=p[j]
    return len(p)-cycles

def endpoint(tape,n):
    p=list(range(n))
    for u,v in tape:p[u],p[v]=p[v],p[u]
    return p

def legal(T,n=83,a=27,radius=2,disabled=False):
    if len(T)!=a or T[0]!=list(range(n)):return False
    Rb=banks(n,a)
    for x,p in enumerate(T):
        if sorted(p)!=list(range(n)):return False
        d=defect(p)
        if d>radius or d%2:return False
        if not disabled and any((p[r]+1)%n==Rb[x] for r in Rb):return False
    return True

def pulls(T,n=83):return [tuple((j+1)%n for j in p) for p in T]

def uniform_key(seed,n=83,a=27,radius=2):
    rng=random.Random(seed);rs=banks(n,a)
    # Polynomial product prod(1+j*z). A chosen maximum j has j equiprobable
    # smaller endpoints. This samples endpoints uniformly, rather than swap tapes.
    dp=[[0]*(radius+1) for _ in range(n)];dp[0][0]=1
    for j in range(1,n):
        dp[j]=[dp[j-1][d]+(j*dp[j-1][d-1] if d else 0) for d in range(radius+1)]
    def weighted(items):
        z=rng.randrange(sum(w for _,w in items))
        for v,w in items:
            if z<w:return v
            z-=w
        raise AssertionError('weighted choice')
    T=[list(range(n))];attempts=[]
    for x in range(1,a):
        count=0
        while True:
            count+=1;d=weighted([(d,dp[n-1][d]) for d in range(0,radius+1,2)])
            todo=d;tape=[]
            for j in range(n-1,0,-1):
                if todo and rng.randrange(dp[j][todo])<j*dp[j-1][todo-1]:
                    tape.append([rng.randrange(j),j]);todo-=1
            assert not todo
            p=endpoint(tape[::-1],n)
            if all((p[r]+1)%n!=rs[x] for r in rs):break
        T.append(p);attempts.append(count)
    q=list(range(n));rng.shuffle(q);assert legal(T,n,a,radius)
    return dict(T=T,q=q,rejection_attempts=attempts)

def wide_local(row,j,rs,s,legacy=False):
 n=len(row)
 if sorted(row)!=list(range(n)):return False
 moved=sum(i!=v for i,v in enumerate(row))
 if j==0 and moved:return False
 if legacy:
  if defect(row)>2 or defect(row)%2:return False
 elif j and moved!=s:return False
 return all((row[r]+1)%n!=rs[j] for r in rs)

def wide_legal(T,n,a,s,legacy=False):
 return len(T)==a and all(len(row)==n and wide_local(row,j,banks(n,a),s,legacy) for j,row in enumerate(T))

def wide_key(seed,s,n=83,a=27,unmoved=()):
 rng=random.Random(seed);rs=banks(n,a);T=[list(range(n))];attempts=[]
 assert 2<=s<=n
 for j in range(1,a):
  count=0
  while True:
   count+=1;subset=sorted(rng.sample(range(n),s));images=subset[:]
   while True:
    rng.shuffle(images)
    if all(u!=v for u,v in zip(subset,images)):break
   row=list(range(n))
   for u,v in zip(subset,images):row[u]=v
   if j in unmoved:row=list(range(n))
   if wide_local(row,j,rs,s):break
  T.append(row);attempts.append(count)
 q=list(range(n));rng.shuffle(q);assert wide_legal(T,n,a,s)
 return dict(T=T,q=q,rejection_attempts=attempts)

def key(kind,seed):
    """Exact lane draws; row rejections count only the no-double predicate."""
    if kind=='L1249':
        k=uniform_key(seed); T=k['T']; U=pulls(T); q=k['q']; tries=k['rejection_attempts']; step=1
    elif kind.startswith('W'):
        k=wide_key(seed,int(kind[1:])); T=k['T']; U=pulls(T); q=k['q']; tries=k['rejection_attempts']; step=1
    else:
        rng=random.Random(seed); step=1; step_tries=0; tries=[]; U=[]; T=[]
        if kind.startswith('Q'):
            while True:
                step_tries+=1; step=rng.randrange(1,N)
                if all((r+step)%N!=0 for r in READERS):break
            T=[list(range(N))]; U=[[(r+step)%N for r in range(N)]]
        for a in range(len(U),A):
            count=0
            while True:
                count+=1; t=list(range(N))
                if kind=='C0nd':rng.shuffle(t); u=t[:]
                else:
                    sites=sorted(rng.sample(range(N),int(kind[1:]))); image=sites[:]
                    while True:
                        rng.shuffle(image)
                        if all(x!=y for x,y in zip(sites,image)):break
                    for x,y in zip(sites,image):t[x]=y
                    u=[(x+step)%N for x in t]
                if all(u[r]!=READERS[a] for r in READERS):break
            U.append(u); T.append(t); tries.append(count)
        q=list(range(N)); rng.shuffle(q)
    assert all(sorted(u)==list(range(N)) for u in U)
    assert all(U[a][r]!=READERS[a] for a in range(A) for r in READERS)
    mix=collections.Counter('identity' if defect(t)==0 else 'three_cycle' if sum(i!=x for i,x in enumerate(t))==3 else 'two_swaps' if defect(t)==2 else 'other' for t in T) if kind=='L1249' else {}
    return q,U,dict(row_accepted=len(tries),row_attempted=sum(tries),row_attempts=tries,step=step,step_attempts=locals().get('step_tries',0),mixture=dict(mix))

def encode(pt,deck,moves,trace=False):
    ct=[]; states=[]
    for row in pt:
        d=deck[:]; out=[]; ss=[d]
        for a in row:
            out.append(d[3*a]); d=[d[x] for x in moves[a]]
            if trace: ss.append(d)
        ct.append(out); states.append(ss)
    assert all(x!=y for row in ct for x,y in zip(row,row[1:]))
    return (ct,states) if trace else ct

def physical(pt,deck,moves):
    pushes=[inverse(u) for u in moves]; out=[]
    for row in pt:
        locations=inverse(deck); obs=[]
        for a in row:
            obs.append(locations.index(3*a)); locations=[pushes[a][s] for s in locations]
        out.append(obs)
    return out

def opening(i,j):
    if i<3: return 24 if j<3 else 2
    if i>=6: return 20
    if i in (4,6,7,8) and j in (4,6,7,8): return 9
    return 5

def lcp(a,b):
    return next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def persistent_decode(ct,deck,moves):
 pt=[]
 for row in ct:
  d=deck[:];text=[]
  for y in row:
   r=d.index(y);assert r%3==0 and r//3<A
   a=r//3;text.append(a);d=[d[x] for x in moves[a]]
  pt.append(text)
 return pt

def independent(ct,ws,base,edits=(),detail=False,n=83):
    """Independent flood-fill source/chart closure; no native proof machinery."""
    lens=list(map(len,ct)); off=[sum(lens[:b]) for b in range(len(ct))]
    cells=[(b,t) for b,nn in enumerate(lens) for t in range(nn)]
    def pos(c): return off[c[0]]+c[1]
    holes=set(map(tuple,edits)); graph=[set() for _ in cells]
    edges=list(base)
    for w in ws:
        for k in range(w['n']):
            a=(w['i'],w['s']+k); b=(w['j'],w['t']+k)
            if a not in holes and b not in holes: edges.append((a,b))
    for a,b in edges: graph[pos(a)].add(pos(b)); graph[pos(b)].add(pos(a))
    labels=[-1]*len(cells); groups=[]
    for v in range(len(cells)):
        if labels[v]>=0: continue
        group=[]; stack=[v]; labels[v]=len(groups)
        while stack:
            x=stack.pop(); group.append(x)
            for y in graph[x]:
                if labels[y]<0: labels[y]=labels[v]; stack.append(y)
        groups.append(group)
    pairs={tuple(sorted(p)) for g in groups for p in itertools.combinations(g,2)}
    runs=[]; chart=collections.defaultdict(set)
    def tie(a,b): chart[a].add(b); chart[b].add(a)
    for b in range(1,len(ct)):
        for g in range(n): tie((0,0,g),(b,0,g))
    for a,b in sorted(pairs):
        i,s=cells[a]; j,t=cells[b]
        if s and t and (a-1,b-1) in pairs: continue
        nn=1
        while s+nn<lens[i] and t+nn<lens[j] and (a+nn,b+nn) in pairs: nn+=1
        arrows=sorted({(ct[i][s+k],ct[j][t+k]) for k in range(nn)})
        runs.append(dict(i=i,s=s,j=j,t=t,n=nn,arrows=arrows))
        for k in range(nn+1):
            for x,y in arrows: tie((i,s+k,x),(j,t+k,y))
    seen=set(); colliding=set(); component={}; comp=0
    for v in list(chart):
        if v in seen: continue
        stack=[v];seen.add(v); rows={}
        while stack:
            x=stack.pop(); component[x]=comp; row=x[:2]
            if row in rows and rows[row]!=x[2]: colliding.add(row)
            rows[row]=x[2]
            for y in chart[x]:
                if y not in seen: seen.add(y);stack.append(y)
        comp+=1
    result=dict(survives=not colliding,colliding_rows=len(colliding))
    if detail:
        for r in runs:
            left={component.get((r['i'],r['s'],x),('l',x)):x for x in range(n)}
            r['arrows']=[[left[component[(r['j'],r['t'],y)]],y] for y in range(n) if (r['j'],r['t'],y) in component and component[(r['j'],r['t'],y)] in left]
        result.update(runs=runs,source_classes=groups)
    return result
