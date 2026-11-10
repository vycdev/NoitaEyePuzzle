"""Gate-failure disposition: no job and no actual-input calls."""
from ag1244_gate import *

def failed():
 clock('stage3b_start');pushed('GATE1244');g=read(R/'GATE1244.json');assert g['verdict']=='GATE_FAIL'
 seal=read(R/'GATE_OUTPUT_SEAL1244.json');rows=[]
 for a in g['anatomy']:
  c=next(x for x in seal['outputs']if x['label']==a['case']);r=read(ROOT/c['output']['path']);rows.append(dict(a,configured_restart_width=[8192,32768,131072][r['restarts']-1],domain_cuts=r['domain_cuts'],hall_checks=r['hall_checks'],transport_checks=r['transport_checks'],leaves=r['leaves'],native_seconds=r['native_seconds'],beam_state=r['status'],queue_size='Not emitted by the frozen1241variant; configured width, pruned count and deepest partial frontier are retained.'))
 dump('FAILURE_ANATOMY1244',dict(utc=utc(),rows=rows,scope='Frozen failed searches, no rerun or post-answer tuning. First partial wrong is an assigned latent cell in the deepest saved state, not a full physical plaintext error.'))
 dump('REQUEST_DRAFT_1244',dict(utc=utc(),name='actgate_job_1244',max_hours=44,workers=1,submitted=False,status='UNSUBMITTED_GATE_FAIL',reason=f"The frozen owner gate passed {g['owner_tally']}/4 plants, below the required 3/4. Stage3b explicitly forbids a job or Eye call. Step1242 also has a pushed S3 DIFFERENT verdict, which independently prohibits submission under this task's rule.",gate=pin(R/'GATE1244.json'),Eye_calls=0,REQUEST_json_written=False,engineering='Stage3a job construction and kill/resume tests are conditional on GATE_PASS and were not started on this branch. This inactive disposition is not a runnable job request.'))
 clock('stage3b_complete');checkpoint('stage3b failure anatomy no job and no Eye calls')
if __name__=='__main__':globals()[sys.argv[1]]()
