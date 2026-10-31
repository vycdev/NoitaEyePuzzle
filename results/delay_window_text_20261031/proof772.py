print('772_DELIVERY_PROOF_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from base772 import *
import reduce772 as V,close772 as Q
clock('delivery_proof_before',delivery=True)
s=state();r=read(D/'REPAIRS.json');v=read(D/'VALIDATION.json');z=read(D/'MAIN_TABLES.json');f=read(D/'FINAL_LABEL.json')
assert s['source_failed'] and not s['failed_control'] and s['complete']
assert V.finalizer(z['decision'])==f['label']=='NO_SOURCE'
assert not v['passed'] and v['all_other_required_checks_passed']
for k in ['no_value_repairs','logic_repairs','formatting_repairs']:assert s[k]==r[k]==v['repairs'][k]
assert(s['no_value_repairs'],s['logic_repairs'],s['formatting_repairs'])==(2,0,1)
assert read(D/'PINNED_SCOPE_VALIDATION.json')['passed'] and read(D/'INDEPENDENT_ADDED_TIES_AND_CYCLES.json')['all_pass']
assert read(D/'FROZEN_CODE_AUDIT.json')['only_authorized_no_value_fixes']
assert read(D/'GLOBAL_SOURCE_SCOPE_AUDIT.json')['global_violations']==15
assert V.renderer(z,f['label'])==(D/'MAIN_TABLES.md').read_text()
tables=read(D/'NOTE_FORMAT_REPAIR.json')['numeric_table_hashes'];assert all(sha(D/n)==h for n,h in tables.items())
raw=read(D/'NO_VALUE_FIX2_REPLAY.json')
# The repair receipt authenticates the six raw file hashes in REPAIRS.
rawhashes=r['postcohort_no_value'][1]['raw_file_hashes'];assert all(sha(G/n)==h for n,h in rawhashes.items())
note=(ROOT/'notes/DELAY_WINDOW_TEXT_20261031.md').read_text();start=note.index('|R63_B3 versus|');end=note.index('Fresh K0W1',start);block=note[start:end].strip();assert '\n\n'not in block and len(block.splitlines())==22
assert 'the consistent suffix of a source window'in note and 'Overall validation **fails'in note
assert (ROOT/'notes/IDEAS.md').read_text().split('\n\n',1)[0].count('\n')==4
assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
assert read(D/'CHECK_BUILD_RESEARCH_MAP.json')['exit']==0
mt=read(G/'map_tests.watch.json');assert mt['exit']==0 and not mt['capped'] and not mt['stalled']
watch={p.stem:read(p)for p in sorted(G.glob('*.watch.json'))};stalls=list(rows(D/'STARTUP_STALLS.jsonl'))if(D/'STARTUP_STALLS.jsonl').exists()else[];assert not stalls
save('DELIVERY_CHECKS.json',dict(primary_label=f['label'],source_failure_retained=True,all_other_required_checks_passed=True,raw_six_file_hashes_unchanged=rawhashes,numeric_table_hashes_unchanged=tables,actual_sealed_control_state=s,finalizer_and_renderer_match=True,comparison_table_rows=22,ledger_five_sentences=True,pending_fold=read(D/'PENDING_FOLD.json'),map_build_passed=True,map_tests=11,map_test_watch=mt,watch_receipts=watch,startup_stalls=stalls,late_descriptive_endpoint_audit='TIME_LIMIT after200seconds; no table and no zero; zero decision weight',clock=clock('delivery_checks_complete',delivery=True)))
checkpoint('delivery_proof');Q.manifest()
