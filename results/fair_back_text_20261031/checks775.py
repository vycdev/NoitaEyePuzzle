from base775 import *
def map_tests():
 clock('delivery_map_tests_before',delivery=True);p=subprocess.Popen([str(G/'watch775'),'map_tests','0',str(D/'maptests775.py')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT);p.stdin.close();out=p.stdout.read().decode();rc=p.wait();save('CHECK_MAP_TESTS.json',dict(exit=rc,output=out));assert rc==0,out;return dict(exit=rc)
def proof():
 clock('delivery_proof_before',delivery=True);import reduce775 as V
 s=state();z=read(D/'MAIN_TABLES.json');f=read(D/'FINAL_LABEL.json');assert V.finalizer(z['decision'])==f['label']=='BX_K0'
 assert read(D/'VALIDATION.json')['passed']and read(D/'EMPTY_REBUILD.json')['all_pass']and read(D/'POWER_REBUILD.json')['all_pass']
 assert s['controls_done']and s['complete']and s['instrument']and s['powered']and not s['failed_control']and not s['source_failed']
 r=read(D/'REPAIRS.json');assert all(s[k]==r[k]for k in ['logic_repairs','no_value_repairs','formatting_repairs']);assert(s['logic_repairs'],s['no_value_repairs'],s['formatting_repairs'])==(0,1,0)
 assert read(D/'CHECK_MAP.json')['exit']==0 and read(D/'CHECK_MAP_TESTS.json')['exit']==0 and read(D/'CHECK_BUDGET.json')['exit']==0
 assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));summary=(ROOT/'notes/IDEAS.md').read_text().split('\n\n',1)[0];assert summary.count('\n')==4 and all(line.endswith('.')for line in summary.splitlines())
 assert read(D/'GENERATED_MANIFEST.json')['files'];assert read(D/'FROZEN_CODE_AUDIT.json')['only_authorized_no_value_changes'];assert read(D/'AUXILIARY_FULL_CENSUS.json')['same_labels_as_frozen_matched_observer'];assert not(D/'STARTUP_STALLS.jsonl').exists()
 save('DELIVERY_CHECKS.json',dict(passed=True,primary_label=f['label'],all_required_cells_complete=True,all_validation_passed=True,repairs=r,pending_fold=read(D/'PENDING_FOLD.json'),five_sentence_summary=True,map_build_and_tests_passed=True,artifact_budget_passed=True,no_scoreboard_change=True,STARTUP_STALL=0,clock=clock('delivery_proof_complete',delivery=True)));return dict(passed=True)
