"""Artifact manifest, pin preservation and final delivery, without new solves."""
from m78_1038_common import *
clock('finish_before')
for p in sorted((ROOT/'scripts').glob('m78_1038_*.py')):ast.parse(p.read_text(),filename=str(p))
assert read(R/'RECOUNT1038.json')['status']==read(R/'REGENERATION1038.json')['status']=='PASS'
assert read(R/'STAGE4_1038.json')['status']=='NOT_ADMITTED'
assert read(R/'FRESHNESS1038.json')['selected_actual_use_descriptors']==[]
pins=read(R/'PINS1038.json')['files']+read(R/'PILOT_PROTOCOL1038.json')['implementations']+read(R/'SUPPLEMENTARY_PINS1038.json')['files']
for pp in read(R/'EYE_FREEZE1038.json')['protocols']:
    assert sha(pp['path'])==pp['sha256'];p=read(pp['path']);pins+=p['implementations']+p['binaries']+[p['table'],p['physical_table'],p['menu']]
for p in pins:assert sha(p['path'])==p['sha256']and Path(p['path']).stat().st_size==p['bytes'],('PIN_CHANGED',p['path'])
assert sha(G/'tables/A4_N83_A27_normal.actions')==sha(G/'tables/PAIRDIFF_N83_A27_normal.actions')==sha(G/'tables/RUNSUM_N83_A27_normal.actions')
old=subprocess.check_output(['git','show','ee2bd8c48:AGENTS.md'],cwd=ROOT);assert hashlib.sha256(old).hexdigest()==sha(ROOT/'AGENTS.md')
fold=read(R/'LEDGER_FOLD1038.json')
for f in fold['folded']:
    assert not(ROOT/f['path']).exists()
    assert hashlib.sha256(subprocess.check_output(['git','cat-file','blob',f['git_blob']],cwd=ROOT)).hexdigest()==f['sha256']
assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')),'Fold newly arrived handoff before final commit'
ledger=(ROOT/'notes/IDEAS.md').read_text();daily=ledger.split('<!-- BEGIN_DAILY_STEP1038 -->',1)[1].split('<!-- END_DAILY_STEP1038 -->',1)[0]
sentences=[s for s in daily.splitlines()if s.strip()and not s.startswith('#')];assert len(sentences)==5 and all(s.endswith('.')for s in sentences)
section=ledger.split('<!-- BEGIN_STEP1038 -->',1)[1].split('<!-- END_STEP1038 -->',1)[0]
assert len(re.findall(r'^\|2026-11-05 / Tier 1 / M78-',section,re.M))==12
for s in read(R/'CENSUS1038.json')['candidates']:assert s['eye_surviving_entries']==s['null_surviving_entries']==s['unresolved']==0 and s['one_sided_exact_p']==1.
checks=read(R/'MAP_CHECKS1038.json');assert checks['build_exit']==checks['tests_exit']==0
files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
write(R/'GENERATED_MANIFEST1038.json',dict(files=files,total_files=len(files),total_bytes=sum(p['bytes']for p in files),primary_commands=[PY+' scripts/m78_1038_stage0.py',PY+' scripts/m78_1038_checkpoint.py stage0-pins-and-books',PY+' scripts/m78_1038_proposals.py',PY+' scripts/m78_1038_checkpoint.py stage1-frozen-proposals',PY+' scripts/m78_1038_controls.py',PY+' scripts/m78_1038_pilot.py freeze',PY+' scripts/m78_1038_checkpoint.py stage2-controls-and-pilot-freeze',PY+' scripts/m78_1038_pilot.py run',PY+' scripts/m78_1038_checkpoint.py stage2-pilots-complete',PY+' scripts/m78_1038_census.py freeze',PY+' scripts/m78_1038_checkpoint.py stage3-frozen-eye-protocols',PY+' scripts/m78_1038_census.py run',PY+' scripts/m78_1038_decisions.py',PY+' scripts/m78_1038_recount.py'],regeneration_command=PY+' scripts/m78_1038_regenerate.py --output results/marathon78_1038_20261105/generated/reproduce_fresh',regeneration_note='Use an absent output directory under this task generated folder. Replays same frozen seeds and saved Stage3input; no new numerical solve or Eye hypothesis test. The already produced directory must be preserved, not overwritten.',dependencies=['Python3.12 standard library','Apple clang++ C++17','pinned1019P1 binary (copied but not run for naming)','pinned1030null C++ sources','pinned1032English normalized public books56600/56601','pinned1013/1030frozenA27menu','pinned959Eye input only afterStage3publication'],seeds='1038xxxxxx; tiny1038100000+100*model+i; suppliedsource1038110000+100*model+i; suppliedkey1038120000+100*model+i; pilotsource1038200000+100*model+j; pilotkey1038210000+100*model+j; pilotnull1038220000+100*model+4*j+i; Eyenull1038900000+4*j+i,i=0; physicalcensus1038920000+candidateindex',gate_books_used=[]))
write(R/'PRESERVATION1038.json',dict(status='PASS',pinned_records_verified=len(pins),generated_files=len(files),generated_bytes=sum(p['bytes']for p in files),AGENTS_unchanged_sha256=sha(ROOT/'AGENTS.md'),owner_gate_unchanged=True,remaining_pending=0,pending_folded=fold['count'],daily_sentences=5,proposal_rows=12,workers=1,threads=1,no_other_clone_task_writes=True,all_children_completed=True,syntax='All task Python scripts parsed',readable_recovered_texts=0))
write(R/'FINAL_CHECKS1038.json',dict(status='PASS',map=checks,recount=pin(R/'RECOUNT1038.json'),regeneration=pin(R/'REGENERATION1038.json'),preservation=pin(R/'PRESERVATION1038.json'),artifact_budget='Final staged checkpoint must run check_artifact_budget.py and git diff --cached --check before commit/push.'))
row=clock('finish_complete')
write(R/'DELIVERY1038.json',dict(status='READY_FOR_FINAL_CHECKPOINT',start_utc=START.isoformat(),snapshot_utc=row['utc'],measured_charged_minutes=row['charged_minutes'],charged_machine_minutes_including_final_git_allowance=row['charged_minutes']+2,machine_limit_minutes=200,awake_limit_minutes=240,proposals=12,scoped_new=6,kept=KEPT,kept_new=2,pilot='All4retain4/4ownroots,medianwrongconfigurationkill1.0;nullsurvivors6/5/4/6of16;3LOW_POWER',census='EachEye0/1534andnull0/1534,p1versus1/400,0caps;8,946,288roots',native_calls=92,native_packets=13300,all_root_checks=9439380,naming_calls=0,owner_gate='NOT_ADMITTED',Eye_fitted_run='UNRUN',readable_recovered_texts=0,next='Build and validate the two-state word-initial CASESTENCIL opening counter on fresh synthetic parents before any frozen Eye census.'))
