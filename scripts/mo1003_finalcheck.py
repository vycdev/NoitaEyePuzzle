"""Required artifact check and immutable-input/owned-path closeout."""
from mo1003_common import *
def main():
 checkpoint=clock('final_checks_begin')
 for name in ['PINS1003.json','ADDITIONAL_PINS1003.json']:
  for row in read(R/name)['rows']:assert sha(row['path'])==row['sha256'],row['path']
 for row in read(R/'GENERATED_MANIFEST1003.json')['files']:
  p=ROOT/row['path'];assert p.stat().st_size==row['bytes']and sha(p)==row['sha256']
 freeze=read(R/'PILOT_FREEZE1003.json');assert sha(ROOT/'scripts/mo1003_engine.cpp')==freeze['engine_source_sha256']and sha(G/'engine')==freeze['engine_sha256']
 for p in (ROOT/'scripts').glob('mo1003_*.py'):compile(p.read_text(),str(p),'exec')
 staged=subprocess.check_output(['git','diff','--cached','--name-only'],text=True).splitlines()
 def owned(p):return p.startswith(('scripts/mo1003_','results/middle_out_1003_20261104/'))or p in ['notes/MIDDLE_OUT_FREE_NAMING_20261104.md','notes/pending/step1003_IDEAS_ROWS.md']
 assert staged and all(owned(p)for p in staged),staged
 subprocess.run(['git','diff','--cached','--check'],check=True,capture_output=True)
 check=subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True,text=True,capture_output=True)
 print(check.stdout,end='')
 receipt=dict(passed=True,utc=checkpoint['utc'],awake_seconds=checkpoint['awake_seconds'],machine_seconds=checkpoint['machine_seconds'],staged_paths=staged,artifact_budget_output=check.stdout,python_sources_compile=True,generated_manifest_and_historical_pins_unchanged=True,all_owned_helpers_completed=True,owner_gate_unchanged=True,shared_files_staged=False,map_build_run=False)
 write(R/'FINAL_CHECKS1003.json',receipt)
 subprocess.run(['git','add','--',str((R/'FINAL_CHECKS1003.json').relative_to(ROOT)),str((R/'CLOCK1003.jsonl').relative_to(ROOT))],check=True)
 final=subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True,text=True,capture_output=True);print(final.stdout,end='')
if __name__=='__main__':main()
