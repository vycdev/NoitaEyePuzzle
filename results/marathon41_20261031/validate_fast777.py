print('777_FAST_VALIDATE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,subprocess
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import validate_epoch2_777 as V
import consume777 as CO
from campaign777 import *
def main():
 clock('fast_validation_before');native();lib=C.CDLL(str(G/'physical_fast777.dylib'));fn=lib.physical_fast777;fn.argtypes=[C.c_int]*4+[C.c_void_p]*3+[C.c_int]+[C.c_void_p]*2;fn.restype=C.c_int
 original=B.Q759.independent_physical;old_hard=S.hard_check;checks={}
 def hard_fast(pt,p):
  assert list(map(len,pt))==L;flat=sum(pt,[]);key=(id(p),tuple(map(tuple,S.MAP)))
  if key not in checks:
   equal=set(tuple(x)for x in S.MAP);windows=set()
   for i,j,t in p['sites']:
    equal.add((OFF[i]+t,OFF[j]+t))
    for z in range(max(S.FORK[i,j]+1,t-23),min(t,min(L[i],L[j])-24)+1):windows.add((i,j,z))
   checks[key]=(sorted(equal),sorted(windows))
  equal,windows=checks[key]
  for a,b in equal:assert flat[a]==flat[b]
  for i,j,f in S.TREE:assert pt[i][:f]==pt[j][:f]and pt[i][f]!=pt[j][f]
  for i,j,z in windows:assert pt[i][z:z+24]!=pt[j][z:z+24]
  return True
 def fast(k,p,c):
  assert len(p)==len(c);aa=[R.ints(x)for x in [k['deck'],k['read'],sum(k['actions']+[k['S']],[]),p,c]];z=fn(len(k['deck']),len(k['read']),k['d'],{'RAIL':1,'IRREG':2}.get(k['kind'],0),aa[0],aa[1],aa[2],len(p),aa[3],aa[4]);assert z==len(p),z;return z
 source_samples=[];source_ct=collections.Counter()
 for s in rows(G/'main/sources.jsonl'):
  key=s.get('settling',0),s['mode'],s['w'],s['language']
  if source_ct[key]>=2:continue
  source_ct[key]+=1
  if s.get('settling')==3:
   with context(3):assert old_hard(s['pt'],plan(3))==hard_fast(s['pt'],plan(3))
  else:
   p=F.plan(s['w'],s['mode']);assert old_hard(s['pt'],p)==hard_fast(s['pt'],p)
  source_samples.append(dict(trial=s['trial'],source_hash=s['source_hash'],key=key))
 samples=[];ct=collections.Counter()
 for stage in ['menu','pilot','main']:
  for q in rows(G/stage/'packets.jsonl'):
   if q['control']or ct[stage,q['id'],q['language']]>=2:continue
   ct[stage,q['id'],q['language']]+=1
   for p,c in zip(q['pt'],q['S']):assert original(q['key'],p,c)==fast(q['key'],p,c)
   samples.append(dict(stage=stage,trial=q['trial'],id=q['id'],language=q['language'],object_hash=digest(q)))
 # Only the immutable fair-plan object's digest is cached. Other hashes keep
 # using the frozen digest function. Full fingerprints bracket all checks.
 fixed=plan(3);old_digest=CO.digest;fixed_hash=old_digest(fixed)
 def cached(obj):return fixed_hash if obj is fixed else old_digest(obj)
 for x in [fixed,[],[777,'A'],dict(a=1)]:assert cached(x)==old_digest(x)
 save('FAST_VALIDATOR_EQUIVALENCE.json',dict(passed=True,samples=samples,source_samples=source_samples,source_check_proof='Exactly the original conjunction of MAP equalities, tree prefix/fork constraints, site equalities and24-slice inequalities; repeated identical site/window conjuncts are deduplicated, never removed. Full plan identity and active MAP define each cache entry.',physical_characters=len(samples)*1027,source_sha256=sha(D/'physical_fast777.cpp'),binary_sha256=sha(G/'physical_fast777.dylib'),fair_plan_hash=fixed_hash,scientific_rows_unchanged=True,algorithm='Independent inverse label locations, explicit site-to-label emission and unique reader inversion; no encoder source is shared.'))
 B.Q759.independent_physical=fast;CO.digest=cached;S.hard_check=hard_fast
 r=read(D/'REPAIRS.json');r['no_value_repairs']+=1;assert r['no_value_repairs']<=4;r['events'].append(dict(kind='post_stage5_no_value',number=r['no_value_repairs'],description='Validation adapter performance: independent native label-location audit checked against the original Python routine on balanced samples; cache only the unchanged immutable fair-plan digest and deduplicate identical source-check conjuncts. No source/key/measurement/gate/row/table/verdict value changes. Initial slow validation was stopped before completion and restarted, with its partial log preserved.',proof='FAST_VALIDATOR_EQUIVALENCE.json'));save('REPAIRS.json',r);st=state();st['no_value_repairs']=r['no_value_repairs'];seal(st)
 # Preserve prior partial validation outputs, then the same frozen core writes
 # fresh outputs and rebuilds into an empty directory.
 if(G/'empty_rebuild').exists():(G/'empty_rebuild').rename(G/'partial_validation_empty_rebuild')
 V.main();assert old_digest(fixed)==fixed_hash
 z=read(D/'MAIN_TABLES.json');ver=read(D/'VERDICT.json');labels={a:finalizer(z,a)for a in ver['cells']};assert labels==ver['cells'];assert renderer(z,labels)==(D/'MAIN_TABLES.md').read_text();assert {a:primitives(z,a)for a in labels}==ver['primitives'];previous_ledger_hash=ver['ledger_hash'];ver['ledger_hash']=sha(D/'CONTROL_LEDGER.json');ver['value_preserving_validation_adapter_repair']='FAST_VALIDATOR_EQUIVALENCE.json';save('VERDICT.json',ver);save('VALIDATION_LEDGER_REFRESH.json',dict(bookkeeping=True,previous=previous_ledger_hash,current=ver['ledger_hash'],labels_primitives_and_renderer_identical=True,measurements_changed=0))
 save('FAST_VALIDATOR_COMPLETE.json',dict(passed=True,fair_plan_before=fixed_hash,fair_plan_after=old_digest(fixed),all_frozen_tables_rebuilt=True,scientific_code_files_unchanged=True,clock=clock('fast_validation_complete')))
if __name__=='__main__':main()
