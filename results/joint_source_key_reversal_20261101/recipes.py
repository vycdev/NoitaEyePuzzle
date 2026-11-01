"""Literal synthetic domain. No probability outcomes are computed on import."""
from itertools import permutations,product
from fractions import Fraction as F

def words(alphabet,n): return product(range(alphabet),repeat=n)
def kernels(): return [[[F(1,2)]*2]*2,[[F(3,4),F(1,4)],[F(1,4),F(3,4)]],[[F(0),F(1)],[F(1),F(0)]]]
def obs(n,timing='pre'):
    return [dict(id='parity',timing=timing,alphabet=2,reader=[x%2 for x in range(n)]),
            dict(id='site0',timing='pre',alphabet=2,reader=[int(x==0) for x in range(n)])]
def key(U,n,nu=None,T=None,rho=None,readers=None):
    return dict(U=[list(p) for p in U],nu=nu or [F(1,2)]*2,T=T or kernels()[0],
                rho=rho or [F(1,n)]*n,readers=readers)
def model(mid,keys,observers,weights=None,theta=None,kbar=None,policy='persistent'):
    n=len(keys[0]['rho']); nk=len(keys)
    return dict(id=mid,n=n,keys=keys,weights=weights or [F(1,nk)]*nk,
                observers=observers,theta=theta or list(range(n)),kbar=kbar or list(range(nk)),
                star=[1,0],maxn=3,policy=policy,complete=True)
def core():
    for n in (3,4):
        ds=[p for p in permutations(range(n)) if all(p[x]!=x for x in range(n))]
        for i,p in enumerate(ds):
            for j,q in enumerate(ds):
                if any(p[x]==q[x] for x in range(n)): continue
                for t,T in enumerate(kernels()):
                    yield model(f'N{n}-D{i}-{j}-T{t}',[key([p,q],n,T=T)],obs(n))
def boundaries():
    plus=lambda n:[(x+1)%n for x in range(n)]
    minus=lambda n:[(x-1)%n for x in range(n)]
    c=[0,0,1,0,1,1]; nu=[F(3,4),F(1,4)]; iid=[nu,nu]
    oo=obs(6,'boundary'); oo[0]['reader']=c
    yield model('R1-biased',[key([plus(6),minus(6)],6,nu=nu,T=iid)],oo)
    zz=obs(6,'boundary'); zz[0]['reader']=[0]*6; zz[1]['reader']=[0]*6
    yield model('R2-hidden-biased',[key([plus(6),minus(6)],6,nu=nu,T=iid)],zz)
    yield model('R3-reset',[key([plus(3),minus(3)],3,rho=[F(1),F(0),F(0)])],obs(3,'boundary'))
    vv=list(reversed(nu))
    yield model('R4-source-key',[key([plus(6),minus(6)],6,nu=nu,T=iid),
                                key([minus(6),plus(6)],6,nu=vv,T=[vv,vv])],oo)
    yield model('R5-odd',[key([plus(6),plus(6)],6)],oo,theta=[(-x)%6 for x in range(6)])
    ee=[[0,1,2],[2,0,0],[1,2,0]]
    eo=[dict(id='edge',timing='edge',alphabet=3,reader=ee),dict(id='edge2',timing='edge',alphabet=3,reader=ee)]
    yield model('R6-edge',[key([plus(3),minus(3)],3)],eo)
    refl=[c[(-x)%6] for x in range(6)]
    # Each key is drawn ONCE. Its reader is unchanged through the whole message.
    yield model('R7-persistent',[key([plus(6),plus(6)],6,readers=[c,oo[1]['reader']]),
                                key([minus(6),minus(6)],6,readers=[refl,oo[1]['reader']])],oo)
    decks=list(permutations(range(3))); Q=(1,0,2); ts=[(0,2,1),(2,1,0)]
    U=[[decks.index(tuple(D[Q[t[x]]] for x in range(3))) for D in decks] for t in ts]
    do=[dict(id='top0',timing='boundary',alphabet=2,reader=[int(D[0]==0) for D in decks]),
        dict(id='top-parity',timing='pre',alphabet=2,reader=[D[0]%2 for D in decks])]
    yield model('R8-shared-shuffle',[key(U,6,T=kernels()[1])],do)

FAULTS=('inverse','source_factor','reset','timing','resample','zero','probability','report','suppress','cap')
FILES=('SEMANTIC.json','PATHS.jsonl','LAWS.jsonl','ZEROS.jsonl','DECISIONS.json','REPORT.md')
