import sys;sys.dont_write_bytecode=True
from fcl1041_common import *
stage=sys.argv[1];clock('closeout_checkpoint'if stage.startswith('close')else'checkpoint',checkpoint=stage)
paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('fcl1041_*')if p.is_file()]+[str(R.relative_to(ROOT)),'notes/FINNISH_CL_EYE_20261105.md']
if stage.startswith('close'):paths+=['notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/pending']
paths=[p for p in paths if(ROOT/p).exists()or p=='notes/pending']
subprocess.run(['git','add','--',*paths],check=True)
subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True)
subprocess.run(['git','diff','--cached','--check'],check=True)
subprocess.run(['git','commit','-m','step1041 '+stage],check=True)
for attempt in range(12):
 p=subprocess.run(['git','push','origin','main'],capture_output=True,text=True);print(p.stdout+p.stderr,flush=True)
 if not p.returncode:break
 assert any(x in p.stderr for x in ('rejected','fetch first','non-fast-forward')),p.stderr
 subprocess.run(['git','-c','rebase.autoStash=true','pull','--rebase','origin','main'],check=True)
else:raise RuntimeError('push retry limit')
print('CHECKPOINT',stage,subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
