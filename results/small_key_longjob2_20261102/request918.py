"""Run only after the tested build and receipts have been committed and pushed."""
from common918 import *
checkpoint('stage3_before')
assert read(R/'PILOT_GRADES.json')['label']=='PILOT_PASS'
assert read(R/'RESUME_TEST.json')['label']=='RESUME_PASS'
freeze=read(R/'GATE_FREEZE.json');assert sha(R/'GATE.md')==freeze['gate_sha256']
for name,h in freeze['files'].items():assert sha(ROOT/name)==h
head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
subprocess.run(['git','merge-base','--is-ancestor',head,'origin/main'],check=True)
spec=dict(name='small_key_gate',step=918,command=['/Users/vycdev/eyeloop/venv/bin/python','scripts/small_key_gate_longjob.py','--resume'],max_hours=48,workers=2,purpose='Test frozen A27 B2 recovery on four sealed fresh plants and five exhaustive nulls; passing authorizes one separately directed frozen A27 Eye run, while failure settles B2 at A27 under this solver.')
p=ROOT/'results/longjob/generated/REQUEST.json';assert not p.exists(),'Do not overwrite an outstanding request'
write(p,spec);write(R/'REQUEST_RECEIPT.json',dict(label='JOB_REQUESTED',alphabet=27,path=str(p.relative_to(ROOT)),sha256=sha(p),spec=spec,pushed_commit=head,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),forecast_two_worker_hours=read(R/'RESUME_TEST.json')['forecast_two_worker_hours']))
checkpoint('stage3_complete',label='JOB_REQUESTED',request_written=True,pushed_commit=head)
