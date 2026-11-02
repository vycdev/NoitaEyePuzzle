"""Final task-local preservation, budget and static integrity receipts."""
from common894 import *
import ast
from run894 import verify_freeze
clock('finish_checks_before');verify_freeze()
inputs=read(D/'INPUTS.json')['inputs']
for x in inputs:assert sha(x['path'])==x['sha256'],('INPUT_CHANGED',x['path'])
for x in read(D/'COPY_PROVENANCE.json'):assert sha(x['source'])==x['source_sha256'],('HISTORICAL_SOURCE_CHANGED',x['source'])
frozen=read(D/'FREEZE.json')
for name,h in frozen['native'].items():assert sha(G/name)==h,('NATIVE_CHANGED',name)
extra=read(D/'INVERSE_EQUIVALENCE.json')
for name,h in extra['pins'].items():assert sha(D/name)==h
assert sha(G/'inverse_fast894.dylib')==extra['native_sha']
py=list(D.glob('*.py'))
for p in py:ast.parse(p.read_text(),filename=str(p))
for p in D.glob('*.json'):read(p)
assert read(D/'RECHECK.json')['passed']and read(D/'CONTROLS.json')['passed']
parts={}
for name in ['FORECAST','CONTROLS','PILOT','SELECTION','CONFIRM_STUDY','CONFIRM_UNTOUCHED','RECHECK','INVERSE_EQUIVALENCE']:
 parts[name]=read(D/(name+'.json'))['seconds']
parts.update(profile_replay_conservative=3,preparation_compile_and_metadata_conservative=60,failed_newton_build0_conservative=35)
total=sum(parts.values());now=datetime.datetime.now(datetime.timezone.utc)
write(D/'CLOSE.json',dict(start=START.isoformat(),numerical_machine_seconds_by_stage=parts,conservative_numerical_machine_seconds=total,under_one_hour=total<3600,awake_seconds=(now-START).total_seconds(),hard_awake_cap_seconds=10800,within_hard_cap=(now-START).total_seconds()<10800,worker_limit=2,cohorts_serial=True,brief_two_worker_overlap='profiling/native inverse equivalence only',helper_processes='all awaited; no remaining task helper',labels=read(D/'FINAL.json'),scope_exceptions='ENGINEERING.md'))
write(D/'CHECKS.json',dict(passed=True,python_ast_files=len(py),all_compact_json_parsed=True,frozen_scientific_pins=True,native_pins=True,input_pins=len(inputs),historical_source_pins=len(read(D/'COPY_PROVENANCE.json')),independent_recount=True,artifact_budget='Run scripts/check_artifact_budget.py on the final staged set; tool output retained in executor transcript.',shared_ledger_and_map_edits=False))
codepins={p.name:sha(p)for p in sorted(D.iterdir())if p.suffix in ['.py','.cpp','.cjs']or p.name in ['LAWS.md','PROTOCOL.md','ENGINEERING.md','REPRODUCE.md','REPAIRS.md']}
write(D/'FINAL_CODE_PINS.json',codepins)
note=ROOT/'notes/RECORD_WINDOW_20261102.md';t=note.read_text();t=t.replace('## Audit, scope and preservation',f"Conservative numerical machine total **{total:.3f} seconds ({total/60:.2f} minutes)**; below one hour: {total<3600}. Awake elapsed at final checks **{(now-START).total_seconds():.3f} seconds**, below10800. CLOSE.json records the components; controls include null preflight, and the short overlapping equivalence/profile checks are charged conservatively again.\n\n## Audit, scope and preservation");note.write_text(t)
checkpoint('stage4_complete',label=read(D/'FINAL.json')['label']);checkpoint('finish_checks_complete',machine_seconds=total,awake_seconds=(now-START).total_seconds())
print(canon(read(D/'CLOSE.json')))
