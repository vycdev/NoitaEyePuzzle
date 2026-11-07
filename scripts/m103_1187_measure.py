"""COPYCORE1169: unchanged core certifier, uncapped raw square failures."""
from m103_1187_common import *
import ctypes, numpy as np

defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','getmaps','commutation'},globals())
defs(ROOT/'scripts/cc1071_rule.py',{'trim','incompatible','certify'},globals())
def build():
    for src,dst in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:
        subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/dst)],check=True)
def measures(ct):
    hits=independent_detect(ct);assert hits==frozen_detect(ct)
    hits=[h|dict(original_id=j) for j,h in enumerate(hits)]
    cores=certify(ct,hits,read(ROOT/'results/copy_cores_1071_20261105/CERTRULE1071.json')['selected']['rule'])
    square=commutation(cores['cores']);full=commutation(hits)
    positions={(h['i'],h['j'],s,s+h['d']) for h in cores['cores'] for s in range(h['s'],h['t'])}
    c=collections.Counter(sum(ct,[]));N=sum(map(len,ct))
    found=sum(any(h['i']==i and h['j']==j and h['d']==u-s and min(h['t'],s+n)-max(h['s'],s)>=24 for h in hits) for i,s,j,u,n in COPIES)
    ms=dict(lengths=list(map(len,ct))==L,forks=sum(next((t for t,(a,b) in enumerate(zip(ct[i],ct[j])) if a!=b),min(len(ct[i]),len(ct[j])))==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(c),pearson=83/N*sum(v*v for v in c.values())-N,max_count=max(c.values()),detected=len(hits),cores=len(cores['cores']),certified_positions=len(positions),S_core=square['noncommuting'],S_core_defined=square['defined'],S_full=full['noncommuting'],copies_found=found,offsets=sorted({h['d'] for h in cores['cores']}))
    return ms,dict(hits=hits,certification=cores)
def contract(m):
    return dict(lengths=m['lengths'],forks=m['forks']==36,mask49=m['mask49'],all83=m['labels']==83,no_doubles=m['doubles']==0,flat=m['pearson']<=180 and m['max_count']<=35,labelling_invariant=True,copies=m['copies_found']>=12,core_copy=m['S_core']>0)
def score(m):return m['S_core']
def copy_pass(m):return score(m)>0
if __name__=='__main__':build()
