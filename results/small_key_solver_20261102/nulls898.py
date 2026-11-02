"""Synthetic NONE plans and unchanged759 output-null kernel, local paths."""
from runtime898 import *
import collections
N=C.CDLL(str(G/'source759.dylib'))
N.sample759.argtypes=[C.c_int,C.c_int,P,P,P,P,C.c_int,P,C.c_int,P,C.c_uint64,P]
N.null759.argtypes=[P]*5+[C.c_uint64]+[P]*3
class Hit(C.Structure):_fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
D=C.CDLL(str(G/'detect759.dylib'));D.discover881.argtypes=[P,C.POINTER(Hit),C.c_int]
PLANPATH=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/k0_redteam_dose_20261102/generated/plans/NONE_0.json')
PLAN=json.loads(PLANPATH.read_text())
# NONE_0 has the deterministic shared-opening geometry and no late anchors.
assert not PLAN['sites'] and not PLAN['clauses'] and PLAN['anatomy']['variant']=='NONE'
def none(A,seed):
    p=PLAN;ids=arr(p['ids']);ne=arr(p['neq']);cl=arr(p['clauses']);vals=np.empty(len(p['groups']),np.int32);starts=arr(OFF);lengths=arr(LENGTHS);lp=model(A)
    rc=N.sample759(A,len(vals),ptr(ids),ptr(starts),ptr(lengths),ptr(ne),len(ne),ptr(cl),len(p['clauses']),ptr(lp),seed,ptr(vals));assert rc==0,('NONE_SOURCE',rc)
    pt=split(vals[ids].tolist());rng=random.Random(seed+1);k=key(rng,A);cipher=encode(pt,**k)
    return {'kind':'NONE','seed':seed,'key':k,'ciphertext':cipher,'plaintext':pt,'source':'881 NONE_0 geometry, unchanged759 32-sweep Gibbs with this task training-book model','plan_hash':digest(p)}
def output759(plant,seed):
    cipher=plant['ciphertext'];flat=arr(sum(cipher,[]));mask=[0]*1027;fixed=[0]*1027
    # Published opening lengths inherited from896, including the fork output.
    openings=[24,24,24,5,9,5,20,20,20]
    for b,o in enumerate(openings):
        for t in range(o+1):fixed[OFF[b]+t]=1
    cap=128
    while True:
        hs=(Hit*cap)();n=D.discover881(ptr(flat),hs,cap)
        if n>=0:break
        cap=max(cap*2,-n)
    for h in hs[:n]:
        for b,t in [(h.i,h.s-1),(h.i,h.t),(h.j,h.u-1),(h.j,h.v)]:
            if 0<=t<LENGTHS[b]:fixed[OFF[b]+t]=1
        for j in range(h.n):mask[OFF[h.i]+h.s+j]=mask[OFF[h.j]+h.u+j]=1
    ma=arr(mask);fi=arr(fixed);starts=arr(OFF);lengths=arr(LENGTHS);out=np.empty(1027,np.int32);perm=np.empty(83,np.int32);info=np.empty(11,np.int32)
    rc=N.null759(ptr(flat),ptr(ma),ptr(fi),ptr(starts),ptr(lengths),seed,ptr(out),ptr(perm),ptr(info));assert rc==0,('759',rc)
    S=split(out.tolist())
    for b,(x,y) in enumerate(zip(cipher,S)):
        assert collections.Counter(x)==collections.Counter(y)
        assert x[:openings[b]+1]==y[:openings[b]+1]
        assert all(a!=b for a,b in zip(y,y[1:]))
    return {'kind':'759','seed':seed,'key':plant['key'],'ciphertext':S,'parent_hash':digest(cipher),'null_receipt':{'hits':n,'info':info.tolist(),'mask_count':sum(mask),'fixed_count':sum(fixed),'permutation':perm.tolist()},'mask':mask,'fixed':fixed,'parent':cipher}
def uniform(A,seed):
    rng=random.Random(seed);out=[]
    for n in LENGTHS:
        body=[rng.randrange(83)]
        for _ in range(1,n):
            c=rng.randrange(82);body.append(c+(c>=body[-1]))
        out.append(body)
    return {'kind':'UNIFORM','seed':seed,'key':key(rng,A),'ciphertext':out}

def nullcase(kind,A,seed):
    if kind=='NONE':return none(A,seed)
    if kind=='759':return output759(drawplant(A,seed+17),seed)
    return uniform(A,seed)
