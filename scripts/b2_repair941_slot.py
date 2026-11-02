"""Read-only old-gate collection and authorized integer-only A30 queue handoff."""
from b2_repair941_common import *
def service():
 base=JOB/'results/small_key_gate/generated';state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip();pr=read(base/'PROGRESS.json')
 x=dict(utc=now(),label='GATE_STILL_RUNNING',completed_cases=pr['completed_cases'],current_case=pr.get('current_case'),completed_chunks=pr.get('completed_chunks'),state=state,result_exists=(base/'RESULT.json').exists(),request_written=False)
 if x['result_exists'] and state!='running':
  out=R/'gate_collection/GATE_CERTIFICATE.json';out.parent.mkdir(parents=True,exist_ok=True)
  collected=subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/b2_gate_collect928.py','--output',str(out.relative_to(ROOT))],cwd=ROOT,check=False)
  cert=read(out) if out.exists() else dict(label='COLLECTOR_ERROR',agreement=False,disagreement=f'collector exited{collected.returncode} without a receipt')
  x.update(label='GATE_FORMAL_PASS_HELD' if cert['label']=='A27_GATE_PASS' and cert.get('agreement') else 'GATE_FAILS',collector_label=cert['label'],plant_passes=cert.get('plant_passes'),plants=cert.get('plants'),nulls=cert.get('nulls'),old_engine_historical_only=True,eye_request_held='937 PRUNE_UNSOUND',certificate_sha256=sha(out) if out.exists() else None)
  if x['label']=='GATE_FAILS':x['failing_condition']=cert.get('disagreement') or [dict(case=g['case'],kind=g['kind'],pass_record=g['pass_record'],accepted_count=g['accepted_count']) for g in cert.get('grades',[]) if not g['pass_record']]
  plan=read(R/'SLOT_PLAN.json')
  if plan.get('queue_path'):assert sha(ROOT/plan['queue_path'])==plan['queue_sha256'],'Queue changed: review new order before submission'
  x['queue_choice']=plan
  freeze=ROOT/plan['package'];expected=plan['package_sha256']
  assert sha(freeze)==expected
  for name,h in read(freeze)['files'].items():assert sha(ROOT/name)==h,name
  # The separately committed manual source audit must cover acceptance/prunes;
  # floating clock/watchdog comparisons are permitted and do not score text.
  audit=read(R/'A30_INTEGER_AUDIT.json')['rules'][plan['rule']];assert audit['acceptance_and_prunes_integer_only'] and audit['engine_sha256']==sha(ROOT/audit['engine_path']) and audit['native_sha256']==sha(ROOT/audit['native_path'])
  draft=read(ROOT/plan['draft']);request={k:draft[k] for k in ('name','command','workers','max_hours')};request.update(step=941,purpose=f"Run the frozen integer-only {plan['rule']} A30 legality gate after historical small_key_gate collection, following939 queue order; no Eye input.")
  target=ROOT/'results/longjob/generated/REQUEST.json';assert not target.exists(),'Another request already owns slot'
  assert Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip()!='running'
  # The selected936/939 package is already tested and pushed. Authenticate its
  # exact bytes against the fetched remote ref, without requiring unrelated
  # concurrent commits to have identical HEADs.941 receipts are committed at close.
  for name,h in read(freeze)['files'].items():
   pushed=subprocess.check_output(['git','show',f'origin/main:{name}'],cwd=ROOT)
   assert hashlib.sha256(pushed).hexdigest()==h,('Package must be pushed before submission',name)
  write(target,request);x.update(request_written=True,requested_label=plan['requested_label'],request=request,request_sha256=sha(target),package_sha256=sha(freeze))
 write(R/'GATE_OUTCOME.json',x);return x
if __name__=='__main__':print(canon(service()))
