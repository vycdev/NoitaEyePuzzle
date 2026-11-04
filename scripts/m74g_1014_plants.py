"""Synthetic menu-conditioned Noita puzzle plants; no Eye access."""
from m74g_1014_common import *
from m74g_1014_models import encode,catalog
from m74g_1014_physical import replay
PAIRS=[(b,s,bs[j],ss[j],34)for bs,ss in GROUPS for i,(b,s)in enumerate(zip(bs,ss))for j in range(i+1,len(bs))]

def keyed(pt,A,seed,model='M61_A4'):
    validate_framing(pt);assert len(PAIRS)==18
    assert all(pt[b][s:s+n]==pt[c][t:t+n]for b,s,c,t,n in PAIRS)
    rng=random.Random(seed);spec=next(x for x in catalog(A)if x['id']==model)
    w=[rng.choice(d)for d in spec['domains']];q=list(range(83));rng.shuffle(q)
    ct=encode(model,w,q,pt,A);validate_framing(ct)
    assert all(a!=b for body in ct for a,b in zip(body,body[1:]))
    replay(model,w,q,pt,ct,A)
    return dict(text=pt,w=w,q=q,A=A,model=model,seed=seed,framing_pairs=18),ct

def menu_plant(entry,source,A,seed,model='M61_A4'):
    parent=list(range(1027))
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(x,y):parent[root(y)]=root(x)
    for b,c,n in TREE:
        for j in range(n):join(OFF[b]+j,OFF[c]+j)
    for b,s,c,t,n in PAIRS:
        for j in range(n):join(OFF[b]+s+j,OFF[c]+t+j)
    ids=[root(x)for x in range(1027)];values={};edges=set()
    for b,c,n in TREE:edges.add(tuple(sorted((ids[OFF[b]+n],ids[OFF[c]+n]))))
    for b,row in enumerate(entry['prefixes']):
        for j,c in enumerate(row):
            x=ids[OFF[b]+j];a=ALPH[A].index(c)
            assert x not in values or values[x]==a
            values[x]=a
    for x,y in edges:
        if x in values and y in values:assert values[x]!=values[y]
    rng=random.Random(seed)
    for b in range(9):
        off=rng.randrange(len(source)-L[b])
        for j in range(L[b]):
            x=ids[OFF[b]+j]
            if x in values:continue
            forbidden={values[y if x==z else z]for z,y in edges if x in(z,y)and(y if x==z else z)in values}
            p=off+j
            while ALPH[A].index(source[p%len(source)])in forbidden:p+=1
            values[x]=ALPH[A].index(source[p%len(source)])
    pt=[[values[ids[OFF[b]+j]]for j in range(L[b])]for b in range(9)]
    ans,ct=keyed(pt,A,seed+10000,model);ans.update(entry=entry['id'],source_seed=seed,source_sha256=hashlib.sha256(source.encode()).hexdigest())
    return ans,ct
