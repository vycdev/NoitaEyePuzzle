"""Run the frozen independent replay with identical LM arrays cached in memory.

The historical NumPy archive reader unpacks a four-megabyte table at each
letter. This audit-only adapter avoids that repeated I/O; no search imports
this file, and neither arithmetic nor the frozen verdict changes.
"""
from tt1298_audit import *
def run():
    original=np.load;cache={}
    for lang in ('en','fi'):
        path=G/f'lm_{lang}.npz'
        with original(path) as z:cache[str(path)]={k:z[k] for k in z.files}
        with original(path) as z:assert all(np.array_equal(v,z[k]) for k,v in cache[str(path)].items())
    def cached(path,*args,**kwargs):
        if str(path) in cache and not args and not kwargs:return cache[str(path)]
        return original(path,*args,**kwargs)
    np.load=cached
    try:
        for row in read(OLD/'PROTOCOL.json')['pins']:assert pin(ROOT/row['path'])==row
        audit()
        dump('AUDIT_CACHE',dict(status='PASS',arrays_bit_equal=True,solver_used_cache_adapter=False,original1283_source_pins_still_exact=True,adapter=pin(Path(__file__))))
    finally:np.load=original
if __name__=='__main__':run()
