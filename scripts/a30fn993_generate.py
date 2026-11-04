"""Fresh menu-hidden puzzle plants, adapted from984's source equality map."""
from a30fn993_common import *
from a30fn993_models import CATALOG,encode
from a30fn993_physical import replay
from a30fn993_menu import crib

PAIRS=[(b,s,bs[j],ss[j],34)for bs,ss in GROUPS for i,(b,s)in enumerate(zip(bs,ss))for j in range(i+1,len(bs))]
def make(model,book,entry,rung,seed):
    parent=list(range(1027))
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(x,y):parent[root(y)]=root(x)
    for b,c,n in TREE:
        for j in range(n):join(OFF[b]+j,OFF[c]+j)
    for b,s,c,t,n in PAIRS:
        for j in range(n):join(OFF[b]+s+j,OFF[c]+t+j)
    ids=[root(x)for x in range(1027)];values={};origins={};edges=set()
    for b,c,n in TREE:
        x,y=ids[OFF[b]+n],ids[OFF[c]+n];assert x!=y;edges.add(tuple(sorted((x,y))))
    for b,row in enumerate(crib(entry,rung)):
        for j,a in enumerate(row):
            x=ids[OFF[b]+j];assert x not in values or values[x]==a,('menu copy conflict',b,j)
            values[x]=a;origins[x]=dict(kind='menu',body=b,position=j)
    for x,y in edges:
        if x in values and y in values:assert values[x]!=values[y],'menu fork conflict'
    text=(G/'books'/f'A30_{book}.txt').read_text();rng=random.Random(seed);windows=[]
    for b in range(9):
        off=rng.randrange(len(text)-L[b]);windows.append(off)
        for j in range(L[b]):
            x=ids[OFF[b]+j]
            if x in values:continue
            forbidden={values[y if x==z else z]for z,y in edges if x in(z,y)and(y if x==z else z)in values}
            pos=off+j
            while ABC.index(text[pos%len(text)])in forbidden:pos+=1
            values[x]=ABC.index(text[pos%len(text)]);origins[x]=dict(kind='book',offset=pos%len(text))
    pt=[[values[ids[OFF[b]+j]]for j in range(L[b])]for b in range(9)];validate_framing(pt)
    assert len(PAIRS)==18 and all(pt[b][s:s+n]==pt[c][t:t+n]for b,s,c,t,n in PAIRS)
    spec=next(x for x in CATALOG if x['id']==model);keyrng=random.Random(seed+1000)
    w=[keyrng.choice(d)for d in spec['domains']];q=list(range(83));keyrng.shuffle(q)
    ct=encode(model,w,q,pt);validate_framing(ct);assert all(x!=y for body in ct for x,y in zip(body,body[1:]))
    replay(model,w,q,pt,ct)
    return dict(model=model,book=book,seed=seed,entry=entry['id'],text=pt,w=w,q=q,pairs=PAIRS,ids=ids,origins=origins,windows=windows,passages=18,forks=36),ct
