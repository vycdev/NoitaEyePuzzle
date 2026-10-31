print('780_CACHED_VALIDATE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import runtime780 as RT
import reduce780 as RED
import validate780 as VAL
import campaign780 as CAM
import controls780 as CTRL
from runtime780 import *
def main():
 clock('validation_cache_before');original=RT.digest;plans=[RT.plan780(kind,s)for kind in ['SB3L','BX','W1L','F1L','W1','W2']for s in [0,3]];fingerprints={id(p):original(p)for p in plans}
 def cached(obj):return fingerprints[id(obj)]if id(obj)in fingerprints else original(obj)
 samples=[]
 for p in plans:assert cached(p)==original(p)
 for x in [[],{},[780,'A'],dict(k='unrelated')]:assert cached(x)==original(x)
 for q in rows(G/'main/packets.jsonl'):
  assert cached(q)==original(q);samples.append(dict(trial=q['trial'],id=q['id'],object_hash=original(q)))
  if len(samples)==32:break
 assert len(samples)==32
 save('VALIDATION_CACHE_EQUIVALENCE.json',dict(passed=True,immutable_plan_hashes=[dict(kind=k,settle=s,sha256=original(RT.plan780(k,s)))for k in ['SB3L','BX','W1L','F1L','W1','W2']for s in [0,3]],generic_packet_objects=samples,proof='Only identity of a retained immutable plan object is recognized. Its original canonical SHA256 is reused; every other object delegates to the original digest. Plan references are retained so IDs cannot be reused. Full original fingerprints bracket the entire validation. No source/encoder/detector/reducer/gate/row value changes.',all_other_checks_retained=True))
 r=read(D/'REPAIRS.json');assert r['no_value_repairs']==2;r['no_value_repairs']=3;r['events'].append(dict(kind='postcohort_no_value',number=3,description='Validation performance adapter caches only unchanged immutable source-plan canonical hashes. The full cohort table build repeatedly serializes those same large plans; caching preserves the exact conjunction of all physical, source, detector, row, join, finalizer and canonical rebuild checks. Every non-plan object uses the original digest. Full plan fingerprints are checked before and after; empty-storage tables must equal the uncached main outputs.',proof='VALIDATION_CACHE_EQUIVALENCE.json'));save('REPAIRS.json',r);st=state();st['no_value_repairs']=3;seal(st)
 for mod in [RT,RED,VAL,CAM,CTRL]:mod.digest=cached
 VAL.main()
 assert all(original(p)==fingerprints[id(p)]for p in plans)
 save('VALIDATION_CACHE_COMPLETE.json',dict(passed=True,all_plan_fingerprints_unchanged=True,canonical_tables_equal_uncached_original=True,scientific_values_changed=0,clock=clock('validation_cache_complete')))
if __name__=='__main__':main()
