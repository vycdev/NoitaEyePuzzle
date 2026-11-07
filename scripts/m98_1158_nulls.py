"""Unchanged1084strict null kernel in an owned namespace; no truth conditioning."""
from m98_1158_sourcesat import *
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(a):
    seen={};return [seen.setdefault(x,len(seen)) for x in a]
def independent_detect(ct):
    lib=ctypes.CDLL(str(G/'metrics.dylib'));fn=lib.detect1065;fn.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int]
    def arr(x):return (ctypes.c_int*len(x))(*x)
    records=(ctypes.c_int*(8192*10))();tables=(ctypes.c_int*(8192*83))();nh=fn(arr(sum(ct,[])),arr(L),records,tables,8192);assert nh>=0
    return [dict(zip(['i','j','s','t','u','v','d','n','rich','literal'],list(records[10*i:10*i+10])),arrows=[[x,tables[83*i+x]] for x in range(83) if tables[83*i+x]>=0]) for i in range(nh)]
def strict_null(parent,seed):
    ns=dict(globals());defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
    return ns['make_null'](None,parent,seed,truth=None)
if __name__=='__main__':
    spec=read(sys.argv[1]);out=Path(sys.argv[2])
    try:
        ct,cert=strict_null(spec['parent'],spec['seed']);write(out,dict(status='PASS',ciphertext=ct,certificate=cert))
    except RuntimeError as e:write(out,dict(status='CAPPED',reason=str(e),scope='Frozen10000attempt constructor exhausted; no alternate null substituted.'))
