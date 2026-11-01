"""Administrative sole freeze; static proof/code/accounting only."""
import hashlib
import json
import subprocess
from runtime import ROOT,START,entry,clock,write,digest
from accounting_check import inspect

INPUTS=['AGENTS.md','notes/MARATHON49_20261101.md','results/marathon49_20261101/PROPOSALS.md',
 'notes/DECK_DISCREPANCY.md','notes/ISOMORPH_PRESERVATION_THEORY_20261029.md',
 'notes/SINGLE_REGISTER_COMMUTATION_20261030.md','notes/RUN13_OFFSET_FLOOR_THEORY_20261030.md',
 'notes/MARATHON25_TWO_SIDED_RETURNS_20261030.md','notes/IDEAS.md','data/research-map.json',
 'results/key_selected_return_20261031/boot754.py','scripts/check_artifact_budget.py']

if __name__=='__main__':
    entry();clock('freeze:before');assert not (ROOT/'FREEZE.json').exists()
    assert (ROOT/'boot754.py').read_bytes()==(ROOT.parents[1]/INPUTS[-2]).read_bytes()
    static=inspect();write(ROOT/'ACCOUNTING_STATIC.json',static)
    inputs=[]
    for name in INPUTS:
        path=ROOT.parents[1]/name;data=path.read_bytes()
        blob=subprocess.check_output(['git','rev-parse','HEAD:'+name],cwd=ROOT.parents[1]).decode().strip()
        inputs.append({'path':name,'blob':blob,**digest(data)})
    sources={p.name:digest(p.read_bytes()) for p in sorted(ROOT.iterdir()) if p.suffix in ('.py','.md')}
    head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT.parents[1]).decode().strip()
    result={'start_utc':START,'freeze_utc':clock('freeze:checkpoint'),'head_before':head,
       'paper_within_45min':True,'science_outcomes_before_freeze':False,'sources':sources,'inputs':inputs,
       'six_actual':['cold_a','cold_b','mutant1','mutant2','main_a','main_b'],
       'eight_additional_equivalents':'FUNDED_UNUSED','initial_authorization':static['pre_science_14'],
       'pre_main_required':static['pre_main_16'],'static_corrections':['graph bound splits1008point/1008dual before sole freeze'],
       'gate':'ANY required failure stops dependent science unchanged; no retries/repair/reseal',
       'cadence':'COMPLETED852/NEXT_DUE857 overdue; no automatic renewal'}
    write(ROOT/'FREEZE.json',result);print(json.dumps({'freeze_utc':result['freeze_utc'],'static':static['status'],'source_files':len(sources)}))
