"""Identity-word bridges: source grammar, not per-position entrance charts."""
from m111_1233_models import *
BRIDGES=['NOOP_PAIRS','NOOP_PALINDROME','TRIPLE_PAIRS','TRIPLE_PALINDROME']
def designs2():
    out=[]
    for bridge in BRIDGES:
        for density,kind in ((3,'WORD_EVENT'),(13,'BLANK'),(27,'WHEEL')):
            i=len(out);name=bridge+'_D'+str(density)+'_'+kind
            out.append(dict(name=name,index=i,kind=kind,bridge=bridge,density=density,new=density==3,route='a'if kind=='WORD_EVENT'else'd',persona=PERSONAS[(i+2)%8],keys=list(range(16)),mechanical_bits=4,naming_bits=math.lgamma(84)/math.log(2),total_bits=4+math.lgamma(84)/math.log(2),mechanism='Outer involutions undo by reversed action words. Prefix holes use two identity letters or order-three triples, followed by adjacent equal pairs or a palindromic action word. Distinct-length bridges end at the same permutation state for the sole literal old span. Other copied inner words acquire arbitrary noncommuting transports. Reversible '+kind+' makes surface copies nonliteral.',framing='No clock resets. Common initial83naming. One deterministic body-role inner parameter, identity before49. All identity bridges belong to the planted source prior, not a fitted output chart.',copy_origin='Joint latent action-word equalities at all S3 and old cores; no surface plaintext equality asserted after49. Header hole words act as identity, so all49mask equalities can rejoin without a clock reset.',source_qualification='Artificial identity-word source grammar, overlaid on public-book windows. It is not a claim that natural prose contains such padding. Source adequacy is tested by the same admission profile, not assumed.'))
    return out
@lru_cache(None)
def action2(density,k,triples=False):
    out=[]
    for z in range(27):
        site=(z+k)%27;perm=list(range(83));cycles=[]
        if z in (23,25):
            if triples:
                cycle=[site,27+(z+k)%56,27+(z+k+19)%56];cycles.append(cycle)
                for j,x in enumerate(cycle):perm[x]=cycle[(j+1)%3]
        else:
            o=27+(z+k)%56;cycles.append([site,o]);perm[site]=o;perm[o]=site
            rem=[27+(j+z+k+1)%56 for j in range(56)if 27+(j+z+k+1)%56!=o]
            for j in range(min(density,27)):
                a,b=rem[j],rem[-j-1];cycles.append([a,b]);perm[a]=b;perm[b]=a
        assert sorted(perm)==list(range(83))
        if z not in (23,25):assert all(perm[perm[x]]==x for x in range(83))
        out.append((site,tuple(perm),tuple(tuple(c)for c in cycles)))
    return tuple(out)
def encode2(d,k,sig,z):
    aa=action2(d['density'],k,d['bridge'].startswith('TRIPLE'));out=[]
    for row in z:
        h=list(sig);rr=[]
        for a in row:
            site,perm,cycles=aa[a];rr.append(h[site])
            for cycle in cycles:
                v=h[cycle[0]]
                for x,y in zip(cycle,cycle[1:]):h[x]=h[y]
                h[cycle[-1]]=v
        out.append(rr)
    return out
@lru_cache(None)
def grammar(bridge,tied=True):
    d=DSU();_,forks=geometry()
    for (a,b),f in forks.items():
        for t in range(f):d.join((a,t),(b,t))
    for t,eq in enumerate(MASK):
        if eq:d.join((0,t),(1,t))
    if tied:
        for cl in source_classes():
            for c in cl[1:]:d.join(cl[0],c)
    # Two independent4cell identity words, A B B A, restore the mask state.
    for b in (0,1):
        for t in (24,32):d.join((b,t),(b,t+3));d.join((b,t+1),(b,t+2))
    triples=bridge.startswith('TRIPLE');pal='PALINDROME'in bridge;forced=[];paired=[]
    for b,start,token in ((5,54,23),(7,58,25)):
        f=forks[5,7];n=3 if triples else 1
        for t in range(f,f+n):forced.append(((b,t),token))
        st=f+n;end=start
        if pal:
            for t in range(st,st+(end-st)//2):d.join((b,t),(b,end-1-(t-st)));paired.append((b,t))
        else:
            for t in range(st,end,2):d.join((b,t),(b,t+1));paired.append((b,t))
    fixed={};issues=[]
    for c,v in forced:
        x=d.find(c)
        if x in fixed and fixed[x]!=v:issues.append(dict(reason='FORCED_TOKEN_CONFLICT',cell=c,values=[fixed[x],v]))
        fixed[x]=v
    owner={(b,t):d.find((b,t))for b,n in enumerate(L)for t in range(n)}
    neq=[]
    for (a,b),f in forks.items():neq.append((owner[a,f],owner[b,f]))
    for t,e in enumerate(MASK):
        if not e:neq.append((owner[0,t],owner[1,t]))
    for a,b in neq:
        if a==b:issues.append(dict(reason='FORK_OR_MASK_CLASS_CONFLICT',cell=a))
        elif a in fixed and b in fixed and fixed[a]==fixed[b]:issues.append(dict(reason='FORCED_FORK_CONFLICT',cells=[a,b]))
    if triples:
        for b,t in paired:
            if owner[b,t]in fixed:issues.append(dict(reason='ORDER3_TOKEN_INSIDE_INVOLUTION_PAIR',cell=[b,t]))
        for b in (0,1):
            for st in (24,32):
                for t in range(st,st+4):
                    if owner[b,t]in fixed:issues.append(dict(reason='ORDER3_TOKEN_INSIDE_HEADER_PALINDROME',cell=[b,t]))
    if not triples:
        for b,n in enumerate(L):
            for t in range(n-1):
                a,c=owner[b,t],owner[b,t+1]
                if a in fixed and c in fixed and fixed[a]==fixed[c]:issues.append(dict(reason='FORCED_NOOP_DOUBLE',cells=[[b,t],[b,t+1]]))
    return owner,fixed,neq,issues
def source2(d,lang,seed,tied=True):
    strings,prov=raw_source(lang,seed);owner,fixed,neq,issues=grammar(d['bridge'],tied);assert not issues,issues
    r=random.Random(seed);base=[[ABC.index(c)for c in s]for s in strings];vals={x:base[x[0]][x[1]]for x in set(owner.values())}
    for x,v in list(vals.items()):
        if v in (23,25):vals[x]=r.randrange(23)
    vals.update(fixed);adj=collections.defaultdict(set)
    for a,b in neq:adj[a].add(b);adj[b].add(a)
    for x in sorted(adj):
        if x in fixed:continue
        if any(vals[x]==vals[y]for y in adj[x]):vals[x]=r.choice([v for v in range(27)if v not in (23,25)and all(v!=vals[y]for y in adj[x])])
    assert all(vals[a]!=vals[b]for a,b in neq)
    z=[[vals[owner[b,t]]for t in range(n)]for b,n in enumerate(L)];k,sig=draw(seed);p=transform(d,k,z,lang);assert transform(d,k,p,lang,True)==z
    return dict(plaintext=p,latent=z,key=k,sigma=sig,source=prov,language=lang,seed=seed)
def replay2(d,k,sig,p,lang='EN'):
    z=transform(d,k,p,lang,True);out=[];aa=action2(d['density'],k,d['bridge'].startswith('TRIPLE'))
    for row in z:
        h=list(sig);rr=[]
        for v in row:
            site,perm,_=aa[v];rr.append(h[site]);h=[h[perm[x]]for x in range(83)]
        out.append(rr)
    return out
