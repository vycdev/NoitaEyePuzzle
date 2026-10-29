"""Compact final receipts; traverse only this task's own generated files."""
from model import *
import hashlib,subprocess,sys,shutil
elapsed=clock('before_stage4_closeout')
r=json.loads(ROOT.joinpath('N11_RESULT.json').read_text());audit=json.loads(ROOT.joinpath('AUDIT.json').read_text());items=json.loads(ROOT.joinpath('N11_INPUT_SEALS.json').read_text())['manifest'];null=[]
for item in items:
 if item['kind']!='independent_keys':continue
 p=json.loads(ROOT.joinpath(item['input']).read_text());null.append({'id':item['id'],'distinct_initial_labels':len({row[0] for row in p['ciphertext']}),'violates_shared_first_letter':len({row[0] for row in p['ciphertext']})>1})
assert all(x['violates_shared_first_letter'] for x in null)
summary={'reading':'FAIL at N=11','rungs':[{'N':11,'recoveries':0,'plants':4,'null_witnesses':0,'nulls':8,'plant_status':'4 UNKNOWN','null_status':'4 INFEASIBLE, 4 UNKNOWN'},{'N':17,'status':'NOT_RUN_first_rung_failed'},{'N':29,'status':'NOT_RUN_first_rung_failed'},{'N':83,'status':'FORECAST_ONLY_no_recovery_run'}],
 'controls':'PASS implementation/known-text/source witnesses; same-source common wrong key and no-added-edit are positives',
 'total_native_pilot_solve_seconds':sum(x['solve_seconds'] for x in r['rows']),'total_pilot_build_seconds':sum(x['build_seconds'] for x in r['rows']),
 'class_partition_bits':[{'N':11,'bits':math.log2(7)},{'N':17,'bits':math.log2(55)},{'N':29,'bits':math.log2(15504)},{'N':83,'A':27,'bits':math.log2(math.comb(56,14))},{'N':83,'A':30,'bits':math.log2(math.comb(53,11))}],
 'planted_equivalence_lower_bounds':audit['equivalence_rows'],'full_equivalence_class_sizes':'UNKNOWN','independent_key_null_opening_diagnostics':null,
 'readable_text_recovered':False,'Eye_reads_hashes_fits':0,'owner_gate_credit':0,'research_closeout_awake_seconds':elapsed,'cap_awake_seconds':12600,
 'interpretation':'False hard equality premise corrected; practical recovery failure, not family exclusion. Parameter/Bell counts are support/capacity heuristics, not independent bits.'}
save('SUMMARY.json',summary)
repo=ROOT.parent.parent
pins=[]
for rel in ['AGENTS.md','notes/DIFFERENTIAL_REJOIN_20261029.md','notes/DIFFERENTIAL_INFORMATION_REDTEAM_20261029.md','notes/TC_LATE_ONSET_20261029.md','scripts/check_artifact_budget.py']:
 b=repo.joinpath(rel).read_bytes();pins.append({'path':rel,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
save('PROVENANCE.json',{'repository_base':subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip(),'python':sys.version,'ortools':__import__('ortools').__version__,'node':subprocess.check_output(['node','--version'],text=True).strip(),'workers':1,'threads':1,'subagents':0,'downloads_installs':0,'source_and_dependency_pins':'COUNT_INPUT_PINS.json','read_notes_and_instruction_pins':pins,
 'owned_paths':['notes/DIFFERENTIAL_CRIB_SOLVER_20261029.md','notes/pending/step142_IDEAS_ROWS.md','results/differential_crib_solver_20261029/'],
 'deviations':['Initial filename-only discovery was broader than exact-path rule; no scratch/private/raw target contents opened or hashed.','An overlap grep surfaced a pre-existing known-plaintext ledger row; it was not used and no step123 artifact was opened.','Login shell did not resolve python; corrected to explicit owner venv before scientific computation.','Initial Python bytecode cache was task-local but outside generated; moved into generated/cache and subsequent calls disabled bytecode writes.','The reduced source is a declared anonymous structural-support abstraction, not the exact natural-book prior.','Requested same-source common wrong key and no-added-edit packets are in-model positives, not negative existential controls.']})
manifest=[]
for path in sorted(ROOT.joinpath('generated').rglob('*')):
 if not path.is_file() or any(x in {'cache','tmp'} for x in path.relative_to(ROOT/'generated').parts):continue
 b=path.read_bytes();manifest.append({'path':str(path.relative_to(ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
save('GENERATED_MANIFEST.json',{'files':manifest,'total_bytes':sum(x['bytes'] for x in manifest),'excluded':'Task-local transient cache/tmp files; no historical generated paths traversed.','regeneration':'REPRODUCE.md; replay_inputs.py regenerates12pilot inputs exactly; count_packet.cjs regenerates4full-size count packets.'})
clock('stage4_report_and_receipts_checkpoint')
print(json.dumps({'reading':summary['reading'],'pilot_solve_seconds':summary['total_native_pilot_solve_seconds'],'generated_files':len(manifest),'generated_bytes':sum(x['bytes'] for x in manifest),'awake_seconds':elapsed,'null_opening_diagnostics':null}))
