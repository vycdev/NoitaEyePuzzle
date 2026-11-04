"""Unchanged981/904/759 null law, independent owned ctypes wrapper.

This intentionally reuses the frozen null kernel, not the puzzle decoder.
"""
from clrt992_common import *
import collections
import ctypes as C
import numpy as np

L=[98,102,117,101,136,123,118,119,113]
OPEN=[24,24,24,5,9,5,20,20,20]
OFF=list(itertools.accumulate([0]+L))[:-1]
LIB=S981/'null981.dylib'

class Hit(C.Structure):
    _fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]

def array(x):return np.ascontiguousarray(x,dtype=np.int32)
def ptr(x):return x.ctypes.data
def pattern(x):
    seen={}
    return [seen.setdefault(v,len(seen)) for v in x]

def framed(c):
    assert list(map(len,c))==L
    assert all(0<=x<83 for b in c for x in b)
    assert all(x!=y for b in c for x,y in zip(b,b[1:]))
    groups=[(range(9),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)]
    for b in range(9):
        for k in range(b):
            f=max(n for members,n in groups if b in members and k in members)
            assert c[b][:f]==c[k][:f] and c[b][f]!=c[k][f]

def null904(parent,seed):
    framed(parent);flat=array(sum(parent,[]));lib=C.CDLL(str(LIB))
    lib.discover881.argtypes=[C.c_void_p,C.POINTER(Hit),C.c_int]
    capacity=128
    while True:
        hs=(Hit*capacity)();count=lib.discover881(ptr(flat),hs,capacity)
        if count>=0:break
        capacity=max(capacity*2,-count)
        assert capacity<100000
    hits=list(hs[:count]);mask=[0]*1027;fixed=[0]*1027
    for b,o in enumerate(OPEN):
        for t in range(o+1):fixed[OFF[b]+t]=1
    for h in hits:
        for b,t in [(h.i,h.s-1),(h.i,h.t),(h.j,h.u-1),(h.j,h.v)]:
            if 0<=t<L[b]:fixed[OFF[b]+t]=1
        for t in range(h.n):mask[OFF[h.i]+h.s+t]=mask[OFF[h.j]+h.u+t]=1
    ma=array(mask);fi=array(fixed);starts=array(OFF);lengths=array(L)
    out=np.empty(1027,np.int32);perm=np.empty(83,np.int32);info=np.empty(11,np.int32)
    lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
    rc=lib.null759(ptr(flat),ptr(ma),ptr(fi),ptr(starts),ptr(lengths),seed,ptr(out),ptr(perm),ptr(info))
    assert rc==0, f'NULL_BUILD_BLOCKED kernel{rc}'
    null=[out[o:o+n].tolist() for o,n in zip(OFF,L)];framed(null)
    permutation=perm.tolist();assert sorted(permutation)==list(range(83))
    assert all(not fixed[p] or out[p]==flat[p] for p in range(1027))
    assert all(not mask[p] or out[p]==permutation[int(flat[p])] for p in range(1027))
    rows=[]
    for b in range(9):
        assert collections.Counter(parent[b])==collections.Counter(null[b])
        assert parent[b][:OPEN[b]+1]==null[b][:OPEN[b]+1]
        rows.append(dict(body=b,changed=sum(x!=y for x,y in zip(parent[b],null[b])),histogram_preserved=True,no_doubles=True,fixed_opening_and_fork=True))
    assert any(x['changed'] for x in rows),'NULL_BUILD_BLOCKED identity'
    witnesses=[]
    for h in hits:
        left=null[h.i][h.s:h.t];right=null[h.j][h.u:h.v]
        assert pattern(left)==pattern(right) and len(left)==h.n
        assert h.n-len(set(left))==h.rich and sum(a==b for a,b in zip(left,right))==h.literal
        witnesses.append(dict(body_pair=[h.i,h.j],starts=[h.s,h.u],length=h.n,repeat_strength=h.rich,literal=h.literal,nonzero_offset=h.d!=0))
    certificate=dict(label='NULL_CERTIFIED',seed=seed,kernel='Unchanged981/904/759',kernel_sha256=sha(LIB),rows=rows,witnesses=witnesses,
                     protected_spans=len(hits),all_detected_parent_isomorphs_and_borders_protected=True,permutation=permutation,info=info.tolist(),additional_planted_copy_pairs=0)
    return null,certificate
