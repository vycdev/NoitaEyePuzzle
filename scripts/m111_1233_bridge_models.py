"""Correct S3 action-word origin, gauge-fixed endings, no entrance charts.

The three rare-letter actions form a Klein four-group. XYZ and YXZ are
identity words with different first letters. Other letters do not commute
with that group. All27actions are involutions and universally avoid doubles.
The legal source condition is equality of two prefix PRODUCTS, not any
particular padding text. Palindromes are a reproducible plant prior only.
"""
from m111_1233_round3_models import *
ENTRY=[86,89,92,50,52,54,56,58,60]
PAIR_LAWS=[[(1,28),(2,31),(3,35)],[(1,28),(2,31),(3,35)],[(1,28),(2,31),(3,35)],[(1,17),(3,34),(8,45),(12,50)],[(1,16),(4,25),(9,35),(12,43),(20,51)],[(1,29),(5,39),(10,44),(14,47),(19,52),(22,55)]]
EXTRA=[0,5,24,0,0,0]
def bridge_designs():
    out=[]
    for law in range(6):
        for n in (1,2):
            i=len(out);out.append(dict(name='S3_KLEIN'+str(law)+'_ENDING'+str(n),index=i,law=law,kind='ENDING'+str(n),extra=0,bridge='STATE_PRODUCT_EQUALITY',keys=[0],mechanical_bits=0,naming_bits=math.lgamma(84)/math.log(2),total_bits=math.lgamma(84)/math.log(2),new=n==1,persona=PERSONAS[i%8],route='b',mechanism='Latent repeatedS3actionwords yield arbitrary noncommuting ciphertext isomorphs. Surface word endings shift by the body role. A neutral prefix-product bridge makes the one-symbol(5,54)/(7,58)comparison literal; other17comparisons are tested. No34cellalignedcopy is assumed.',framing='Common83!naming; no clock reset. Inner ending map identity before49; after49changes last'+str(n)+'letters per word by body role modulo26. Mechanical orientation fixed0 by convention, so naming gauges never alter plaintext.',source_law='109opening+17mask latent equalities, actualS3latentcopies, one tied anchor z[5,54]=z[7,58], and equality of the two prefix action products at those anchors. General neutral words are legal; canonical Klein-triple+palindrome source is a plant prior only.',novelty='Six scoped specified outside-action/Klein compositions; six ending-width extensions. Group actions, Klein groups, neutral words and inflection maps are established primitives. No atlas or per-position output chart.'))
    return out
@lru_cache(None)
def bridge_actions(law):
    out=[]
    for z in range(27):
        cycles=[];perm=list(range(83))
        if z in (23,24,25):
            others=[x for x in (23,24,25)if x!=z];cycles=[[82,z],others]
        else:
            cycles=[[z,27+z]];used={27+z}
            for a,b in PAIR_LAWS[law]:
                x,y=27+(z+a)%56,27+(z+b)%56;assert x not in used and y not in used and x!=y;used|={x,y};cycles.append([x,y])
            rem=[27+(z+j+3)%56 for j in range(56)if 27+(z+j+3)%56 not in used]
            for j in range(min(EXTRA[law],len(rem)//2)):cycles.append([rem[j],rem[-j-1]])
        for cy in cycles:
            a,b=cy;perm[a]=b;perm[b]=a
        assert all(perm[perm[x]]==x for x in range(83));out.append((z,tuple(perm),tuple(tuple(c)for c in cycles)))
    return tuple(out)
def bridge_transform(d,z,inverse=False):return transform3(d,0,z,'EN',inverse)
def bridge_encode(d,sig,z):
    aa=bridge_actions(d['law']);out=[]
    for row in z:
        h=list(sig);rr=[]
        for a in row:
            site,_,cycles=aa[a];rr.append(h[site])
            for x,y in cycles:h[x],h[y]=h[y],h[x]
        out.append(rr)
    return out
def bridge_replay(d,key,sig,p,lang='EN'):
    assert key==0;aa=bridge_actions(d['law']);out=[]
    for row in bridge_transform(d,p,True):
        h=list(sig);rr=[]
        for a in row:
            site,perm,_=aa[a];rr.append(h[site]);h=[h[perm[x]]for x in range(83)]
        out.append(rr)
    return out
@lru_cache(None)
def bridge_grammar(tied=True):
    ds=DSU();_,forks=geometry()
    for(a,b),f in forks.items():
        for t in range(f):ds.join((a,t),(b,t))
    for t,e in enumerate(MASK):
        if e:ds.join((0,t),(1,t))
    if tied:
        for cl in source_classes(False):
            for c in cl[1:]:ds.join(cl[0],c)
    # One entry letter, not a2cellor34cellcopy.
    ds.join((5,54),(7,58))
    for b in(0,1):
        for t in(24,32):ds.join((b,t),(b,t+3));ds.join((b,t+1),(b,t+2))
    f=forks[5,7];forced=[]
    for b,end,word in((5,54,[23,24,25]),(7,58,[24,23,25])):
        for j,v in enumerate(word):forced.append(((b,f+j),v))
        st=f+3
        for t in range(st,st+(end-st)//2):ds.join((b,t),(b,end-1-(t-st)))
    owner={(b,t):ds.find((b,t))for b,n in enumerate(L)for t in range(n)};fixed={};issues=[]
    for c,v in forced:
        x=owner[c]
        if x in fixed and fixed[x]!=v:issues.append(dict(reason='FORCED_VALUE_CONFLICT',cell=c))
        fixed[x]=v
    neq=[(owner[a,f],owner[b,f])for(a,b),f in forks.items()]+[(owner[0,t],owner[1,t])for t,e in enumerate(MASK)if not e]
    for a,b in neq:
        if a==b or(a in fixed and b in fixed and fixed[a]==fixed[b]):issues.append(dict(reason='FORK_CONFLICT',cells=[a,b]))
    return owner,fixed,neq,issues
def bridge_source(d,seed,tied=True,iid=False):
    # Domain-separated deterministic substreams of the reserved case seed.
    strings,prov=raw_source('EN',str(seed)+':source');owner,fixed,neq,issues=bridge_grammar(tied);assert not issues,issues;r=random.Random(str(seed)+':classes');base=[[ABC.index(c)for c in row]for row in strings]
    vals={x:r.randrange(27)if iid else base[x[0]][x[1]]for x in set(owner.values())};vals.update(fixed);adj=collections.defaultdict(set)
    for a,b in neq:adj[a].add(b);adj[b].add(a)
    for x in sorted(adj):
        if x not in fixed and any(vals[x]==vals[y]for y in adj[x]):vals[x]=r.choice([v for v in range(27)if all(v!=vals[y]for y in adj[x])])
    assert all(vals[a]!=vals[b]for a,b in neq)
    z=[[vals[owner[b,t]]for t in range(n)]for b,n in enumerate(L)];sig=random.Random(str(seed)+':naming').sample(range(83),83);p=bridge_transform(d,z);assert bridge_transform(d,p,True)==z
    return dict(plaintext=p,latent=z,key=0,sigma=sig,seed=seed,source=prov,iid=iid)
def bridge_metrics(ct,p):
    _,forks=geometry();s3=[pattern(ct[w['i']][w['start']:w['end']])==pattern(ct[w['j']][w['other_start']:w['other_end']])for w in windows()];literal=[ct[w['i']][w['start']:w['end']]==ct[w['j']][w['other_start']:w['other_end']]for w in windows()];pliteral=[p[w['i']][w['start']:w['end']]==p[w['j']][w['other_start']:w['other_end']]for w in windows()];pairs=list(itertools.combinations(range(3),2))+list(itertools.combinations(range(3,9),2));anchors=[ct[a][ENTRY[a]]==ct[b][ENTRY[b]]for a,b in pairs];c=collections.Counter(sum(ct,[]));m=dict(S3_isomorphs=sum(s3),S3_per_span=s3,S3_nonliteral=sum(not x for x in literal),surface_nonliteral=sum(not x for x in pliteral),anchor_nonliteral=sum(not x for x in anchors),anchor_per_pair_literal=anchors,labels=len(c),max_count=max(c.values()),no_doubles=all(x!=y for row in ct for x,y in zip(row,row[1:])),mask=[x==y for x,y in zip(ct[0][:49],ct[1][:49])]==MASK,forks=all(next((t for t,(x,y)in enumerate(zip(ct[a],ct[b]))if x!=y),min(L[a],L[b]))==f for(a,b),f in forks.items()))
    m['strict']=m['S3_isomorphs']==18 and m['S3_nonliteral']==18 and m['anchor_nonliteral']==17 and m['surface_nonliteral']>=1
    m['physical']=m['strict']and m['labels']==83 and m['max_count']<=35 and m['no_doubles']and m['mask']and m['forks'];return m
