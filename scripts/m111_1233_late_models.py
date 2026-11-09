"""Late neutral-word source prior: no forced post-forkXYZrejoin before49."""
from m111_1233_bridge_models import *
def late_designs():
    out=[dict(d,name='LATE_'+d['name'],new=False,source_prior='Neutralpalindromefirst;theXYZorYXZidentitywordisplacedimmediatelybeforethe54/58anchor.Thisisaplantprior,notalegaltextrestriction.')for d in bridge_designs()]
    for i,(kind,law,persona)in enumerate([('BACKREAD',0,'sign-language movement transcriber'),('DIGRAPH',1,'mosaic tessera joint conservator')],12):
        d=dict(out[law*2]);d.update(name='LATE_KLEIN_'+kind,index=i,kind=kind,law=law,new=True,route='e',persona=persona,mechanism='The copied action word is read after a reversible '+kind+'innerorderchange.Bodyroleschange surface order while actualS3latentcopiesretain arbitrary noncommuting isomorphs.');out.append(d)
    return out
def render(d,z,inverse=False):
    if d['kind']in('BACKREAD','DIGRAPH'):return transform(d,0,z,'EN',inverse)
    return bridge_transform(d,z,inverse)
def late_replay(d,key,sig,p,lang='EN'):
    assert key==0;aa=bridge_actions(d['law']);out=[]
    for row in render(d,p,True):
        h=list(sig);rr=[]
        for a in row:
            site,perm,_=aa[a];rr.append(h[site]);h=[h[perm[x]]for x in range(83)]
        out.append(rr)
    return out
@lru_cache(None)
def late_grammar(tied=True):
    ds=DSU();_,forks=geometry()
    for(a,b),f in forks.items():
        for t in range(f):ds.join((a,t),(b,t))
    for t,e in enumerate(MASK):
        if e:ds.join((0,t),(1,t))
    if tied:
        for cl in source_classes(False):
            for c in cl[1:]:ds.join(cl[0],c)
    ds.join((5,54),(7,58))
    for b in(0,1):
        for t in(24,32):ds.join((b,t),(b,t+3));ds.join((b,t+1),(b,t+2))
    f=forks[5,7];forced=[]
    for b,end,word in((5,54,[23,24,25]),(7,58,[24,23,25])):
        stop=end-3
        for t in range(f,f+(stop-f)//2):ds.join((b,t),(b,stop-1-(t-f)))
        for j,v in enumerate(word):forced.append(((b,stop+j),v))
    owner={(b,t):ds.find((b,t))for b,n in enumerate(L)for t in range(n)};fixed={};issues=[]
    for c,v in forced:
        x=owner[c]
        if x in fixed and fixed[x]!=v:issues.append(dict(reason='FORCED_VALUE_CONFLICT',cell=c))
        fixed[x]=v
    neq=[(owner[a,f],owner[b,f])for(a,b),f in forks.items()]+[(owner[0,t],owner[1,t])for t,e in enumerate(MASK)if not e]
    for a,b in neq:
        if a==b or(a in fixed and b in fixed and fixed[a]==fixed[b]):issues.append(dict(reason='FORK_CONFLICT',cells=[a,b]))
    return owner,fixed,neq,issues
def late_source(d,seed,tied=True,iid=False):
    strings,prov=raw_source('EN',str(seed)+':source');owner,fixed,neq,issues=late_grammar(tied);assert not issues,issues;r=random.Random(str(seed)+':classes');base=[[ABC.index(c)for c in row]for row in strings];vals={x:r.randrange(27)if iid else base[x[0]][x[1]]for x in set(owner.values())};vals.update(fixed);adj=collections.defaultdict(set)
    for a,b in neq:adj[a].add(b);adj[b].add(a)
    for x in sorted(adj):
        if x not in fixed and any(vals[x]==vals[y]for y in adj[x]):vals[x]=r.choice([v for v in range(27)if all(v!=vals[y]for y in adj[x])])
    assert all(vals[a]!=vals[b]for a,b in neq);z=[[vals[owner[b,t]]for t in range(n)]for b,n in enumerate(L)];sig=random.Random(str(seed)+':naming').sample(range(83),83);p=render(d,z);assert render(d,p,True)==z
    return dict(plaintext=p,latent=z,key=0,sigma=sig,seed=seed,source=prov,iid=iid,prior='late_neutral_word')
