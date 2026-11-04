"""Unchanged930 wrapper of904/759; owned binary location only."""
import sys;sys.dont_write_bytecode=True
from sc1034_common import *
from sc1034_common import flatten,split,validate_framing
import numpy as np
def array(x):return np.ascontiguousarray(x,dtype=np.int32)
import ctypes as C
def ptr(a):return a.ctypes.data

class Hit(C.Structure):
    _fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]

def pattern(body):
    seen={}
    return [seen.setdefault(x,len(seen)) for x in body]

def discover(cipher):
    flat=array(flatten(cipher));lib=C.CDLL(str(G/'null1034.dylib'))
    lib.discover881.argtypes=[C.c_void_p,C.POINTER(Hit),C.c_int]
    cap=128
    while True:
        hs=(Hit*cap)();count=lib.discover881(ptr(flat),hs,cap)
        if count>=0:return list(hs[:count])
        cap=max(cap*2,-count)
        assert cap<100000,'detector capacity guard'

def null904(parent,seed,extra_pairs=()):
    """Byte-equivalent904 wrapper and copied native kernel; no imported runtime904."""
    import numpy as np
    flat=array(flatten(parent));hits=discover(parent);mask=[0]*1027;fixed=[0]*1027
    for b,o in enumerate(OPEN):
        for t in range(o+1):fixed[OFF[b]+t]=1
    for h in hits:
        for b,t in [(h.i,h.s-1),(h.i,h.t),(h.j,h.u-1),(h.j,h.v)]:
            if 0<=t<L[b]:fixed[OFF[b]+t]=1
        for t in range(h.n):mask[OFF[h.i]+h.s+t]=mask[OFF[h.j]+h.u+t]=1
    # Synthetic-only exact planted copies augment the protected mask. They are
    # never supplied to the decoder; the unchanged759 kernel handles the mask.
    for b,s,c,t,n in extra_pairs:
        assert pattern(parent[b][s:s+n])==pattern(parent[c][t:t+n])
        for body,start in [(b,s),(c,t)]:
            for k in range(n):mask[OFF[body]+start+k]=1
            for k in [start-1,start+n]:
                if 0<=k<L[body]:fixed[OFF[body]+k]=1
    # Freeze both forked bodies: preserve the complete E1/W1 equality mask.
    for b in[0,1]:
        for t in range(L[b]):fixed[OFF[b]+t]=1
    ma=array(mask);fi=array(fixed);starts=array(OFF);lengths=array(L)
    out=np.empty(1027,np.int32);perm=np.empty(83,np.int32);info=np.empty(11,np.int32)
    lib=C.CDLL(str(G/'null1034.dylib'));lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
    rc=lib.null759(ptr(flat),ptr(ma),ptr(fi),ptr(starts),ptr(lengths),seed,ptr(out),ptr(perm),ptr(info))
    if rc:return None,dict(label='NULL_BUILD_BLOCKED',seed=seed,kernel_return=rc)
    null=split(out.tolist());validate_framing(parent);validate_framing(null)
    assert null[0]==parent[0] and null[1]==parent[1]
    assert [a==b for a,b in zip(*null[:2])]==[a==b for a,b in zip(*parent[:2])]
    permutation=perm.tolist();assert sorted(permutation)==list(range(83))
    assert all(not fixed[p] or out[p]==flat[p] for p in range(1027))
    assert all(not mask[p] or out[p]==permutation[int(flat[p])] for p in range(1027))
    rows=[]
    for b in range(9):
        a=parent[b];c=null[b]
        assert collections.Counter(a)==collections.Counter(c)
        assert a[:OPEN[b]+1]==c[:OPEN[b]+1]
        assert all(x!=y for x,y in zip(c,c[1:]))
        rows.append(dict(body=b,length=len(c),histogram_preserved=True,fixed_opening_and_fork=True,
            no_doubles=True,changed=sum(x!=y for x,y in zip(a,c))))
    witnesses=[]
    for h in hits:
        left=null[h.i][h.s:h.t];right=null[h.j][h.u:h.v]
        assert pattern(left)==pattern(right) and len(left)==h.n
        assert h.n-len(set(left))==h.rich and sum(a==b for a,b in zip(left,right))==h.literal
        witnesses.append(dict(body_pair=[h.i,h.j],starts=[h.s,h.u],length=h.n,
            repeat_strength=h.rich,literal=h.literal,nonzero_offset=h.d!=0))
    if not any(r['changed'] for r in rows):return None,dict(label='NULL_BUILD_BLOCKED',seed=seed,reason='Identity null; no new seed or modified kernel substituted.')
    assert all(pattern(null[b][s:s+n])==pattern(null[c][t:t+n]) for b,s,c,t,n in extra_pairs)
    return null,dict(label='NULL_CERTIFIED',seed=seed,kernel='Unchanged904/759',rows=rows,
        all_detected_parent_isomorphs_and_borders_protected=True,witnesses=witnesses,
        protected_spans=len(hits),permutation=permutation,info=info.tolist(),
        null_sha256=digest(null),parent_sha256=digest(parent),additional_planted_copy_pairs=len(extra_pairs),additional_pairs_preserved=True,complete_E1_W1_mask_preserved=True,E1_W1_bodies_fixed=True)

# Parent-only detector results are immutable across deterministic null seeds.
# Reuse them; each null still executes the unchanged kernel with its frozen seed.
_uncached_discover1034=discover
_parent_hit_cache1034={}
def discover(parent):
    key=digest(parent)
    if key not in _parent_hit_cache1034:_parent_hit_cache1034[key]=_uncached_discover1034(parent)
    return _parent_hit_cache1034[key]
