"""W799 source and card rules. Run setup.py first."""
import ast
import json
from itertools import combinations, product
from random import Random
import types
from setup import W,M,TMP,OUT,ROOT

model=types.ModuleType('w780_model')
model.__file__=str(M)
exec(compile(M.read_text().replace(" / 'generated/work_W780'"," / 'generated/work_W799'").replace(
    " / 'results/work/W780'"," / 'results/work/W799'"),str(M),'exec'),vars(model))
assert model.TMP==TMP and model.OUT==OUT
L=model.L
D=model.D
EYE=(6,7,8,3,1)
CELLS=list(product(('EN','FI'),(50,100)))
ROLES=('ref','interrupted','uninterrupted','absent')
START=(0,8,0)
WIDTH=(51,43,43)
CUTS=(10,45,14)


def w780_function(file,name,**bindings):
    """Reuse a function verbatim without executing other jobs' top levels."""
    path=W/'W780'/file
    mod=ast.parse(path.read_text())
    mod.body=[v for v in mod.body if isinstance(v,ast.FunctionDef) and v.name==name]
    assert len(mod.body)==1
    exec(compile(mod,str(path),'exec'),bindings)
    return bindings[name]


extend=w780_function('moving.py','intervals')
geometry=w780_function('geometry.py','direct',intervals=extend,L=L,combinations=combinations,
                       OFFSETS=[(6,7,3),(6,8,1),(7,8,-2)])


def stream(*labels):
    return Random('799/'+'/'.join(map(str,labels)))


def save(name,data):
    (OUT/(name+'.json')).write_text(json.dumps(data,indent=1,ensure_ascii=False)+'\n')


# No atlas components. Pin the two first edit widths without altering the
# random draws used by W780's own excerpt sampler.
L.ATLAS_OLD=L.ATLAS
L.ATLAS=[]
model.plan.cache_clear()


class Fixed(Random):
    def randint(self,a,b):
        assert (a,b)==(1,4)
        return 4


def source(lang,*args):
    rng=Fixed('799/'+'/'.join(map(str,(*args,'source'))))
    tx,k,fails,redo=model.build(rng,lang,'five')
    assert k==(4,4,4)
    return tx,fails,redo


def placement(rng):
    panels=rng.sample(range(9),3)
    while L.LENS[panels[0]]<50+WIDTH[0]:
        panels=rng.sample(range(9),3)
    redraw=0
    while True:
        origins=[rng.randrange(50,L.LENS[p]-n+1)-s for p,n,s in zip(panels,WIDTH,START)]
        if len(set(origins))==3:
            return dict(zip(panels,origins)),redraw
        redraw+=1


def alignment(origins):
    p,q,r=sorted(origins)
    return p,q,r,origins[q]-origins[p],origins[r]-origins[p]


def change(tx,p,c,K,rng):
    x=rng.randrange(K-1)
    tx[p][c-1]=x+(x>=tx[p][c-1])


def insert(tx,origins,K,rng,role):
    if role=='absent':
        return
    p=next(iter(origins))
    template=tx[p][origins[p]-1:origins[p]+50]
    for q,s,n in zip(origins,START,WIDTH):
        i=origins[q]+s-1
        tx[q][i:i+n]=template[s:s+n]
    if role!='uninterrupted':
        for q,j in zip(origins,CUTS):
            change(tx,q,origins[q]+j,K,rng)


def practice(lang,act,role,index,section='main'):
    args=(section,lang,act,role,index)
    K=len(L.TEXT[lang][1])
    tx,fails,redo=source(lang,*args)
    origins,draws=placement(stream(*args,'place'))
    insert(tx,origins,K,stream(*args,'edit'),role)
    key=model.nc_key(K,stream(*args,'key'),act/100)
    return tx,origins,key,(fails,redo,draws)


def physical(tx,key,deck=D):
    # Move cards from old slots to new ones using the inverse of each row.
    # Track slots by initial card index, not cards by slot as in W767.
    perm=[]
    for fn in key['U']:
        m=fn(range(83))
        assert sorted(m)==list(range(83))
        perm.append([m.index(i) for i in range(83)])
    out=[]
    for message in tx:
        loc=list(range(83))
        row=[-1]
        for x in message:
            row.append(deck[loc.index(key['slots'][x])])
            loc=[perm[x][i] for i in loc]
        out.append(row)
    return out


def check_case(lang,act,role,index,tx,origins,key,ct,section='main'):
    args=(section,lang,act,role,index)
    original,_,_=source(lang,*args)
    assert L.shared_prefix([[None]+row for row in original])==L.SPRE
    assert [len(row)+1 for row in tx]==L.LENS
    for p,q,spans in [(0,1,[(25,4),(33,4)]),(6,8,[(21,4),(28,1),(32,3),(36,2),(41,1)])]:
        for start,n in spans:
            for j in (start-1,start+n-2):
                assert original[p][j]!=original[q][j]
        edited={i for c,n in spans for i in range(c-1,c-1+n)}
        for i in range(49 if p==0 else 42):
            if i not in edited:
                assert original[p][i]==original[q][i]
    assert original[0][49]!=original[1][49]
    assert len(set(origins.values()))==3
    first=next(iter(origins))
    for p in range(9):
        if p not in origins or role=='absent':
            assert tx[p]==original[p]
            continue
        i=list(origins).index(p)
        lo=origins[p]+START[i]
        end=lo+WIDTH[i]
        assert lo>=50 and end<=L.LENS[p]
        assert original[p][:lo-1]==tx[p][:lo-1] and original[p][end-1:]==tx[p][end-1:]
        diffs=[c-origins[p] for c in range(lo,end)
               if tx[p][c-1]!=original[first][origins[first]+c-origins[p]-1]]
        assert diffs==([] if role=='uninterrupted' else [CUTS[i]])
    k2=L.W7.make_key('NC'+str(act),len(L.TEXT[lang][1]),stream(*args,'key'))
    assert physical(tx,k2)==ct
    assert L.shared_prefix(ct)==L.SPRE
    assert all(x!=y for row in ct for x,y in zip(row[1:],row[2:]))
