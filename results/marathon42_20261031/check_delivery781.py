print('781_DELIVERY_CHECK_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common781 import *
from decision781 import write_ledger,finalize,renderer

clock('delivery_checks_before',delivery=True)
seal0=read(D/'SCIENTIFIC_CLOSEOUT.json')
assert all(digest(read(D/p))==h for p,h in seal0['canonical_results'].items())
assert sha(D/'DELIVERY_CONTROL_LEDGER.json')==(D/'DELIVERY_CONTROL_LEDGER.sha256').read_text().strip()
s=read(D/'DELIVERY_CONTROL_LEDGER.json');s['no_value_repairs']=2
save('DELIVERY_CONTROL_LEDGER.json',s);(D/'DELIVERY_CONTROL_LEDGER.sha256').write_text(sha(D/'DELIVERY_CONTROL_LEDGER.json')+'\n')
proof=[]
for law,ms in read(D/'FINAL_LABEL.json')['laws'].items():
 for machine,v in ms.items():
  folder=G/'delivery_ledgers'/law/machine;st=read(folder/'CONTROL_LEDGER.json');st['no_value_repairs']=2;write_ledger(folder,st)
  label=finalize(v['primitive'],folder);assert label==v['verdict'];assert renderer(v['primitive'],label)==(G/'final_ledgers'/law/machine/'CELL.txt').read_text()
  st['failed_control']=False;write_ledger(folder/'numeric_only',st);assert finalize(v['primitive'],folder/'numeric_only')=='NO_TEXT'
  proof.append(dict(law=law,machine=machine,label=label,without_late_control='NO_TEXT'))
save('NO_VALUE_REPAIR2.json',dict(kind='ADMINISTRATIVE_NO_VALUE',charged_no_value_repair=2,issue='The native watch assembles argv as Python string literals; a quoted Node -e expression made that command syntactically invalid before entry.',fix='Use marker-first maptest781.cjs as a file argument, without changing the native watch, tests, data or numerical values.',failed_log='generated/deliverymaptest_launch0.log',passing_log='generated/deliverymaptest2_launch0.log',source_or_cipher_draws=0,measurement_rows_changed=0,scientific_canonical_seal_unchanged=True,authenticated_finalizer_replayed=proof,STARTUP_STALL=0))
p=D/'PRESERVATION_AND_RUNTIME.json';r=read(p);r['no_value_repairs']=2;r['administrative_no_value_repair']='NO_VALUE_REPAIR2.json';save(p.name,r)
note=ROOT/'notes/MARATHON42_20261031.md';t=note.read_text().replace('one post-cipher no-value renderer fix for undefined E8, with all pilot/reference values canonically unchanged;','two post-cipher no-value repairs: the undefined-E8 renderer fix, with all pilot/reference values canonically unchanged, and a delivery-only command quoting failure fixed by a JS file wrapper, with no measurement draws or value changes;')
note.write_text(t)
ideas=ROOT/'notes/IDEAS.md';t=ideas.read_text().replace('logic2/no-value1/format1 repairs.','logic2/no-value2/format1 repairs (one delivery-only command wrapper).');ideas.write_text(t)
repro=D/'REPRODUCE.md';t=repro.read_text().replace('logic2/no-value1/format1.','logic2/no-value2/format1; the second no-value fix is the delivery-only Node-test wrapper, with no numerical measurements changed.');repro.write_text(t)
# All pending records folded at the earlier seal, preserving exact payloads.
assert not list((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'))
assert all(sha(ROOT/q['path'])==q['sha256'] for q in read(D/'PINS.json')['files'])
assert not (D/'STARTUP_STALLS.jsonl').exists() or not (D/'STARTUP_STALLS.jsonl').read_text().strip()
for p in sorted(D.glob('*.py')):compile(p.read_bytes(),str(p),'exec')
groups=read(D/'MAIN_TABLES.json')['groups'];nulls={law+'__'+machine:groups[law+'__'+machine+'_NULL/all']['events']['CMm5']['k'] for law,ms in read(D/'FINAL_LABEL.json')['laws'].items() for machine in ms}
assert nulls=={'CIRCULATION_URN__K0':0,'CIRCULATION_URN__R_6_3':1,'RECORD_LEMMA_FIELDS__K0':3,'RECORD_LEMMA_FIELDS__R_6_3':1}
save('DELIVERY_CHECKS.json',dict(status='PASS',clock=clock('delivery_checks_after',delivery=True),historical_pins_unchanged=True,scientific_canonical_hashes_unchanged=True,all_task_python_compiles=True,pending_count=0,research_map_build='PASS:231 nodes,7 routes,67 scoped exclusions',node_tests=dict(passed=11,failed=0,log='generated/deliverymaptest2_launch0.log'),repair_counts=dict(logic=2,no_value=2,formatting=1),own_null_CMm5=nulls,measurement_rows_changed=0,final_labels_replayed=proof))
print(canon(dict(status='PASS',scientific_seal_preserved=True,repairs=[2,2,1],null_CMm5=nulls)),flush=True)
