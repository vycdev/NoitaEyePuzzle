"""Two exact puzzle alphabets: independently keyed affine/projective phases.

The public body charts and copied-span alignment are inherited scaffolding.
Neither model is a TC action nor a contact rotor. Sources are A27 characters.
"""
from m98_1158_common import *
import numpy as np
from functools import lru_cache
DESIGNS={'AFFINE17':dict(period=17,projective=False),'PROJECTIVE13':dict(period=13,projective=True)}
B=tuple(pow(a+1,5,83) for a in range(27))
assert len(set(B))==27
defs(ROOT/'scripts/m97_1149_models.py',{'chart'},globals())
def phase(name,b,t):return (t if t<49 else t-ALIGN[b])%DESIGNS[name]['period']
def fvalue(p,x,n=83):return x if p<0 else pow((x-p)%n,-1,n)
def transform(key,x,n=83):
    p,u,v=key;return (u*fvalue(p,x,n)+v)%n
def encode(name,key,pt):
    return [[(lambda z:z if t<49 else chart(b)[z])(transform(key[phase(name,b,t)],B[a])) for t,a in enumerate(row)] for b,row in enumerate(pt)]
def independent_encode(name,key,pt):
    out=[];P=DESIGNS[name]['period']
    for b,row in enumerate(pt):
        cy=[]
        for t,a in enumerate(row):
            j=(t%P if t<49 else (t-ALIGN[b])%P);pole,slope,shift=key[j];x=pow(a+1,5,83)
            if pole>=0:x=pow(x-pole+83,81,83)
            y=(slope*x+shift)%83
            if t>=49:y=chart(b)[y]
            cy.append(y)
        out.append(cy)
    return out
def key_draw(name,seed):
    r=random.Random(seed);poles=[-1]+([x for x in range(83) if x not in B] if DESIGNS[name]['projective'] else [])
    return [[r.choice(poles),r.randrange(1,83),r.randrange(83)] for _ in range(DESIGNS[name]['period'])]
def key_count(name):return (83*82*(57 if DESIGNS[name]['projective'] else 1))**DESIGNS[name]['period']
def build_catalog(name,n=83,bank=B):
    projective=DESIGNS[name]['projective'];poles=[-1]+([x for x in range(n) if x not in bank] if projective else [])
    kk=np.array(list(itertools.product(poles,range(1,n),range(n))),dtype=np.int16);K=len(kk)
    inv=np.full((K,n),255,dtype=np.uint8)
    for a,x in enumerate(bank):
        fx=np.array([fvalue(p,x,n) for p in poles],dtype=np.int16)
        vv=(np.repeat(fx,(n-1)*n)*kk[:,1]+kk[:,2])%n
        inv[np.arange(K),vv]=a
    masks=[int.from_bytes(np.packbits(inv[:,g]!=255,bitorder='little').tobytes(),'little') for g in range(n)]
    return kk,inv,masks
@lru_cache(None)
def catalog(name):
    prefix=G/f'catalog_{name}'
    if not prefix.with_suffix('.keys.npy').exists():
        kk,iv,masks=build_catalog(name)
        np.save(prefix.with_suffix('.keys.npy'),kk);np.save(prefix.with_suffix('.inverse.npy'),iv)
        write(prefix.with_suffix('.masks.json'),[str(v) for v in masks])
    return np.load(prefix.with_suffix('.keys.npy'),mmap_mode='r'),np.load(prefix.with_suffix('.inverse.npy'),mmap_mode='r'),[int(v) for v in read(prefix.with_suffix('.masks.json'))]
def consume(name,ct,crib=None,all_domains=False):
    tick=time.monotonic();keys,iv,masks=catalog(name);P=DESIGNS[name]['period'];full=(1<<len(keys))-1;dom=[full]*P;count=0;trace=[]
    for b,row in enumerate(ct):
        inverse={y:x for x,y in enumerate(chart(b))}
        for t,g in enumerate(row):
            count+=1;z=g if t<49 else inverse[g];p=phase(name,b,t);allow=masks[z]
            if crib is not None and b<len(crib) and t<len(crib[b]) and crib[b][t] is not None:
                a=crib[b][t];allow=int.from_bytes(np.packbits(iv[:,z]==a,bitorder='little').tobytes(),'little')
            dom[p]&=allow
            if not dom[p]:return dict(status='UNSAT',complete=True,first_death=count,empty_phase=p,seconds=time.monotonic()-tick)
    ids=[(d&-d).bit_length()-1 for d in dom];key=[list(map(int,keys[j])) for j in ids];pt=[]
    for b,row in enumerate(ct):
        inverse={y:x for x,y in enumerate(chart(b))}
        pt.append([int(iv[ids[phase(name,b,t)],g if t<49 else inverse[g]]) for t,g in enumerate(row)])
    assert encode(name,key,pt)==ct==independent_encode(name,key,pt)
    out=dict(status='SAT',complete=True,first_death=None,key=key,plaintext=pt,key_count=math.prod(d.bit_count() for d in dom),phase_counts=[d.bit_count() for d in dom],seconds=time.monotonic()-tick,selection='Lexicographically first (pole,slope,shift) independently in every nonempty phase; no score or answer input.')
    if all_domains:out['domains']=[str(d) for d in dom]
    return out
def random_packet(seed,conditioned):
    r=random.Random(seed)
    if not conditioned:return [[r.randrange(83) for _ in range(n)] for n in L]
    cc,neq=union_geometry(copies=[]);neighbors=collections.defaultdict(set)
    for a,b in neq:neighbors[a].add(b);neighbors[b].add(a)
    for row in cc:
        for a,b in zip(row,row[1:]):
            assert a!=b;neighbors[a].add(b);neighbors[b].add(a)
    values={}
    for row in cc:
        for a in row:
            if a not in values:
                banned={values[q] for q in neighbors[a] if q in values};values[a]=r.choice([v for v in range(83) if v not in banned])
    return [[values[a] for a in row] for row in cc]
if __name__=='__main__':
    for name in DESIGNS:
        kk,iv,masks=catalog(name);print(name,len(kk),iv.shape,flush=True)
