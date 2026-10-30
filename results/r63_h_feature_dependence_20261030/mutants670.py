"""Consumer fault injections into actual files and bootstrap pipeline before pilot."""
from base670 import *
import numpy as np,copy,shutil
import controls670 as C,ranks670 as R,consumer670 as Q,bootstrap670 as B

def run():
 clock('serialized_mutants_before');caught=[];rs=load(G/'control_input.json');where=G/'serialized_controls';where.mkdir(exist_ok=True);R.export(rs,where);assert Q.verified_artifacts(rs,where)==42
 # Faults in real outputs, passed to actual independent JSON/Markdown consumer.
 p=where/'MATRICES_ALL.json';original=p.read_bytes()
 for name,mutate in [('JSON_feature_order',lambda x:x['H_ORDER'].reverse()),('JSON_arm_swap',lambda x:x['arms'].__setitem__('R_6_3',x['arms']['K0'])),('JSON_null_as_zero',lambda x:x['arms']['R_6_3_NULL']['overall']['features']['bc'].__setitem__('null',0))]:
  x=json.loads(original);mutate(x);save(p.name,x,where);C.mustreject(lambda:Q.verified_artifacts(rs,where),name,caught);p.write_bytes(original)
 p=where/'MATRICES.md';original=p.read_bytes();p.write_bytes(original.replace(b'R_6_3',b'ARM_SWAP',1));C.mustreject(lambda:Q.verified_artifacts(rs,where),'Markdown_arm_swap',caught);p.write_bytes(original)
 w,des=B.weights(rs,670,2);w[0]=1;original_rank=R.binned_rank
 def wrong(code,ww):
  ix=np.argsort(code,kind='stable');out=np.empty(len(code));out[ix]=np.cumsum(ww[ix])-ww[ix]/2+.5;return out
 R.binned_rank=wrong
 try:bad,info=B.calculate(rs,w,G/'mutant_bootstrap_ties')
 finally:R.binned_rank=original_rank
 C.mustreject(lambda:B.calculate(rs,w,G/'mutant_bootstrap_ties_check',independent=True,reference=bad),'actual_bootstrap_tie_unique',caught)
 wrongrows=copy.deepcopy(rs)
 for r in wrongrows:
  for f in H:
   if r[f] is None:r[f]=0.
 bad,info=B.calculate(wrongrows,w,G/'mutant_bootstrap_null')
 C.mustreject(lambda:B.calculate(rs,w,G/'mutant_bootstrap_null_check',independent=True,reference=bad),'actual_bootstrap_null_zero',caught)
 instrument_cohorts=0
 for kind in ('duplicate','orthogonal'):
  path=G/'sensitivity_v2'/('instrument_'+kind);irs=list(rows(path/'rows.jsonl'));fresh=path/'consumer_audit';R.export(irs,fresh);instrument_cohorts+=Q.verified_artifacts(irs,fresh)
 save('SERIALIZED_MUTANTS.json',dict(status='PASS',actual_consumers=['rank','matrix','spectrum','bootstrap','JSON','Markdown'],rejected=caught,independent_artifacts=42,planned_size_instrument_artifact_cohorts=instrument_cohorts,draws_per_fault=2))
 clock('serialized_mutants_checkpoint')
if __name__=='__main__':run()
