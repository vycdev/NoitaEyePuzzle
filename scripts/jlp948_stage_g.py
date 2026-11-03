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
def _run(stage):
 b=Path('/Users/vycdev/eyeloop/longjob');state=(b/'state').read_text().strip();current=read(b/'current.json')
 status=subprocess.check_output(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],text=True).strip()
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),state=state,status=status,current=current['name'],tail=(b/'job.log').read_text().splitlines()[-8:],label='SLOT_BUSY')
 small=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-small_key_gate');result=small/'results/small_key_gate/generated/RESULT.json'
 if result.exists() and state=='finished' and current['name']=='small_key_gate':
  target=R/'COLLECTOR928.json'
  if not target.exists():subprocess.run([sys.executable,'-B','scripts/jlp948_collect928.py','--job-root',str(small),'--output',str(target)],check=True)
  c=read(target);row['collection_label']='GATE_FORMAL_PASS_HELD' if c['label']=='A27_GATE_PASS' else 'GATE_FAILS';row['historical_old_engine_937_PRUNE_UNSOUND']=True
 if state=='finished' and current['name']in ['a30_speed942_l1','a30_l1_r2_948']:
  job=Path(current['clone']);runtime_relative='results/joint_labelprop_20261102/generated/L1_RUNTIME'if current['name']=='a30_l1_r2_948'else'results/a30_speed_20261102/generated';base=job/runtime_relative/'gate_L1'
  if (base/'RESULT.json').exists():
   previous=R/'L1_DISPATCH.json'
   if previous.exists()and read(previous).get('label')in ['L1_EYE_REQUESTED','EYE_REQUEST_BLOCKED','L1_GATE_FAILS']:
    row.update(read(previous));row['dispatch_reused_no_second_request']=True
   else:
    from jlp948_gdispatch import dispatch
    row.update(dispatch(job,runtime_relative))
  else:row.update(label='STILL_RUNNING',gap='Finished runner has no durable L1 RESULT.json')
 if current['name']=='a30_speed942_l1'and state=='failed'and (R/'L1_OFFLINE_REQUEST.json').exists():
  row.update(label='L1_R2_REQUESTED',runtime_precheck_failed=True,repair_request=read(R/'L1_OFFLINE_REQUEST.json'),no_gate_cases_in_initial_attempt=True)
 if current['name']=='a30_l1_r2_948'and state in ['running','starting']:
  row.update(label='STILL_RUNNING',gate='L1_R2_OFFLINE_RUNTIME',scientific_package_unchanged=True)
 if current['name']=='l1_eye948':
  if state=='finished':
   result=Path(current['clone'])/'results/joint_labelprop_20261102/generated/L1_RUNTIME/RESULT.json'
   if result.exists():
    start=datetime.datetime.fromisoformat(read(ROOT/'results/joint_labelprop_20261102/START.json')['start_utc'])
    if (datetime.datetime.now(datetime.timezone.utc)-start).total_seconds()<=12000:
     z=read(result);write(R/'L1_EYE_RESULT.json',z);row.update(label='EYE_CANDIDATE'if z['label']=='EYE_CANDIDATE_TIER2'else z['label'],eye_result=z)
     if z.get('complete'):
      from jlp948_eyecollect import collect as replay_eye_coverage
      row['coverage_replay']=replay_eye_coverage(current['clone'])
     if z.get('accepted_keys',0):
      from jlp948_a30load import bootstrap
      bootstrap()
      from a30_speed942_collect import physical
      base=result.parent/'eye_L1';parent=read(base/'PARENT.json')['ciphertext'];out=read(base/'parent_search/outputs/PARENT.json');abc='abcdefghijklmnopqrstuvwxyzäöå ';lines=['# L1 A30 admitted Eye texts\n']
      for hit in out['hits']:
       assert physical(parent,hit['key'],'L1',True)==hit['plaintext']and physical(hit['plaintext'],hit['key'],'L1')==parent
       lines+=['Key '+json.dumps(hit['key'])+'; independent exact decode/re-encryption passed.\n','```text\n'+'\n'.join(''.join(abc[a]for a in body)for body in hit['plaintext'])+'\n```\n']
      (R/'L1_EYE_CANDIDATES.md').write_text('\n'.join(lines));write(ROOT/'results/joint_labelprop_20261102/generated/L1_EYE_ACCEPTED.json',out)
    else:row.update(label='STILL_RUNNING',gap='Eye collection cutoff3h20 elapsed; defer collection')
  else:row['label']='STILL_RUNNING'
 if state not in ['running','starting'] and current['name']=='small_key_gate':
  pref='results/a30_speed_20261102/';draft=ROOT/(pref+'REQUEST_DRAFT_L1_R2.json');d=read(draft)
  row['package']=package(d['package'],'925622914b42176fd311d15763fd669396597c61cedc666a26395e8d1faf2dbd')
  target=ROOT/'results/longjob/generated/REQUEST.json'
  if target.exists():
   if target.read_bytes()!=draft.read_bytes():row['pending_request']=read(target).get('name')
   else:row.update(label='L1_R2_REQUESTED',unchanged_request_sha256=sha(target),existing_request_retained_without_rewrite=True)
  else:
   target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(draft.read_bytes());row['label']='L1_R2_REQUESTED';row['unchanged_request_sha256']=sha(target)
 write(R/(stage+'.json'),row);print(json.dumps({k:row.get(k)for k in ['stage','state','current','label','collection_label']}),flush=True);return row
def run(stage):
 try:return _run(stage)
 except Exception as exc:
  row=dict(stage=stage,label='STAGE_G_BLOCKED',gap=repr(exc),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),other_stages_continue=True)
  write(R/(stage+'.json'),row);print(json.dumps(row),flush=True);return row
if __name__=='__main__':run(sys.argv[1])
