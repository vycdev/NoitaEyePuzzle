print('774_FINISH_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from consumers774 import *
base=dict(controls_pass=True,audit_pass=True,instruments={'sampler':True,'kissat404':True},repairs={'logic':0,'no_value':0,'formatting':0},cnf='CNF_ADMITS',first_cohort_started=False)
def fixture_rows(sh,kh):
 rows=[]
 for cell in CELLS:
  for method in ['sampler','kissat404']:
   hits=(sh if method=='sampler' else kh) if cell=='CLOSED_A4' else 0
   for i in range(8):rows.append(dict(cell=cell,method=method,tag=10000+CELLS.index(cell)*100+i,fresh=True,status='CAP',cap_cpu=240,first_class_cpu=1.0 if i<hits else None))
 return rows
checks=[]
for label,sh,kh,cnf in [('TOY_WALL',6,2,'CNF_ADMITS'),('CNF_FINE',0,6,'CNF_ADMITS'),('TOY_MIXED',3,3,'CNF_NARROWER')]:
 name=f'generated/fixtures/serde_{label}';rows=fixture_rows(sh,kh);state={**base,'cnf':cnf};save(name+'.rows.json',rows);save(name+'.census.json',[]);seal_state(state,name+'.ledger.json')
 before=finalize(D/(name+'.ledger.json'),rows,[]);after=finalize(D/(name+'.ledger.json'),read(name+'.rows.json'),read(name+'.census.json'));assert objsha(before)==objsha(after) and before['toy']==label and render(before)==render(after) and validate(after);checks.append(dict(label=label,serialized=True,canonical_values_identical=True))
for shape0 in ['OPEN','CLOSED']:
 for val,prefix in [(10,'AMBIGUOUS_'),(9,'FEW_')]:
  label=prefix+shape0;name=f'generated/fixtures/serde_{label}';rows=fixture_rows(0,0);census=[dict(cell=shape0+'_A4',fresh=True,unique_classes=val)]*8;save(name+'.rows.json',rows);save(name+'.census.json',census);seal_state(base,name+'.ledger.json')
  before=finalize(D/(name+'.ledger.json'),rows,census);after=finalize(D/(name+'.ledger.json'),read(name+'.rows.json'),read(name+'.census.json'));assert objsha(before)==objsha(after) and after['ambiguity'][shape0]==label and render(before)==render(after) and validate(after);checks.append(dict(label=label,serialized=True,canonical_values_identical=True))
save('SERIALIZED_CONTROL_COMPLETION.json',dict(checks=checks,scientific_values_changed=False,original_primary_7_branches_already_serialized=True))
repairs=read('REPAIRS.json');repairs.append(dict(stage='post-cohort validation',kind='no_value',counted=True,issue='Primary-label fixtures used serialized rows before the cohort; toy and ambiguity fixtures had serialized authenticated state but in-memory rows/census.',fix='Complete the same real finalizer/renderer/validator routes after disk serialization. All seven supplementary branch values and rendered strings are canonically identical; no measurements were rerun or changed.',values_changed=False,proof='SERIALIZED_CONTROL_COMPLETION.json'));save('REPAIRS.json',repairs)
clock('serialized_controls_checkpoint')
