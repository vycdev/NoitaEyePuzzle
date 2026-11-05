"""Task-local copy of the validated1054/959 structural null; no prior output writes."""
import sys;sys.dont_write_bytecode=True
from m82_1061_source import *
import ctypes as C
class Hit(C.Structure):
    _fields_=[(k,C.c_int) for k in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def arr(x):return (C.c_int*len(x))(*x)
def null(parent,seed):
    binary=G/'null947.dylib'
    if not binary.exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1030_null_kernel.cpp'),str(ROOT/'scripts/cl1030_null_detect.cpp'),'-o',str(binary)],check=True)
    lib=C.CDLL(str(binary));lib.discover881.argtypes=[C.c_void_p,C.c_void_p,C.c_int];lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
    hits=(Hit*4096)();flat=sum(parent,[]);nh=lib.discover881(arr(flat),hits,4096);assert 0<=nh<4096
    off=[sum(L[:i]) for i in range(9)];mask=[0]*1027;fixed=[0]*1027;shape=[24,24,24,5,9,5,20,20,20]
    for j,n in enumerate(shape):fixed[off[j]:off[j]+n+1]=[1]*(n+1)
    for j in [0,1]:fixed[off[j]:off[j]+49]=[1]*49
    spans=[]
    for hit in hits[:nh]:
        h={k:getattr(hit,k) for k in ['i','j','s','t','u','v','d','n','rich','literal']};spans.append(h)
        for b,start in [(h['i'],h['s']),(h['j'],h['u'])]:
            mask[off[b]+start:off[b]+start+h['n']]=[1]*h['n']
            for p in [start-1,start+h['n']]:
                if 0<=p<L[b]:fixed[off[b]+p]=1
    # Declared18 copied pairs also protected even if the detector's richness filter omits them.
    for i,s,j,t,n in COPIES:
        if pattern(parent[i][s:s+n])==pattern(parent[j][t:t+n]):
            for b,p in [(i,s),(j,t)]:
                mask[off[b]+p:off[b]+p+n]=[1]*n
                for q in [p-1,p+n]:
                    if 0<=q<L[b]:fixed[off[b]+q]=1
    out=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
    rc=lib.null759(arr(flat),arr(mask),arr(fixed),arr(off),arr(L),seed,out,perm,info)
    assert rc==0,('NULL_CONSTRUCTION_CAP',rc)
    child=[list(out[o:o+n]) for o,n in zip(off,L)];pf=list(perm);cf=sum(child,[])
    free=[p for p in range(1027) if not mask[p] and not fixed[p]]
    checks=dict(lengths=list(map(len,child))==L,labels=set(cf)==set(flat),histograms=all(collections.Counter(a)==collections.Counter(b) for a,b in zip(parent,child)),no_doubles=all(a!=b for row in child for a,b in zip(row,row[1:])),forks=all(lcp(parent[i],parent[j])==lcp(child[i],child[j]) for i,j in itertools.combinations(range(9),2)),mask49=[a==b for a,b in zip(child[0][:49],child[1][:49])]==[a==b for a,b in zip(parent[0][:49],parent[1][:49])],fixed=all(not f or p==q for f,p,q in zip(fixed,flat,cf)),permutation=sorted(pf)==list(range(83)),common_permutation=all(not m or q==pf[p] for m,p,q in zip(mask,flat,cf)),blocks=all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']]) for h in spans),changed=sum(a!=b for a,b in zip(flat,cf))>=30,changed_free=sum(flat[p]!=cf[p] for p in free)>=max(1,len(free)//10))
    assert all(checks.values()),checks
    return child,dict(seed=seed,checks=checks,detected_blocks=len(spans),changed=sum(a!=b for a,b in zip(flat,cf)),free_positions=len(free),law='1030/947/759 plus fixed first49 cells of bodies0,1 and declared full-span copies; feasibility-conditioned, no mixing claim')
