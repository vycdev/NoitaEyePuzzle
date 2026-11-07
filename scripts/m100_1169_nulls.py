"""Owned adapter of unchanged1084 strict puzzle null; no truth conditioning."""
from m100_1169_common import *
from m100_1169_measure import independent_detect
import copy

def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(a):
    seen={};return [seen.setdefault(x,len(seen)) for x in a]
def strict_null(parent,seed):
    ns=dict(globals());defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns)
    return ns['make_null'](None,parent,seed,truth=None)
if __name__=='__main__':
    spec=read(sys.argv[1])
    try:
        ct,cert=strict_null(spec['parent'],spec['seed']);write(sys.argv[2],dict(status='PASS',ciphertext=ct,certificate=cert))
    except RuntimeError as e:write(sys.argv[2],dict(status='CAPPED',reason=str(e),scope='Frozen10000 strict-null attempts exhausted; no substitute law.'))
