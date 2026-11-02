"""Reproducible form of stage1's two inline saved-data supplementary audits."""
from sampler886 import *
from observe886 import observe
def run():
 checkpoint('saved_audits_before');actions=observed=0
 fields=['S2','bins','gaps','R','J','M','largest','passages','closures','closures_m','noncommuting','triangle','triangle_fail','LATE5','CMm5','CMm','JOINT51']
 for slot in [0,1]:
  path=ROOT/f'results/alphabet_guard_doors_20261102/generated/mainB/part{slot}/packets.jsonl';logread(path,'saved action/observer audit')
  for q in lines(path):
   if q['index']>=128:break
   r=observe(q['S'])
   for f in fields:assert r[f]==q['row'][f],(q['id'],q['index'],f)
   observed+=1
   if q['control']or q['id']!='ALPHA_G0W3_SB3L':continue
   k=q['key'];A=len(k['read']);F=k['dial']['WF'];N=k['dial']['WN'];original_seed=int.from_bytes(hashlib.sha256(json.dumps([271000000,'core8',q['trial']],separators=(',',':')).encode()).digest()[:4],'little')
   u=(C.c_int*(83*A))();ps=(C.c_int*(16*A))();at=(C.c_int*A)();LIB.sample886(ints(k['read']),A,ints(F),len(F),ints(N),len(N),original_seed,1,u,ps,at)
   assert list(u)==sum(k['actions'],[])and list(at)==k['core_attempts']and F==sorted(k['regionF'])[:14];actions+=1
 write(D/'SAVED_AUDIT_REPRODUCTION.json',dict(passed=True,action_keys=actions,observed_packets=observed,fields=fields,scope='Exact replay of stage1 supplementary inline audits, not new scientific draws.'));checkpoint('saved_audits_complete',actions=actions,observed=observed)
if __name__=='__main__':run()
