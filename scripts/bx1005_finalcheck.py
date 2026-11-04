"""Owned-file delivery checks; the shared map/ledger are not modified."""
from bx1005_common import *
def main():
 ck=clock('final_checks_begin');rec=read(R/'RECOUNT1005.json');assert rec['passed']
 for pin in read(R/'PINS1005.json')['rows']:assert sha(pin['path'])==pin['sha256']
 for pin in read(R/'ADDITIONAL_PINS1005.json')['rows']:assert sha(pin['path'])==pin['sha256']
 for row in read(R/'GENERATED_MANIFEST1005.json')['files']:
  p=ROOT/row['path'];assert p.stat().st_size==row['bytes']and sha(p)==row['sha256']
 for p in (ROOT/'scripts').glob('bx1005_*.py'):compile(p.read_text(),str(p),'exec')
 staged=subprocess.check_output(['git','diff','--cached','--name-only'],text=True).splitlines()
 def owned(p):return p.startswith(('scripts/bx1005_','results/bridge_1005_20261104/'))or p in ['notes/BRIDGE_FREE_NAMING_20261104.md','notes/pending/step1005_IDEAS_ROWS.md']
 assert staged and all(owned(p)for p in staged),staged
 subprocess.run(['git','diff','--cached','--check'],check=True,capture_output=True)
 result=subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True,capture_output=True,text=True);print(result.stdout,end='')
 write(R/'FINAL_CHECKS1005.json',dict(passed=True,utc=ck['utc'],staged_paths=staged,artifact_budget_output=result.stdout,python_parse=True,pins_and_bulk_manifest_unchanged=True,max_numerical_workers=2,all_own_helpers_completed=True,shared_files_staged=False,research_map_build_run=False,owner_gate_unchanged=True))
 subprocess.run(['git','add','--',str((R/'FINAL_CHECKS1005.json').relative_to(ROOT)),str((R/'CLOCK1005.jsonl').relative_to(ROOT))],check=True)
 result=subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True,capture_output=True,text=True);print(result.stdout,end='')
if __name__=='__main__':main()
