"""Requested ledger/map/budget closeout, without publishing before review."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study880 import *
def command(argv):
 r=subprocess.run(argv,capture_output=True,text=True,env=os.environ.copy());print(r.stdout,flush=True)
 if r.returncode:print(r.stderr,flush=True);raise RuntimeError((argv,r.returncode))
 return dict(argv=list(map(str,argv)),returncode=r.returncode,stdout=r.stdout,stderr=r.stderr)
def py(script,*args):return command([PY,'-I','-S','-B',str(ROOT/'results/key_selected_return_20261031/boot754.py'),str(script),*args])
clock('housekeeping_before')
py(D/'ledger880.py')
checks=[py(ROOT/'scripts/build_research_map.py'),command(['node','tests/test_research_map.cjs'])]
manifest=read(D/'MANIFEST.json')
for p in manifest['source_pins']:assert filepin(p['path'])==p
assert filepin(D/'P.cpp')['sha256']==filepin(ROOT/'results/solver_r2_20261102/solver874.cpp')['sha256']
for name in ('CURVE_FREEZE','RUNG_FREEZE'):
 if not (D/(name+'.json')).exists():continue
 obj=read(D/(name+'.json'))
 pins=obj.get('solver_pins',[])+([obj['solver']] if 'solver' in obj else [])+[obj['protocol']]
 for p in pins:assert filepin(p['path'])==p
write(D/'CHECKS.json',dict(passed=True,checks=checks,historical_sources_unchanged=True,production_P_unchanged=True,frozen_solver_protocol_pins_unchanged=True))
command(['git','add','--','notes/IDEAS.md','notes/SOLVER_LEARNING_20261102.md','results/solver_learning_20261102','research-map.html'])
for p in read(D/'PENDING_FOLD.json')['folded']:
 path=p['path'];r=subprocess.run(['git','ls-files','--error-unmatch','--',path],capture_output=True)
 if r.returncode==0:command(['git','add','-u','--',path])
budget=py(ROOT/'scripts/check_artifact_budget.py');checks.append(budget)
write(D/'CHECKS.json',dict(passed=True,checks=checks,historical_sources_unchanged=True,production_P_unchanged=True,frozen_solver_protocol_pins_unchanged=True))
checkpoint('housekeeping_complete',passed=True)
command(['git','add','--','results/solver_learning_20261102/CHECKS.json','results/solver_learning_20261102/CLOCK.jsonl','results/solver_learning_20261102/HOUSEKEEPING_COMPLETE_CHECKPOINT.json'])
py(ROOT/'scripts/check_artifact_budget.py')
print('READY_FOR_REVIEW',flush=True)
