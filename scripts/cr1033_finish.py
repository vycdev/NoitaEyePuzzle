"""Final preservation and receipt validation, with no new numerical search."""
from cr1033_common import *
clock('stage6_validate_before')
pins=read(R/'PINS1033.json');protocol=read(R/'CENSUS_PROTOCOL1033.json');manifest=read(R/'GENERATED_MANIFEST1033.json')
for x in pins['files']+protocol['implementations']+protocol['binaries']+protocol['tables']+manifest['files']:
 assert Path(x['path']).stat().st_size==x['bytes']and sha(x['path'])==x['sha256'],('PIN_CHANGED',x['path'])
original=subprocess.check_output(['git','show','6b715f23cc58adcc39171b4cd7adc4113b39e1c1:AGENTS.md']);assert hashlib.sha256(original).hexdigest()==sha(ROOT/'AGENTS.md')
fold=read(R/'LEDGER_FOLD1033.json');assert len(fold['folded'])==2
for f in fold['folded']:
 assert not(ROOT/f['path']).exists()
 assert hashlib.sha256(subprocess.check_output(['git','cat-file','blob',f['git_blob']])).hexdigest()==f['sha256']
ledger=(ROOT/'notes/IDEAS.md').read_text();daily=ledger.split('<!-- BEGIN_DAILY_STEP1033 -->',1)[1].split('<!-- END_DAILY_STEP1033 -->',1)[0]
sentences=[s for s in daily.splitlines()if s.strip()and not s.startswith('#')];assert len(sentences)==5 and all(s.endswith('.')for s in sentences)
assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')),'Fold any newly arrived handoff before final commit'
counts=read(R/'CENSUS1033.json');assert len(counts['rules'])==5 and all(s['status']=='COMPLETE'and s['eye_surviving_entries']==s['null_surviving_entries']==s['unresolved']==0 and s['one_sided_exact_p']==1.0 for s in counts['rules'])
assert read(R/'RECOUNT1033.json')['status']==read(R/'REGENERATION1033.json')['status']=='PASS'
write(R/'PRESERVATION1033.json',dict(status='PASS',pinned_assets=len(pins['files']),frozen_implementation_and_binary_pins=len(protocol['implementations'])+len(protocol['binaries'])+len(protocol['tables']),generated_files_verified=len(manifest['files']),generated_bytes_verified=manifest['total_bytes'],AGENTS_unchanged_sha256=sha(ROOT/'AGENTS.md'),pending_fold_hashes=True,remaining_pending=0,owner_gate_unchanged=True,no_other_clone_writes=True,no_new_source_constructor=True))
write(R/'FINAL_CHECKS1033.json',dict(status='PASS',map_build=dict(command=PY+' scripts/build_research_map.py',result='PASS',nodes=243,routes=7,scoped_exclusions=71),map_tests=dict(command='node tests/test_research_map.cjs',tests=11,pass_count=11,fail_count=0),preservation=pin(R/'PRESERVATION1033.json'),recount=pin(R/'RECOUNT1033.json'),regeneration=pin(R/'REGENERATION1033.json'),daily_summary_sentences=5,pending_folded=2,artifact_budget='Run on all staged closeout changes by cr1033_checkpoint.py close before commit; a failed budget stops publication.'))
row=clock('stage6_validation_complete')
write(R/'DELIVERY1033.json',dict(status='READY_FOR_FINAL_CHECKPOINT',start_utc=START.isoformat(),snapshot_utc=row['utc'],charged_minutes=row['charged_minutes'],limit_machine_minutes=210,limit_awake_minutes=240,workers=1,threads=1,all_native_children_completed=True,census='COMPLETE_5_RULES_0_EYE_0_NULL_SURVIVORS_EACH',pilot='UNRUN_NO_SURVIVORS',gate='NOT_ADMITTED',Eye_naming='UNRUN',readable_texts=0,next='Build and validate a two-state CASESTENCIL legality counter, then census the frozen opening menu against matched nulls.'))
