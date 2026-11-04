import sys;sys.dont_write_bytecode=True
"""Use the frozen public 947/759 null law; independently check its certificate."""
from cl1035_common import *
GEN=G
from cl1035_sources import LENGTHS,SHAPE,lcp
import ctypes as C,collections,itertools
class Hit(C.Structure):
    _fields_=[(k,C.c_int) for k in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def arr(x):return (C.c_int*len(x))(*x)
def pattern(x):
    seen={};return [seen.setdefault(v,len(seen)) for v in x]
def null(parent,seed):
    binary=GEN/'null947.dylib'
    if not binary.exists():
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cl1035_null_kernel.cpp'),str(ROOT/'scripts/cl1035_null_detect.cpp'),'-o',str(binary)],check=True)
    lib=C.CDLL(str(binary));lib.discover881.argtypes=[C.c_void_p,C.c_void_p,C.c_int];lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
    hits=(Hit*4096)();flat=sum(parent,[]);nh=lib.discover881(arr(flat),hits,4096);assert 0<=nh<4096
    off=[sum(LENGTHS[:i]) for i in range(9)];mask=[0]*1027;fixed=[0]*1027
    for j,n in enumerate(SHAPE):fixed[off[j]:off[j]+n+1]=[1]*(n+1)
    spans=[]
    for hit in hits[:nh]:
        h={k:getattr(hit,k) for k in ['i','j','s','t','u','v','d','n','rich','literal']};spans.append(h)
        assert pattern(parent[h['i']][h['s']:h['t']])==pattern(parent[h['j']][h['u']:h['v']])
        for b,start in [(h['i'],h['s']),(h['j'],h['u'])]:
            mask[off[b]+start:off[b]+start+h['n']]=[1]*h['n']
            for pos in [start-1,start+h['n']]:
                if 0<=pos<LENGTHS[b]:fixed[off[b]+pos]=1
    out=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
    rc=lib.null759(arr(flat),arr(mask),arr(fixed),arr(off),arr(LENGTHS),seed,out,perm,info)
    assert rc==0,('NULL_BUILD_EXTERNAL_BLOCKER',rc)
    child=[list(out[o:o+n]) for o,n in zip(off,LENGTHS)];pf=list(perm);cf=sum(child,[])
    checks={'lengths':list(map(len,child))==LENGTHS,'labels':set(cf)==set(range(83)),
     'body_histograms':all(collections.Counter(p)==collections.Counter(q) for p,q in zip(parent,child)),
     'no_doubles':all(x!=y for row in child for x,y in zip(row,row[1:])),
     'forks':all(lcp(parent[i],parent[j])==lcp(child[i],child[j]) for i,j in itertools.combinations(range(9),2)),
     'fixed':all(not f or p==q for f,p,q in zip(fixed,flat,cf)),
     'permutation':sorted(pf)==list(range(83)),
     'protected_common_permutation':all(not m or q==pf[p] for m,p,q in zip(mask,flat,cf)),
     'detected_blocks':all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']]) and h['n']-len(set(child[h['i']][h['s']:h['t']]))==h['rich'] and sum(x==y for x,y in zip(child[h['i']][h['s']:h['t']],child[h['j']][h['u']:h['v']]))==h['literal'] for h in spans),
     'changed':sum(x!=y for x,y in zip(flat,cf))>=30}
    free=[p for p in range(1027) if not mask[p] and not fixed[p]]
    checks['changed_free']=sum(flat[p]!=cf[p] for p in free)>=max(1,len(free)//10)
    assert all(checks.values()),checks
    return child,{'status':'CERTIFIED','seed':seed,'checks':checks,'blocks':spans,'changed':sum(x!=y for x,y in zip(flat,cf)),'permutation':pf,'shared_kernel':pin(ROOT/'scripts/cl1035_null_kernel.cpp')}
