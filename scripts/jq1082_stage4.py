"""Terminal-only pinned1009 collection, grading and conditional submission."""
from jq1082_common import *
def main():
 clock('stage4_before');observation=status('stage4_before')
 terminal=bool(re.search(r'long job: finnish_r1_a27_1009 (finished|failed|expired),',observation))
 if not terminal:
  write(R/'SUBMISSION1082.json',dict(status='SKIPPED_1009_NOT_TERMINAL',observation=observation,collected=False,submitted=False,protected_job_outputs_read=False));clock('stage4_checkpoint',submitted=False);return
 ready=read(ROOT/'results/m69run_1064_20261105/COLLECT1009_READY.json')
 assert sha(ROOT/'scripts/m69r1064_collect1009.py')==ready['collector_sha256']
 assert sha(ROOT/'scripts/lj1050_canonical.py')==ready['canonicalizer_sha256']
 assert sha(ROOT/'scripts/fw1009_physical.py')==ready['physical_codec_sha256']
 import m69r1064_collect1009 as m
 # Configure storage only; the frozen terminal guard and grader remain intact.
 m.R=R;m.G=G;out=G/'collected1009'
 source='/Users/vycdev/code/NoitaEyePuzzle-longjob-finnish_r1_a27_1009/results/finnish_wordstart_1009_20261104/generated/longjob_execution'
 sys.argv=['m69r1064_collect1009.py','--source',source,'--output',str(out)];m.main()
 grade=read(out/'COLLECTED1009.json');write(R/'COLLECTED1009_1082.json',grade)
 allowed=grade['unique_legal_keys']==0
 reasons=[]
 if not allowed:reasons.append('1009 emitted a legal key; seal and review before any new submission.')
 groups=grade['groups'];real=groups.get('EYE_real',{});dec=[groups.get('EYE_'+k,{})for k in ['D1','D2']];dc=sum(x.get('calls',0)for x in dec);dk=sum(x.get('keys',0)for x in dec)
 if real.get('keys',0)and (not dc or real['keys']/max(real.get('calls',0),1)>dk/dc):allowed=False;reasons.append('1009 real survivor rate exceeds its decoys or lacks a matched decoy denominator.')
 q=read(R/'JOBQUEUE1082.json');top=q['items'][0];req=None
 if not top.get('request')or top.get('readiness')not in ['READY','READY_UNSUBMITTED']:allowed=False;reasons.append('Top queue entry has no ready request.')
 else:
  req=read(ROOT/top['request']['path']);assert sha(ROOT/top['request']['path'])==top['request']['sha256']
  if top['id']=='M69_03_10_04_PACKAGE':passed=read(R/'KILL_RESUME1082.json')['status']=='PASS'
  elif top['id']=='1021_BLK4_A27_REMAINDER':passed=read(ROOT/'results/jobqueue_1056_20261105/KILL_RESUME1056.json')['status']=='PASS'and read(R/'CONTROLS1082.json')['status']=='PASS'
  else:passed=False
  if not passed:allowed=False;reasons.append('Top request lacks a passed kill/resume test.')
  for p,h in req.get('hashes',{}).items():assert sha(ROOT/p)==h,('SUBMISSION_PIN_MISMATCH',p)
  for x in req.get('required_ignored_inputs',[]):assert (ROOT/x['path']).stat().st_size==x['bytes']
  if 'continuation_manifest'in req:
   for x in read(ROOT/req['continuation_manifest']['path'])['files']:assert sha(ROOT/x['path'])==x['sha256']and(ROOT/x['path']).stat().st_size==x['bytes']
 # Delivery precedes submission, as LONGJOB.md requires.
 if subprocess.run(['git','diff','--quiet','HEAD','--','scripts/jq1082_m69.py','scripts/jq1082_launch.py','scripts/jq1082_common.py'],cwd=ROOT).returncode:allowed=False;reasons.append('Executable changes are not committed yet.')
 head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();remote=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip()
 if head!=remote:allowed=False;reasons.append('Local HEAD differs from the last fetched/pushed origin main; deliver and recheck first.')
 target=ROOT/'results/longjob/generated/REQUEST.json'
 if target.exists():allowed=False;reasons.append('Scheduler request path is already occupied; no overwrite.')
 latest=status('stage4_pre_submit')
 if not re.search(r'long job: finnish_r1_a27_1009 (finished|failed|expired),',latest):allowed=False;reasons.append('Scheduler state changed during collection; no new request written.')
 if allowed:
  write(target,{k:req[k]for k in ['name','step','command','max_hours','workers','purpose']})
 write(R/'SUBMISSION1082.json',dict(status='SUBMITTED'if allowed else'NOT_SUBMITTED',observation=observation,pre_submit_observation=latest,collected=True,collection=pin(out/'COLLECTED1009.json'),submitted=allowed,reasons=reasons,top=top,request=pin(target)if allowed else None,delivery_commit=head,rate_comparison=dict(real=real,decoy_calls=dc,decoy_keys=dk),guard='No running-job path operation; collector main independently repeated terminal status guard.'))
 clock('stage4_checkpoint',submitted=allowed)
if __name__=='__main__':main()
