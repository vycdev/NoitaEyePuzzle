"""Step948 queue boundary checks; never alters an active job."""
import os,sys,json,hashlib,subprocess,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results/joint_labelprop_20261102/STAGE_G';R.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def package(path,expected=None):
 p=ROOT/path
 if expected:assert sha(p)==expected
 z=read(p)
 for f,h in z['files'].items():assert sha(ROOT/f)==h,('PACKAGE_PIN',f)
 return dict(path=path,sha256=sha(p),files=len(z['files']))
def run(stage):
 b=Path('/Users/vycdev/eyeloop/longjob');state=(b/'state').read_text().strip();current=read(b/'current.json')
 status=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip()
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),state=state,status=status,current=current['name'],tail=(b/'job.log').read_text().splitlines()[-8:],label='SLOT_BUSY')
 small=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-small_key_gate');result=small/'results/small_key_gate/generated/RESULT.json'
 if result.exists() and state=='finished' and current['name']=='small_key_gate':
  target=R/'COLLECTOR928.json'
  if not target.exists():subprocess.run([sys.executable,'-B','scripts/b2_gate_collect928.py','--job-root',str(small),'--output',str(target)],check=True)
  c=read(target);row['collection_label']='GATE_FORMAL_PASS_HELD' if c['label']=='A27_GATE_PASS' else 'GATE_FAILS';row['historical_old_engine_937_PRUNE_UNSOUND']=True
 if state=='finished' and current['name']=='a30_speed942_l1':
  job=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-a30_speed942_l1');base=job/'results/a30_speed_20261102/generated/gate_L1'
  # Locate only the finished job's declared result; its base is recorded by runtime.
  result=job/'results/a30_speed942_l1/generated/RESULT.json'
  if result.exists():row['finished_result']=read(result)
  row['label']='L1_FINISHED_COLLECTION_DUE'
 if state not in ['running','starting'] and current['name']=='small_key_gate':
  pref='results/a30_speed_20261102/';draft=ROOT/(pref+'REQUEST_DRAFT_L1_R2.json');d=read(draft)
  row['package']=package(d['package'],'925622914b42176fd311d15763fd669396597c61cedc666a26395e8d1faf2dbd')
  target=ROOT/'results/longjob/generated/REQUEST.json'
  if target.exists() and target.read_bytes()!=draft.read_bytes():row['pending_request']=read(target).get('name')
  else:
   target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(draft.read_bytes());row['label']='L1_R2_REQUESTED';row['unchanged_request_sha256']=sha(target)
 write(R/(stage+'.json'),row);print(json.dumps({k:row.get(k)for k in ['stage','state','current','label','collection_label']}),flush=True);return row
if __name__=='__main__':run(sys.argv[1])
