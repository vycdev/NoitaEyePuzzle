"""Verify preserved pins and task artifacts without another puzzle search."""
import sys;sys.dont_write_bytecode=True
from fcl1041_common import *
import ast
clock('closeout_validation_start');pins=read(R/'PINS1041.json')['files'][:]
for b in read(R/'BUILD1041.json')['builds']:pins +=[b['source'],b['binary']]
comparison=read(R/'COMPARISON_BUILD1041.json');pins +=[comparison['source'],comparison['binary']]
gate=read(R/'GATE_PROTOCOL1041.json')
for k in ('binary','model','source','source_law','grader','null_wrapper'):pins.append(gate[k])
for x in pins:
 assert safe(x['path']),('PROTECTED_PIN_REJECTED_WITHOUT_ACCESS',x['path'])
 assert sha(x['path'])==x['sha256']and Path(x['path']).stat().st_size==x['bytes'],('PIN_CHANGED',x['path'])
models=[G/'models/A27_order5.bin',G/'models/A30_order5.bin'];expected=read(ROOT/'results/language_naming_1013_20261104/MODELS1013.json')['models']
for a,p in zip((27,30),models):assert sha(p)==next(x['sha256']for x in expected if x['A']==a)
assert sha(G/'menu_A30.json')==read(R/'PINS1041.json')['menu']['sha256']
inventory=read(R/'GENERATED_MANIFEST1041.json')['inventory'];assert sha(inventory['path'])==inventory['sha256'];files=read(inventory['path'])
for x in files:assert sha(x['path'])==x['sha256']and Path(x['path']).stat().st_size==x['bytes'],('BULK_CHANGED',x['path'])
scripts=list((ROOT/'scripts').glob('fcl1041_*.py'))
for p in scripts:ast.parse(p.read_text())
assert read(R/'RECOUNT1041.json')['status']=='PASS'and read(R/'REGENERATION1041.json')['status']=='PASS'
assert read(R/'EYE_RUN1041.json')['fitted_calls']==0
write(R/'FINAL_CHECKS1041.json',dict(status='PASS',preserved_pins=len(pins),generated_files=len(files),generated_bytes=sum(x['bytes']for x in files),python_entrypoints=len(scripts),all_source_binary_model_menu_and_bulk_hashes_pass=True,no_new_solver_calls=True,protected_aliases_checked_before_pin_access=True))
clock('closeout_validation_complete',pins=len(pins),files=len(files),python_entrypoints=len(scripts))
