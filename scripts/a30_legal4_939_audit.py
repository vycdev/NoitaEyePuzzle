"""Final receipt drift audit; no model evaluation or truth access."""
from a30_legal4_939_common import *
def audit():
 clock('final_audit_before');t=time.monotonic();f=read(R/'ENGINE_FREEZE.json')['files'];explained=[]
 for name in ['common','run']:
  p=ROOT/f'scripts/a30_legal4_939_{name}.py';s=p.read_text()
  if name=='common':old=s.replace('Step939 isolated','Step936 isolated').replace("CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),",'');why='Docstring and task-local clang cache only; no search/input/grade change'
  else:old=s.replace("R/'LEGAL4.md',R/'SOURCE_PREFLIGHT_ADDENDUM.md',R/'SPEED_AND_PILOT_ADDENDUM.md',R/'MAP_COORDINATES.json'","R/'LEGAL4.md',R/'MAP_COORDINATES.json'");why='Freeze file-list only; generator/search unchanged'
  assert hashlib.sha256(old.encode()).hexdigest()==f[str(p.relative_to(ROOT))]
  explained.append(dict(file=str(p.relative_to(ROOT)),old_sha256=f[str(p.relative_to(ROOT))],current_sha256=sha(p),exact_inverse_reconstructs_old=True,scope=why))
 assert all(sha(ROOT/p)==h for p,h in f.items()if p not in {x['file']for x in explained})
 assert sha(ROOT/'scripts/a30_legal4_939_engine.cpp')==read(R/'PILOT_FREEZE.json')['engine_sha256']
 write(R/'ENGINE_FREEZE_AUDIT.json',dict(label='BOOKKEEPING_DRIFT_EXPLAINED',original_freeze_sha256=sha(R/'ENGINE_FREEZE.json'),explained=explained,all_other_frozen_files_unchanged=True,pilot_engine_unchanged=True,numerical_behavior_unchanged=True,original_failed_hash_check_preserved=True))
 for p in (ROOT/'scripts').glob('a30_legal4_939*.py'):compile(p.read_text(),str(p),'exec')
 write(R/'FINAL_CHECKS.json',dict(label='PASS_WITH_DOCUMENTED_BOOKKEEPING_DRIFT',python_syntax=True,pilot_engine_pin=True,prior_pins_unchanged=read(R/'PINS_UNCHANGED.json'),engine_freeze_audit='ENGINE_FREEZE_AUDIT.json',gate_cases_generated=False,eye_read=False))
 charge('final_audit_and_delivery_allowance',time.monotonic()-t+70,failed_final_hash_check_allowance_seconds=10,delivery_allowance_seconds=60);clock('final_audit_checkpoint',machine_minutes=used()/60)
if __name__=='__main__':audit()
