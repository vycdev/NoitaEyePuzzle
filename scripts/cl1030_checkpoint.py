import sys;sys.dont_write_bytecode=True
"""Owner-requested stage checkpoint, restricted to step1030 paths."""
from cl1030_common import *
stage=sys.argv[1]
paths=[str(p.relative_to(ROOT))for p in(ROOT/'scripts').glob('cl1030_*')if p.is_file()]
paths +=['results/cl_census_anneal_1030_20261104','notes/CL_CENSUS_ANNEAL_20261104.md','notes/pending/step1030_IDEAS_ROWS.md']
paths=[p for p in paths if(ROOT/p).exists()]
subprocess.run(['git','add','--',*paths],check=True)
subprocess.run([sys.executable,'scripts/check_artifact_budget.py'],check=True)
subprocess.run(['git','diff','--cached','--check'],check=True)
subprocess.run(['git','commit','-m','step1030 '+stage],check=True)
for i in range(6):
 r=subprocess.run(['git','push','origin','main'],capture_output=True,text=True);print(r.stdout+r.stderr,flush=True)
 if r.returncode==0:break
 assert 'rejected'in r.stderr or'fetch first'in r.stderr or'non-fast-forward'in r.stderr,r.stderr
 subprocess.run(['git','pull','--rebase','origin','main'],check=True)
else:raise RuntimeError('push retry limit')
print('CHECKPOINT',stage,subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
