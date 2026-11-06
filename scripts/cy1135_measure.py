"""Unchanged1054labelling-invariant detector/transport thresholds."""
from cy1135_engine import *
import ctypes
# Extract only pure functions; all native artifacts go to our generated/area.
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/ct1085_measure.py',{'measures'},globals())
def build_detectors():
 for src,name in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/name)],check=True)
def structural(ct):
 counts=collections.Counter(sum(ct,[]));N=sum(map(len,ct))
 return dict(lengths=list(map(len,ct))==L,forks=sum(lcp(ct[i],ct[j])==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(counts),pearson=sum((counts[g]-N/83)**2/(N/83) for g in range(83)),max_count=max(counts.values()))
def invariant_checks(m):
 return dict(lengths=m['lengths'],forks=m['forks']==36,mask49=m['mask49'],copies=m['copies_found']>=12,non_identity=m['non_identity']>=18,detected=m['detected']>=18,merged=m['merged']>=12,closures=m['closures']>=7,noncommuting=m['noncommuting']>=119,all83=m['labels']==83,no_doubles=m['doubles']==0,flat=m['pearson']<=180 and m['max_count']<=35)

# Geometry determines closure counts; names and arrow values do not enter.
# Cache exactly the same immutable geometry, preserving the original function.
from functools import lru_cache
_uncached_closure=closure
@lru_cache(maxsize=256)
def _geometry_closure(key):
 return _uncached_closure([dict(zip(['i','j','s','t','u','v','d'],row)) for row in key])
def closure(hits):
 return _geometry_closure(tuple(tuple(h[k] for k in ['i','j','s','t','u','v','d']) for h in hits))

_METRICS=None
_python_measures=measures
def build_fast_metrics():
 global _METRICS
 subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/cy1135_metrics.cpp'),'-o',str(G/'metrics.dylib')],check=True)
 _METRICS=ctypes.CDLL(str(G/'metrics.dylib'));_METRICS.cy_metrics.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_void_p]
def measures(ct,copies=None):
 if _METRICS is None:return _python_measures(ct,copies)
 cp_=COPIES if copies is None else copies;out=(ctypes.c_int*(8+len(cp_)))();rc=_METRICS.cy_metrics(arr(sum(ct,[])),arr(list(map(len,ct))),arr(sum(map(list,cp_),[])),len(cp_),out);assert rc==0
 keys=['detected','non_identity','merged','closures','raw_closures','noncommuting','defined_comparisons','copies_found'];ms=structural(ct)|dict(zip(keys,map(int,out[:8])));ms['per_copy_found']=list(map(bool,out[8:]));return ms,None
