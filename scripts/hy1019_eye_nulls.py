import sys;sys.dont_write_bytecode=True
"""Independent null certificates: literal histograms, prefix forks and block laws.

The detector uses exhaustive start/end extension, not the production sliding
window. The generator uses the requested historical C++ kernels, with owned
library paths and independently constructed masks. No search engine is imported.
"""
from hy1019_common import *
NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=L
def lcp(a,b):
 return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
import collections,ctypes as C,itertools,copy
OFF=[sum(LENGTHS[:i])for i in range(9)]
OPEN=[24,24,24,5,9,5,20,20,20]
FAMILIES={
 '942':('a30_speed942_null759.cpp','a30_speed942_detect759.cpp'),
 '947':('a27_eye947_null759.cpp','a27_eye947_detect759.cpp'),
 '938_943':('m62_null_kernel.cpp','m62_null_detect.cpp'),
 '956':('cwg956_basenull_kernel.cpp','cwg956_basenull_detect.cpp')}
def pattern(b):
    seen={};return [seen.setdefault(x,len(seen))for x in b]
def equivalent(a,b):return pattern(a)==pattern(b)
def independent_blocks(parent):
    cuts=[0]+[max(lcp(parent[i],parent[j])for i in range(j))for j in range(1,9)]
    hits=[]
    for i,j in itertools.combinations(range(9),2):
        a,b=parent[i],parent[j]
        for d in range(24-len(a),len(b)-23):
            lo=max(cuts[i],cuts[j]-d);hi=min(len(a),len(b)-d)
            for s in range(lo,hi-23):
                f={};back={};end=s
                while end<hi:
                    x,y=a[end],b[end+d]
                    if (x in f and f[x]!=y)or(y in back and back[y]!=x):break
                    f[x]=y;back[y]=x;end+=1
                if end-s<24:continue
                if s>lo and equivalent(a[s-1:end],b[s-1+d:end+d]):continue
                n=end-s;rich=n-len(f);literal=sum(x==y for x,y in zip(a[s:end],b[s+d:end+d]))
                if rich>=3 and 4*literal<=n:
                    hits.append(dict(i=i,j=j,s=s,t=end,u=s+d,v=end+d,d=d,n=n,rich=rich,literal=literal))
    return sorted(hits,key=lambda h:(h['i'],h['j'],h['s'],h['u'],h['t']))
def masks(parent,hits,extra_pairs=()):
    mask=[0]*1027;fixed=[0]*1027
    for b,n in enumerate(OPEN):fixed[OFF[b]:OFF[b]+n+1]=[1]*(n+1)
    spans=[(h['i'],h['s'],h['j'],h['u'],h['n'])for h in hits]+list(extra_pairs)
    for b,s,c,t,n in spans:
        assert equivalent(parent[b][s:s+n],parent[c][t:t+n])
        for k,start in [(b,s),(c,t)]:
            mask[OFF[k]+start:OFF[k]+start+n]=[1]*n
            for x in [start-1,start+n]:
                if 0<=x<LENGTHS[k]:fixed[OFF[k]+x]=1
    return mask,fixed
def certificate(parent,null,permutation,hits=None,extra_pairs=()):
    hits=independent_blocks(parent)if hits is None else hits
    mask,fixed=masks(parent,hits,extra_pairs);a=sum(parent,[]);b=sum(null,[])
    changed=sum(x!=y for x,y in zip(a,b));free=[p for p in range(1027)if not mask[p]and not fixed[p]]
    changed_free=sum(a[p]!=b[p]for p in free)
    checks=dict(lengths=list(map(len,null))==LENGTHS,labels=set(b)==set(range(83)),
      no_doubles=all(x!=y for row in null for x,y in zip(row,row[1:])),
      body_histograms=all(collections.Counter(x)==collections.Counter(y)for x,y in zip(parent,null)),
      fixed_values=all(not z or a[p]==b[p]for p,z in enumerate(fixed)),
      opening_forks=all(lcp(parent[i],parent[j])==lcp(null[i],null[j])for i,j in itertools.combinations(range(9),2)),
      permutation=sorted(permutation)==list(range(83)),
      protected_common_permutation=all(not z or b[p]==permutation[a[p]]for p,z in enumerate(mask)),
      blocks=all(equivalent(null[h['i']][h['s']:h['t']],null[h['j']][h['u']:h['v']])and
          h['n']-len(set(null[h['i']][h['s']:h['t']]))==h['rich']and
          sum(x==y for x,y in zip(null[h['i']][h['s']:h['t']],null[h['j']][h['u']:h['v']]))==h['literal']for h in hits),
      extra_pairs=all(equivalent(null[i][s:s+n],null[j][t:t+n])for i,s,j,t,n in extra_pairs),
      nontrivial_change=changed>=30 and changed_free>=max(1,len(free)//10))
    return dict(label='NULL_CERTIFIED'if all(checks.values())else'NULL_BUILDER_FAULT',checks=checks,
      changed_positions=changed,free_positions=len(free),changed_free=changed_free,
      nonpreserved_change_fraction=changed_free/max(1,len(free)),mask_positions=sum(mask),fixed_positions=sum(fixed),
      mask_sha256=digest(mask),fixed_sha256=digest(fixed),blocks=hits,protected_spans=len(hits),
      parent_sha256=digest(parent),null_sha256=digest(null),permutation=permutation)
class Hit(C.Structure):
    _fields_=[(k,C.c_int)for k in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def arr(x):return(C.c_int*len(x))(*x)
def library(family='938_943'):
    lib=C.CDLL(str(PG/('null_'+family+'.dylib')))
    lib.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
    lib.discover881.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
    return lib
def native_blocks(parent,family):
    hs=(Hit*4096)();n=library(family).discover881(arr(sum(parent,[])),hs,4096);assert 0<=n<4096
    return [{k:getattr(hs[i],k)for k in ['i','j','s','t','u','v','d','n','rich','literal']}for i in range(n)]
def generate(parent,seed,family='938_943',hits=None,extra_pairs=()):
    hits=independent_blocks(parent)if hits is None else hits
    mask,fixed=masks(parent,hits,extra_pairs);out=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
    rc=library(family).null759(arr(sum(parent,[])),arr(mask),arr(fixed),arr(OFF),arr(LENGTHS),seed,out,perm,info)
    assert rc==0,('NULL_BUILD_BLOCKED',family,seed,rc)
    null=[list(out[o:o+n])for o,n in zip(OFF,LENGTHS)]
    cert=certificate(parent,null,list(perm),hits,extra_pairs);cert.update(seed=seed,info=list(info),family=family)
    return null,cert
def run():
    clock('stage2_before');t=time.monotonic()
    for family,files in FAMILIES.items():
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib']+[str(ROOT/'scripts'/s)for s in files]+['-o',str(PG/('null_'+family+'.dylib'))],check=True)
    parent=read(G/'EYE_INPUT.json')['ciphertext'];hits=independent_blocks(parent)
    rows=[];packets=[]
    for family in FAMILIES:
        assert native_blocks(parent,family)==hits,('DETECTOR_MISMATCH',family)
        for i in range(16):
            null,cert=generate(parent,959900000+i,family,hits);rows.append(cert);packets.append(null)
    mutants=[]
    for name in ['identity','opening_broken','double_created']:
        if name=='identity':null=copy.deepcopy(parent);p=list(range(83))
        else:
            null=copy.deepcopy(packets[0]);p=rows[0]['permutation']
            if name=='opening_broken':null[0][0]=(null[0][0]+1)%83
            else:null[4][-1]=null[4][-2]
        c=certificate(parent,null,p,hits)
        mutants.append(dict(mutant=name,caught=c['label']=='NULL_BUILDER_FAULT',failed_checks=[k for k,v in c['checks'].items()if not v]))
    label='NULLS_SOUND'if all(z['label']=='NULL_CERTIFIED'for z in rows)and all(z['caught']for z in mutants)else'NULL_BUILDER_FAULT'
    write(R/'NULL_FRESH.json',dict(label=label,law='per-body histograms; fixed opening+fork+detected-block borders; single common permutation on detector spans; no doubles; >=30 total changes and >=10% unprotected sites changed; feasibility-conditioned, no mixing guarantee',independent_detector='exhaustive starts, greedy bijective extension, maximality by explicit left-extension test; min length24, repeat strength>=3, literal fraction<=1/4, opening cuts',independent_blocks=hits,rows=rows,mutants=mutants,mutants_caught=sum(z['caught']for z in mutants)))
    write(G/'FRESH_NULL_PACKETS.json',packets)
    charge('stage2_build_and_64_fresh_nulls',time.monotonic()-t);clock('stage2_fresh_checkpoint',label=label)
    print(label,len(rows),'fresh; mutants',sum(z['caught']for z in mutants),'/3; blocks',len(hits))
if __name__=='__main__':run()
