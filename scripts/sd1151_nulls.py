"""Unchanged1084strict block-null kernel in an owned read-only namespace."""
from sd1151_sourcesat import *
import ctypes

def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(row):
 seen={};return [seen.setdefault(a,len(seen)) for a in row]
def independent_detect(ct):
 measures(ct)
 import sd1151_models as md
 def arr(v):return (ctypes.c_int*len(v))(*v)
 records=(ctypes.c_int*(8192*10))();tables=(ctypes.c_int*(8192*83))();fn=md._METRICS.detect1065;fn.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int]
 nh=fn(arr(sum(ct,[])),arr(list(map(len,ct))),records,tables,8192);assert nh>=0
 return [dict(zip(['i','j','s','t','u','v','d','n','rich','literal'],list(records[10*i:10*i+10])),arrows=[[x,tables[83*i+x]] for x in range(83) if tables[83*i+x]>=0]) for i in range(nh)]
def strict_null(parent,seed):
 path=pinned_extra('scripts/m86_1084_nulls.py');ns=dict(globals());defs(path,{'make_null'},ns);return ns['make_null'](None,parent,seed,truth=None)
