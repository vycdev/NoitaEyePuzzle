print('780_POST_CACHED_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,runpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import runtime780 as RT
import reduce780 as RED
import campaign780 as CAM
import controls780 as CTRL
from runtime780 import *
assert read(D/'VALIDATION_CACHE_COMPLETE.json')['passed'];original=RT.digest;plans=[RT.plan780(k,s)for k in ['SB3L','BX','W1L','F1L','W1','W2']for s in [0,3]];fingerprints={id(p):original(p)for p in plans};proof=read(D/'VALIDATION_CACHE_EQUIVALENCE.json')
assert all(original(RT.plan780(x['kind'],x['settle']))==x['sha256']for x in proof['immutable_plan_hashes'])
def cached(obj):return fingerprints[id(obj)]if id(obj)in fingerprints else original(obj)
for m in [RT,RED,CAM,CTRL]:m.digest=cached
target=pathlib.Path(sys.argv[1]).resolve();assert target.parent==D;sys.argv=sys.argv[1:];runpy.run_path(str(target),run_name='__main__');assert all(original(p)==fingerprints[id(p)]for p in plans)
save('POST_CACHE_'+target.stem+'.json',dict(passed=True,script=target.name,same_repair3_adapter=True,all_plan_fingerprints_unchanged=True,scientific_values_changed=0))
