print('STEP873 DELIVERY CHECKS',flush=True)
import sys,ast
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from core873 import *
from controls873 import check_pins
clock('delivery_checks_before')
assert not check_pins(),check_pins()
for p in D.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
for stage in ['rebuild','pilot']:
 for part in [0,1]:assert sum(1 for _ in (G/stage/f'rows{part}.jsonl').open())==512
 r=read(D/(stage.upper()+'_RECOUNT.json'));assert r['all_corners'] and r['balanced_minimum']==16
assert read(D/'BOUND_RECOUNT.json')['all_corners']
assert read(D/'EMPTY_REBUILD.json')['equal']
assert read(D/'VERDICT.json')['label']=='FAILED_CONTROL'
assert not (G/'main').exists()
for r in read(D/'GENERATED_MANIFEST.json'):
 p=ROOT/r['path'];assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],r['path']
write(D/'START.json',dict(start_utc=START,deadline_utc='2026-11-02T05:22:49+00:00',awake_cap_seconds=10800,clock='UTC elapsed, never-sleeping Mac',first_tool_UTC_recorded=True,setup_charged=True))
write(D/'DELIVERY_CHECKS.json',dict(**clock('delivery_checks_complete'),scientific_pins_unchanged=True,python_syntax_pass=True,exact_row_counts=True,all_corner_recounts=True,empty_verdict_rebuild=True,generated_manifest_checked=True,main_not_run_by_fixed_rule=True,Eye_placements_not_computed=True,strict_process_limit_deviation='RESOURCES.json',artifact_budget=dict(passed=True,staged_results_files_before_delivery_checks=47,added_bytes_before_delivery_checks=243659,largest_blob_before_delivery_checks=80007),shared_files_not_staged=True))
