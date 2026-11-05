"""Task-owned adapter of the pinned1030/947/759 isomorph-preserving null."""
from na1058_common import *
import ctypes as C
class Hit(C.Structure):
    _fields_=[(k,C.c_int) for k in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def arr(x):return (C.c_int*len(x))(*x)
def null(parent,hits,seed):
    lib=C.CDLL(str(G/'null.dylib'))
    lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
    off=[sum(L[:i]) for i in range(9)];flat=sum(parent,[]);mask=[0]*1027;fixed=[0]*1027
    for j,n in enumerate([24,24,24,5,9,5,20,20,20]):fixed[off[j]:off[j]+n+1]=[1]*(n+1)
    for j in [0,1]:fixed[off[j]:off[j]+49]=[1]*49
    for h in hits:
        for b,start in [(h['i'],h['s']),(h['j'],h['u'])]:
            mask[off[b]+start:off[b]+start+h['n']]=[1]*h['n']
            for p in [start-1,start+h['n']]:
                if 0<=p<L[b]:fixed[off[b]+p]=1
    out=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
    rc=lib.null759(arr(flat),arr(mask),arr(fixed),arr(off),arr(L),seed,out,perm,info)
    assert rc==0,('NULL_BUILD_CAP',rc)
    child=[list(out[o:o+n]) for o,n in zip(off,L)];cf=sum(child,[]);pf=list(perm)
    free=[i for i in range(1027) if not mask[i] and not fixed[i]]
    lcp=lambda a,b:next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
    checks=dict(lengths=list(map(len,child))==L,histograms=all(collections.Counter(a)==collections.Counter(b) for a,b in zip(parent,child)),
        labels=set(cf)==set(flat),no_doubles=all(a!=b for row in child for a,b in zip(row,row[1:])),
        openings=all(lcp(parent[i],parent[j])==lcp(child[i],child[j]) for i,j in itertools.combinations(range(9),2)),
        first49=all(parent[j][:49]==child[j][:49] for j in [0,1]),
        fixed=all(not z or a==b for z,a,b in zip(fixed,flat,cf)),permutation=sorted(pf)==list(range(83)),
        common_permutation=all(not z or b==pf[a] for z,a,b in zip(mask,flat,cf)),
        changed=sum(a!=b for a,b in zip(flat,cf))>=30,
        changed_free=sum(flat[i]!=cf[i] for i in free)>=max(1,len(free)//10))
    assert all(checks.values()),checks
    transformed=[]
    for h in hits:
        f={}
        for a,b in zip(child[h['i']][h['s']:h['t']],child[h['j']][h['u']:h['v']]):
            assert a not in f or f[a]==b;f[a]=b
        assert len(set(f.values()))==len(f)
        assert f=={pf[int(a)]:pf[int(b)] for a,b in h['arrows']}
        transformed.append(dict(h,arrows=sorted(f.items())))
    return child,transformed,dict(seed=seed,checks=checks,permutation=pf,protected_spans=len(hits),
        changed=sum(a!=b for a,b in zip(flat,cf)),free_positions=len(free),info=list(info),
        law='Unchanged759 kernel, core751 spans, all first49 fixed, no synthetic copy coordinates. Feasibility-conditioned; no mixing or exchangeability claim.')
