"""Safe-boundary continuation: existing gates/Eye outputs are never repeated."""
from cg1226_gate import *
def resume():
 clock('resume_queue');dump('REBASE_RECOVERY1226',dict(utc=utc(),reason='Lane1consumed/deletedearlierownedpendinghandoff;rebasehadmodify/deleteconflict. Keptlatestownedhandoff,rebasedandpushed.',gate='SWAP_REGISTER83__V_FREE_TRANSPORT1 PASS4/4exact,4nullsUNSAT',all_children_reaped=True,numerical_retries=0,shared_ledger_untouched=True))
 order=read(R/'QUEUE1226.json')['order']
 for name in order:
  i=NAMES.index(name.split('__')[0]);r=int(name.rsplit('TRANSPORT',1)[1]);gp=R/('GATE1226_'+name+'.json')
  if gp.exists():
   result=read(gp)
   if result['status']!='PASS'or(R/('EYE1226_'+name+'.json')).exists():continue
   assert not(G/'outputs'/('Eye_'+name+'.json')).exists(),'EYE_OUTPUT_EXISTS_NO_RETRY_MANUAL_REVIEW_REQUIRED'
  else:
   if(R/('GATE_BUDGET1226_'+name+'.json')).exists():continue
   if not freeze_gate(i,r):continue
   result=gate(name)
  if result['status']=='PASS'and freeze_eye(name):
   if eye(name):return
 deferred=[read(p)for p in R.glob('GATE_BUDGET1226_*.json')];dump('REQUEST_DRAFT_1226',dict(utc=utc(),status='UNSUBMITTED',owner='lane3ownsjobline',requests=deferred,no_external_submission=True));checkpoint('stage2 queue finished and unsubmitted full-cap requests')
 from cg1226_tail import tail
 tail()
if __name__=='__main__':resume()
