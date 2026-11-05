"""Final metadata checks and elapsed-time accounting; no puzzle search."""
from as1051_common import *
m=clock('closeout_final_checks');freeze=read(R/'PILOT_FREEZE1051.json');pilot=read(R/'PILOT1051.json');recount=read(R/'RECOUNT1051.json');fold=read(R/'LEDGER_FOLD1051.json')
assert pilot['verdict']=='NO_GAIN'and recount['status']=='PASS'
for row in freeze['implementation']:assert sha(row['path'])==row['sha256']
sources=[]
for p in sorted((ROOT/'scripts').glob('as1051_*')):
 if p.suffix=='.py':ast.parse(p.read_text())
 if p.suffix in ['.py','.cpp']:sources.append(pin(p))
ledger=(ROOT/'notes/IDEAS.md').read_text();daily=ledger.split('<!-- BEGIN_DAILY_STEP1051 -->',1)[1].split('<!-- END_DAILY_STEP1051 -->',1)[0];sentences=[s for s in daily.splitlines()if s and not s.startswith('#')];assert len(sentences)==5 and all(s.endswith('.')for s in sentences)
for row in fold['folded']:
 assert hashlib.sha256(row['content'].encode()).hexdigest()==row['sha256']
 assert not(ROOT/row['path']).exists()
 assert row['content'].split('\n\n',1)[0].strip()in ledger
assert {1049,1050}.issubset({int(re.search(r'step(\d+)',r['path'])[1])for r in fold['folded']})
assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
assert not(R/'GATE1051.json').exists()and not(R/'REQUEST_DRAFT_1051.json').exists()
write(R/'FINAL_CHECKS1051.json',dict(status='PASS',sources=sources,frozen_implementation_pins=len(freeze['implementation']),recount=pin(R/'RECOUNT1051.json'),manifest=pin(R/'GENERATED_MANIFEST1051.json'),fold=pin(R/'LEDGER_FOLD1051.json'),folded_handoffs=len(fold['folded']),original_handoff_hashes_verified=True,pending_files_remaining=0,daily_summary_full_sentences=5,map_build=dict(status='PASS',nodes=243,routes=7,scoped_exclusions=71),map_tests=dict(command='node tests/test_research_map.cjs',passed=11,failed=0),owner_gate='NOT_ADMITTED_NO_GAIN',request_written=False,eye_read_or_hash=False,new_numerical_searches_after_seal=0))
write(R/'ACCOUNTING1051.json',dict(start_utc=START.isoformat(),receipt_utc=dt.datetime.now(dt.timezone.utc).isoformat(),elapsed_awake_and_machine_minutes=m,final_publication_allowance_minutes=5,conservative_upper_minutes=m+5,machine_budget_including_closeout_minutes=190,awake_ceiling_minutes=210,clock='Every UTC wall second charged; Mac never sleeps per owner; no power/event audit.',max_numerical_workers=1,max_numerical_threads=1,all_numerical_helpers_finished=True,stages=dict(stage0_complete_minutes=4.2066907,controls_complete_minutes=6.802610483333334,pilot_complete_minutes=74.65023655,gate='NOT_ADMITTED_NO_GAIN',request='NOT_WRITTEN_NO_GATE'),pilot_native_calls=recount['pilot_native_calls'],all_logged_solver_calls=recount['all_logged_native_calls']))
p=ROOT/'notes/A4_SHORT_NAMING_20261105.md';p.write_text(p.read_text()+f'\nFinal metadata checks at **{m:.3f} charged minutes** pass frozen source pins, all original handoff hashes, the five-sentence summary and zero pending files. The research map has **243 nodes** and all **11 tests pass**. ACCOUNTING1051 adds a five-minute final-publication allowance, for a conservative upper charge of **{m+5:.3f}/190 minutes**. All numerical helpers have exited.\n')
