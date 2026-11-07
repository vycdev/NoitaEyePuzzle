"""Nonlinear finite puzzle alphabets, independent phase keys, fixed named bank.

These are quadratic-coset switches and degree-five Dickson permutations, not
the affine/projective families reserved to the other lanes. No free naming.
"""
from m99_1163_common import *
import numpy as np
from functools import lru_cache
B=tuple(pow(a+1,5,83) for a in range(27))
DESIGNS={'COSET17':17,'DICKSON19':19}
defs(ROOT/'scripts/m97_1149_models.py',{'chart'},globals())
def phase(name,b,t):return (t if t<49 else t-ALIGN[b])%DESIGNS[name]
def value(name,key,x,n=83):
    if name=='COSET17':
        u,v,w=key;return ((u if pow(x,(n-1)//2,n) in (0,1) else v)*x+w)%n
    a,w=key
    return (pow(x,5,n)-5*a*pow(x,3,n)+5*a*a*x+w)%n
def key_options(name,n=83):
    if name=='COSET17':return [(u,v,w) for u in range(1,n) for v in range(1,n) if u!=v and pow(u,(n-1)//2,n)==pow(v,(n-1)//2,n) for w in range(n)]
    return [(a,w) for a in range(1,n) for w in range(n)]
def key_draw(name,seed):
    r=random.Random(seed)
    if name=='COSET17':
        pairs=[(u,v) for u in range(1,83) for v in range(1,83) if u!=v and pow(u,41,83)==pow(v,41,83)]
        return [[*r.choice(pairs),r.randrange(83)] for _ in range(DESIGNS[name])]
    return [[r.randrange(1,83),r.randrange(83)] for _ in range(DESIGNS[name])]
def key_count(name):return (272240 if name=='COSET17' else 6806)**DESIGNS[name]
def encode(name,key,pt,commuting=False):
    out=[]
    for b,row in enumerate(pt):
        cy=[]
        for t,a in enumerate(row):
            raw=value(name,key[phase(name,b,t)],B[a])
            g=raw if t<49 else (raw+7*b)%83 if commuting else chart(b)[raw]
            cy.append(g)
        out.append(cy)
    return out
def independent_encode(name,key,pt):
    out=[]
    for b,row in enumerate(pt):
        cy=[]
        for t,a in enumerate(row):
            j=(t if t<49 else t-ALIGN[b])%DESIGNS[name];x=pow(a+1,5,83)
            if name=='COSET17':
                u,v,w=key[j];residues={pow(z,2,83) for z in range(83)};g=((u if x in residues else v)*x+w)%83
            else:
                a0,w=key[j];d0,d1=2,x
                for _ in range(2,6):d0,d1=d1,(x*d1-a0*d0)%83
                g=(d1+w)%83
            if t>=49:g=chart(b)[g]
            cy.append(g)
        out.append(cy)
    return out
@lru_cache(None)
def catalog(name):
    prefix=G/f'catalog_{name}'
    if not prefix.with_suffix('.keys.npy').exists():
        kk=np.array(key_options(name),dtype=np.int16);K=len(kk);iv=np.full((K,83),255,dtype=np.uint8);xx=np.array(B,dtype=np.int64)
        if name=='COSET17':
            slopes=np.where(np.array([pow(int(x),41,83) for x in xx])==1,kk[:,0,None],kk[:,1,None]);values=(slopes*xx+kk[:,2,None])%83
        else:
            aa=kk[:,0,None];values=(xx**5-5*aa*xx**3+5*aa*aa*xx+kk[:,1,None])%83
        assert np.all(np.diff(np.sort(values,axis=1),axis=1)!=0)
        # Complete finite catalogue census; duplicate all-text bank maps forbidden.
        assert len(np.unique(values.astype(np.uint8),axis=0))==K
        for a in range(27):iv[np.arange(K),values[:,a]]=a
        np.save(prefix.with_suffix('.keys.npy'),kk);np.save(prefix.with_suffix('.inverse.npy'),iv)
        write(prefix.with_suffix('.masks.json'),[str(int.from_bytes(np.packbits(iv[:,g]!=255,bitorder='little').tobytes(),'little')) for g in range(83)])
    return np.load(prefix.with_suffix('.keys.npy'),mmap_mode='r'),np.load(prefix.with_suffix('.inverse.npy'),mmap_mode='r'),[int(x) for x in read(prefix.with_suffix('.masks.json'))]
def consume(name,ct,crib=None,supplied=None,all_domains=False):
    tick=time.monotonic();kk,iv,masks=catalog(name);P=DESIGNS[name];full=(1<<len(kk))-1;dom=[full]*P;count=0
    if supplied is not None:
        lookup={tuple(map(int,k)):i for i,k in enumerate(kk)};dom=[1<<lookup[tuple(k)] for k in supplied]
    for b,row in enumerate(ct):
        inv={g:x for x,g in enumerate(chart(b))}
        for t,g in enumerate(row):
            count+=1;z=g if t<49 else inv[g];j=phase(name,b,t);allow=masks[z]
            if crib is not None and t<len(crib[b]) and crib[b][t] is not None:
                allow=int.from_bytes(np.packbits(iv[:,z]==crib[b][t],bitorder='little').tobytes(),'little')
            dom[j]&=allow
            if not dom[j]:return dict(status='UNSAT',first_death=count,empty_phase=j,complete=True,seconds=time.monotonic()-tick)
    ids=[(d&-d).bit_length()-1 for d in dom];key=[list(map(int,kk[j])) for j in ids]
    pt=[]
    for b,row in enumerate(ct):
        inv={g:x for x,g in enumerate(chart(b))};pt.append([int(iv[ids[phase(name,b,t)],g if t<49 else inv[g]]) for t,g in enumerate(row)])
    assert encode(name,key,pt)==ct==independent_encode(name,key,pt)
    out=dict(status='SAT',first_death=None,complete=True,key=key,plaintext=pt,phase_counts=[d.bit_count() for d in dom],key_count=math.prod(d.bit_count() for d in dom),seconds=time.monotonic()-tick,selection='First lexicographic surviving tuple independently by phase; no language scorer or source hints')
    if all_domains:out['domains']=[str(d) for d in dom]
    return out
def random_packet(seed,conditioned):
    r=random.Random(seed)
    if not conditioned:return [[r.randrange(83) for _ in range(n)] for n in L]
    cc,neq=union_geometry(copies=[]);nb=collections.defaultdict(set)
    for x,y in neq:nb[x].add(y);nb[y].add(x)
    for row in cc:
        for x,y in zip(row,row[1:]):nb[x].add(y);nb[y].add(x)
    vals={}
    for row in cc:
        for x in row:
            if x not in vals:
                banned={vals[y] for y in nb[x] if y in vals};vals[x]=r.choice([g for g in range(83) if g not in banned])
    return [[vals[x] for x in row] for row in cc]
if __name__=='__main__':
    spec=read(sys.argv[1]);out=consume(**spec);write(sys.argv[2],out)
