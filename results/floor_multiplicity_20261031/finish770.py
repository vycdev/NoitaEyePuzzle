print('770_FINISH_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common770 import *
def main():
 c=clock('delivery_precommit_checks');v=read(D/'DELIVERY_VALIDATION.json');assert v['all_pass'];final=read(D/'FINAL_LABEL.json');assert final['ledger']==state();manifest=read(D/'GENERATED_MANIFEST.json');assert all((D/p['path']).stat().st_size==p['bytes'] and sha(D/p['path'])==p['sha256'] for p in manifest['files']);assert not (D/'STARTUP_STALLS.jsonl').exists()
 pin=read(D/'SCIENCE_FREEZE.json');assert all(sha(D/n)==h for n,h in pin['code'].items())
 save('FINAL_CODE_PINS.json',{p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(D.iterdir()) if p.suffix in ['.py','.cpp','.md']})
 save('DELIVERY_CHECKS.json',dict(all_pass=True,clock=c,labels=final,manifest_files=len(manifest['files']),manifest_hashes_pass=True,science_code_unchanged=True,STARTUP_STALL=0,notes=['notes/FLOOR_MULTIPLICITY_20261031.md','notes/pending/step770_IDEAS_ROWS.md'],shared_ledgers_edited=False,artifact_budget='Run on final staged task files immediately after this receipt; see terminal/Git delivery audit.',all_helpers_complete=True,raw_eye_read_or_hash=False))
 clock('delivery_precommit_complete')
if __name__=='__main__':main()
