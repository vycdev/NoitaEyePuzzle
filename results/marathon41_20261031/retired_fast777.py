print('777_RETIRED_FAST_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import validate_epoch2_777 as V
import consume777 as CO
from campaign777 import *
def main():
 clock('retired_separate_audit_before');native();proof=read(D/'FAST_VALIDATOR_EQUIVALENCE.json');assert proof['passed']and proof['binary_sha256']==sha(G/'physical_fast777.dylib');lib=C.CDLL(str(G/'physical_fast777.dylib'));fn=lib.physical_fast777;fn.argtypes=[C.c_int]*4+[C.c_void_p]*3+[C.c_int]+[C.c_void_p]*2;fn.restype=C.c_int
 def fast(k,p,c):
  assert len(p)==len(c);aa=[R.ints(x)for x in [k['deck'],k['read'],sum(k['actions']+[k['S']],[]),p,c]];z=fn(len(k['deck']),len(k['read']),k['d'],{'RAIL':1,'IRREG':2}.get(k['kind'],0),aa[0],aa[1],aa[2],len(p),aa[3],aa[4]);assert z==len(p),z;return z
 B.Q759.independent_physical=fast;fixed=plan(3);old=CO.digest;h=old(fixed);CO.digest=lambda obj:h if obj is fixed else old(obj);result={}
 for epoch,stage in itertools.product(['retired_epoch1','retired_epoch2'],['pilot','main']):
  folder=G/epoch/stage;rr=list(rows(folder/'rows.jsonl'));by={(r['trial'],r['id']):r for r in rr};expected=dict(collections.Counter(r['id']for r in rr));validate(rr,expected,stage);seen=set();current={};chars=orig=nulls=0
  for q in rows(folder/'packets.jsonl'):
   key=q['trial'],q['id'];assert key in by and key not in seen;seen.add(key);assert q['packet_hash']==by[key]['packet_hash']
   if not q['control']:
    for p,c in zip(q['pt'],q['S']):chars+=fast(q['key'],p,c)
    orig+=1;current[q['id']]=q
   else:
    parent=current[q['id'].removesuffix('_NULL')];z=B.null_packet(parent);z.update(settling=parent['settling'],back=parent['back'])
    if parent['id']in BUILT:z['fair_plan_hash']=parent['fair_plan_hash']
    assert digest(z)==digest(q);nulls+=1
   if len(seen)%2048==0:clock('retired_separate_audit_progress',epoch=epoch,dataset=stage,rows=len(seen))
  assert seen==set(by);result[epoch+'/'+stage]=dict(originals=orig,nulls=nulls,characters=chars,counts=expected,decision_credit=0,independent_emission_and_unique_decoding=True,redundant_original_encoder_not_repeated=True)
 assert old(fixed)==h;save('RETIRED_PARALLEL_PHYSICAL.json',dict(passed=True,groups=result,decision_credit=0,implementation='physical_fast777.cpp, independently emits ciphertext and inverts each reader; validated against original Python on48 balanced packets',clock=clock('retired_separate_audit_complete')));save('SUPPLEMENTARY_PARALLEL_PHYSICAL.json',V.extra_controls())
if __name__=='__main__':main()
