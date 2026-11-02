from common918 import *
checkpoint('stage1_freeze_before')
assert read(R/'CONTROL.json')['label']=='PASS'
files={}
for p in read(R/'PINS.json')['files']:
 if not p['path'].startswith('/'):
  assert sha(ROOT/p['path'])==p['sha256'];files[p['path']]=p['sha256']
for name in ['common918.py','engine918.py','native918.py','cohort918.py','iarc918.py','search918.cpp','BOOKS_A27.json']:
 files[str((R/name).relative_to(ROOT))]=sha(R/name)
files['scripts/small_key_gate_longjob.py']=sha(ROOT/'scripts/small_key_gate_longjob.py')
for p in G.glob('text*.txt'):files[str(p.relative_to(ROOT))]=sha(p)
for p in G.glob('seq*.npy'):files[str(p.relative_to(ROOT))]=sha(p)
freeze=dict(gate_sha256=sha(R/'GATE.md'),files=files,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),first_program_run_not_yet_started=True)
assert not (R/'GATE_FREEZE.json').exists(),'Do not replace a freeze'
write(R/'GATE_FREEZE.json',freeze);checkpoint('stage1_complete',gate_sha256=freeze['gate_sha256'],frozen_files=len(files))
