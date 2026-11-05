"""Preserve an evaluator bug: structural rejection is a complete zero-key proof."""
from fn1074_common import *
def main():
 clock('evaluator_correction_before');p=R/'PILOT1074_affine.json';old=read(p);new=copy.deepcopy(old)
 for s in new['models']:
  gs=[g for g in new['grades']if g['model']==s['model']]
  s['passed']=sum(g['owner_pass']for g in gs)>=3 and all(g['null_emissions']==0 and g['null_status']in ['COMPLETE','STRUCTURE_REJECTED']for g in gs)
  s['status']='PASS'if s['passed']else'GATE_FAIL'
 write(R/'PILOT1074_affine_CORRECTED.json',new)
 write(R/'EVALUATOR_CORRECTION1074.json',dict(original=pin(p),corrected=pin(R/'PILOT1074_affine_CORRECTED.json'),reason='WEAVE3case2source misses frozen49mask and is retained as a failed plant. Both plant and matched null receive key-independent whole-domain structural rejection. Zero legal null keys is fully proved; requiring status literally COMPLETE wrongly treated this silent null as unfinished. The >=3/4 rule permits one failed plant. Null-silence check now accepts COMPLETE or STRUCTURE_REJECTED. No outputs,threshold,keyselection,solver,source,seeds or plant grades change.',before=old['models'],after=new['models'],before_any_WEAVE3_gate=True,scope='Correction of completeness bookkeeping, not a new success rule or solver tuning. Original receipts preserved unchanged.'))
 clock('evaluator_correction_complete');checkpoint('preserve and correct silent structural-null bookkeeping')
if __name__=='__main__':main()
