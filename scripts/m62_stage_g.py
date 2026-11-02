"""Owner-authorized slot checks; never inspect another lane's uncommitted files."""
from m62_common import *
import subprocess

def gitbytes(p):return subprocess.check_output(['git','show','origin/main:'+p])
def verify_package(path,committed=False):
 data=gitbytes(path) if committed else (ROOT/path).read_bytes();pkg=json.loads(data)
 for p,h in pkg['files'].items():
  b=gitbytes(p) if committed else (ROOT/p).read_bytes()
  assert hashlib.sha256(b).hexdigest()==h,('package pin',p)
 return dict(package=path,sha256=hashlib.sha256(data).hexdigest(),files=len(pkg['files']))
def run(stage):
 checkpoint('G_before_'+stage)
 status=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip()
 base=Path('/Users/vycdev/eyeloop/longjob')
 state=(base/'state').read_text().strip()
 tail=(base/'job.log').read_text().splitlines()[-8:]
 job=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-small_key_gate')
 result=job/'results/small_key_gate/generated/RESULT.json'
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),status=status,state=state,tail=tail,result_exists=result.exists(),label='SLOT_BUSY')
 if state not in ['running','starting'] and result.exists():
  target=R/'STAGE_G'/'COLLECTOR928.json'
  if not target.exists():
   subprocess.run([sys.executable,'-B','scripts/b2_gate_collect928.py','--job-root',str(job),'--output',str(target)],check=True)
  col=read(target);row['collection_label']='GATE_FORMAL_PASS_HELD' if col['label']=='A27_GATE_PASS' else 'GATE_FAILS';row['collector_label']=col['label']
  assert col['label'] in ['A27_GATE_PASS','A27_GATE_FAIL'],'Collector did not finish; no request'
  row['historical_old_engine_937_PRUNE_UNSOUND']=True
 if state not in ['running','starting']:
  # Fresh remote state is authoritative. Fetch never reads another lane's worktree.
  subprocess.run(['git','fetch','origin','main'],check=True,stdout=subprocess.DEVNULL)
  plan=read(ROOT/'results/b2_engine_repair_20261102/SLOT_PLAN.json')
  audit=read(ROOT/'results/b2_engine_repair_20261102/A30_INTEGER_AUDIT.json')['rules']['L1']
  assert audit['acceptance_and_prunes_integer_only']
  for name in ['engine','native']:assert sha(ROOT/audit[name+'_path'])==audit[name+'_sha256']
  assert sha(ROOT/plan['package'])==plan['package_sha256'];row['original_pins']=verify_package(plan['package'])
  try:close=json.loads(gitbytes('results/a30_speed_20261102/CLOSE.json'))
  except subprocess.CalledProcessError:close={}
  use_r2=close.get('label') in ['SPEEDUP_READY','SPEEDUP_PARTIAL']
  if use_r2:
   prefix='results/a30_speed_20261102/'
   eq=json.loads(gitbytes(prefix+'ENGINE_EQUIVALENCE.json'));assert eq['label']=='PASS' and eq['rules']['L1']['label']=='PASS'
   draft=json.loads(gitbytes(prefix+'REQUEST_DRAFT_L1_R2.json'))
   row['requested_pins']=verify_package(draft['package'],True)
   assert row['requested_pins']['sha256']==draft['package_sha256']
   label='L1_R2_REQUESTED'
  else:draft=read(ROOT/plan['draft']);label='L1_REQUESTED'
  req={k:draft[k] for k in ['name','command','max_hours','workers']};req.update(step=945,purpose='Frozen L1 A30 legality owner gate; historical small_key_gate is held, no Eye run authorized.')
  target=ROOT/'results/longjob/generated/REQUEST.json'
  if target.exists():
   existing=read(target)
   if existing!=req:row['label']='SLOT_BUSY';row['pending_request_name']=existing.get('name');req=None
  if req is not None:
   target.parent.mkdir(parents=True,exist_ok=True);write(target,req);row['label']=label;row['request']=req
 write(R/'STAGE_G'/f'{stage}.json',row)
 print(canon(dict(stage=stage,label=row['label'],status=status,collection=row.get('collection_label'))),flush=True)
 return row
if __name__=='__main__':run(sys.argv[1])
