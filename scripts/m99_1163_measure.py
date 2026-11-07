"""Frozen independent and legacy isomorph detectors, no Eye import."""
from m99_1163_common import *
import ctypes, numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','getmaps','commutation'},globals())
def build():
    for src,dst in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:
        subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/dst)],check=True)
def structural(ct):
    c=collections.Counter(sum(ct,[]));N=sum(map(len,ct))
    return dict(lengths=list(map(len,ct))==L,forks=sum(next((t for t,(a,b) in enumerate(zip(ct[i],ct[j])) if a!=b),min(len(ct[i]),len(ct[j])))==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(c),pearson=83/N*sum(v*v for v in c.values())-N,max_count=max(c.values()))
def measures(ct):
    hits=independent_detect(ct);assert hits==frozen_detect(ct)
    nc=commutation(hits);deltas=sorted(set(h['d'] for h in hits if h['d']))
    confined=all((h['i']<3 and h['j']<3) or (h['i']>=3 and h['j']>=3) for h in hits)
    found=sum(any(h['i']==i and h['j']==j and h['d']==u-s and min(h['t'],s+n)-max(h['s'],s)>=24 for h in hits) for i,s,j,u,n in COPIES)
    return structural(ct)|dict(detected=len(hits),non_identity=sum(any(a!=b for a,b in h['arrows']) for h in hits),noncommuting=nc['noncommuting'],defined_comparisons=nc['defined'],offsets=deltas,offset_count=len(deltas),offset_spread=max(deltas)-min(deltas) if deltas else 0,opening_subtree_confinement=confined,copies_found=found),hits
def contract(m):
    return dict(lengths=m['lengths'],forks=m['forks']==36,mask49=m['mask49'],all83=m['labels']==83,no_doubles=m['doubles']==0,flat=m['pearson']<=180 and m['max_count']<=35,labelling_invariant=m['detected']>=18 and m['non_identity']>=18 and m['noncommuting']>=119,copies=m['copies_found']>=12)
def score(m):return min(m['detected']/18,m['noncommuting']/119,m['offset_count']/2,1 if m['opening_subtree_confinement'] else 0)
def copy_pass(m):return m['detected']>=9 and m['noncommuting']>=60 and m['offset_count']>=2 and m['opening_subtree_confinement']
if __name__=='__main__':build()
