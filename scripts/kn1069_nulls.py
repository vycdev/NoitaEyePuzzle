from kn1069_run import *
definitions(ROOT/'scripts/rt1023_nulls.py',{'Hit','arr','pattern'},globals())
def make_null(parent,seed):
    """Finite constrained transpositions, protecting all eighteen copy blocks."""
    mask=[0]*1027;fixed=[0]*1027
    for b,n in enumerate(OPEN):fixed[OFF[b]:OFF[b]+n+1]=[1]*(n+1)
    blocks=geometry()
    for i,t,j,u,n in blocks:
        for b,s in [(i,t),(j,u)]:
            mask[OFF[b]+s:OFF[b]+s+n]=[1]*n
            for z in [s-1,s+n]:
                if 0<=z<L[b]:fixed[OFF[b]+z]=1
    equal=[parent[0][p]==parent[1][p] for p in range(min(L[0],L[1]))]
    for p,v in enumerate(equal):
        if v:fixed[p]=fixed[OFF[1]+p]=1
    flat=sum(parent,[]);child=copy.deepcopy(parent);rng=random.Random(seed);accepted=0
    for b in range(9):
        freebody=[t for t in range(L[b]) if not mask[OFF[b]+t] and not fixed[OFF[b]+t]]
        if len(freebody)<2:continue
        for _ in range(10000):
            t,u=rng.sample(freebody,2);row=child[b];row[t],row[u]=row[u],row[t]
            good=all(row[z]!=row[z+1] for z in {t-1,t,u-1,u} if 0<=z<L[b]-1)
            if good and b in [0,1]:good=all((child[0][z]==child[1][z])==equal[z] for z in [t,u] if z<len(equal))
            if good:accepted+=1
            else:row[t],row[u]=row[u],row[t]
    cf=sum(child,[]);pf=list(range(83));free=[p for p in range(1027) if not mask[p] and not fixed[p]]
    checks=dict(lengths=list(map(len,child))==L,labels=set(cf)==set(flat),histograms=all(collections.Counter(p)==collections.Counter(q) for p,q in zip(parent,child)),no_doubles=all(x!=y for row in child for x,y in zip(row,row[1:])),forks=all(lcp(parent[i],parent[j])==lcp(child[i],child[j]) for i,j in itertools.combinations(range(9),2)),e1w1_mask=equal==[child[0][p]==child[1][p] for p in range(len(equal))],fixed=all(not v or x==y for v,x,y in zip(fixed,flat,cf)),permutation=sorted(pf)==list(range(83)),copy_relabellings=all(not v or y==pf[x] for v,x,y in zip(mask,flat,cf)),copy_patterns=all(pattern(child[i][t:t+n])==pattern(child[j][u:u+n]) for i,t,j,u,n in blocks),changed=sum(x!=y for x,y in zip(flat,cf))>=30,changed_free=sum(flat[p]!=cf[p] for p in free)>=max(1,len(free)//10))
    assert all(checks.values()),checks
    return child,dict(seed=seed,checks=checks,permutation=pf,mask=mask,fixed=fixed,changed=sum(x!=y for x,y in zip(flat,cf)),accepted_transpositions=accepted,law='10000 proposed transpositions per body, uniform pairs of free sites, reject adjacent repeats and any E1W1equality-mask change; all18copypositions fixed (identity common relabelling).')
