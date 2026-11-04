"""Task-owned 959 keep-c0 null law, with the unchanged published kernel."""
from fs1020_common import *
# Load only the side-effect-free definitions, with this task's storage roots.
namespace=globals()
source=(ROOT/'scripts/efrt959_nulls.py').read_text().split('def run():')[0]
source=source.replace('from efrt959_common import *','from fs1020_common import *').replace('from efrt959_frame import NAMES,LENGTHS,lcp','def lcp(a,b):\n    n=0\n    for x,y in zip(a,b):\n        if x!=y:break\n        n+=1\n    return n')
exec(compile(source,str(ROOT/'scripts/efrt959_nulls.py'),'exec'),namespace)

def build():
    target=G/'null_938_943.dylib'
    if not target.exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/m62_null_kernel.cpp'),str(ROOT/'scripts/m62_null_detect.cpp'),'-o',str(target)],check=True)
    return dict(binary_sha256=sha(target),kernel_sha256=sha(ROOT/'scripts/m62_null_kernel.cpp'),detector_sha256=sha(ROOT/'scripts/m62_null_detect.cpp'))

def keep0(parent,c0,seed):
    hits=independent_blocks(parent);mask,fixed=masks(parent,hits)
    full=[[v]+row for v,row in zip(c0,parent)];fullhits=independent_blocks(full)
    for h in fullhits:
        for b,s,e in [(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])]:
            for t in range(max(1,s-1),min(LENGTHS[b]+1,e+1)):fixed[OFF[b]+t-1]=1
    out=arr([0]*1027);perm=arr([0]*83);info=arr([0]*11)
    rc=library().null759(arr(sum(parent,[])),arr(mask),arr(fixed),arr(OFF),arr(LENGTHS),seed,out,perm,info)
    assert rc==0,('NULL_BUILD_BLOCKED',seed,rc)
    null=[list(out[o:o+n])for o,n in zip(OFF,LENGTHS)]
    cert=certificate(parent,null,list(perm),hits)
    fullnull=[[v]+row for v,row in zip(c0,null)]
    extra=dict(c0_preserved=[b[0]for b in fullnull]==c0,full_no_doubles=all(x!=y for row in fullnull for x,y in zip(row,row[1:])),extra_fixed_values=all(not f or sum(parent,[])[p]==sum(null,[])[p]for p,f in enumerate(fixed)),full_blocks_and_borders_literal=all(fullnull[b][max(0,s-1):min(len(fullnull[b]),e+1)]==full[b][max(0,s-1):min(len(full[b]),e+1)]for h in fullhits for b,s,e in [(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])]))
    cert.update(seed=seed,keep0=extra,full_framed_blocks=len(fullhits),combined_fixed_positions=sum(fixed),combined_fixed_sha256=digest(fixed))
    assert cert['label']=='NULL_CERTIFIED'and all(extra.values()),cert
    return null,cert
