print('781_DELIVERY_CLOSE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common781 import *
from decision781 import write_ledger,finalize,renderer

clock('delivery_close_before',delivery=True)
# Formatting repair2 removes one surplus ledger EOF blank line found by Git's
# whitespace check. It has no scientific value or human claim change.
p=ROOT/'notes/IDEAS.md';s=p.read_text().replace('logic2/no-value2/format1 repairs','logic2/no-value2/format2 repairs');p.write_text(s.rstrip()+'\n')
q=read(D/'DELIVERY_CONTROL_LEDGER.json');q['formatting_repairs']=2;save('DELIVERY_CONTROL_LEDGER.json',q);(D/'DELIVERY_CONTROL_LEDGER.sha256').write_text(sha(D/'DELIVERY_CONTROL_LEDGER.json')+'\n')
checks=[]
for law,ms in read(D/'FINAL_LABEL.json')['laws'].items():
 for machine,z in ms.items():
  folder=G/'delivery_ledgers'/law/machine;s=read(folder/'CONTROL_LEDGER.json');s['formatting_repairs']=2;write_ledger(folder,s);label=finalize(z['primitive'],folder);assert label==z['verdict'];assert renderer(z['primitive'],label)==(G/'final_ledgers'/law/machine/'CELL.txt').read_text()
  s['failed_control']=False;write_ledger(folder/'numeric_only',s);assert finalize(z['primitive'],folder/'numeric_only')=='NO_TEXT'
  checks.append(dict(law=law,machine=machine,formal=label,source_only='NO_TEXT',renderer_identical=True))
save('FORMAT_REPAIR2.json',dict(kind='FORMATTING_ONLY',issue='One extra blank line at notes/IDEAS.md EOF flagged by git diff --check.',fix='Remove surplus EOF blank line; count this as formatting repair2.',scientific_values_unchanged=True,finalizer_replayed=checks))
for name in ['DELIVERY_CHECKS.json','PRESERVATION_AND_RUNTIME.json']:
 x=read(D/name)
 if name=='DELIVERY_CHECKS.json':x['repair_counts']['formatting']=2
 else:x['formatting_repairs']=2
 save(name,x)
p=ROOT/'notes/MARATHON42_20261031.md';s=p.read_text().replace('one formatting-only JSON compaction, with canonical values, finalizer labels and renderers proved identical in FORMAT_REPAIR1.json.','two formatting-only repairs: JSON compaction and removal of a surplus ledger EOF blank line; canonical values, finalizer labels and renderers are proved identical in FORMAT_REPAIR1.json and FORMAT_REPAIR2.json.');p.write_text(s)
p=D/'REPRODUCE.md';s=p.read_text().replace('logic2/no-value2/format1;','logic2/no-value2/format2;').replace('with formatting-repair count1.','with formatting-repair count1, followed by count2 for the ledger EOF whitespace correction.');p.write_text(s)
closed=read(D/'SCIENTIFIC_CLOSEOUT.json');assert all(digest(read(D/n))==h for n,h in closed['canonical_results'].items())
manifest=read(D/'GENERATED_MANIFEST.json');removed=[q for q in manifest['files'] if 'delivery_ledgers' in pathlib.Path(q['path']).parts];manifest['files']=[q for q in manifest['files'] if 'delivery_ledgers' not in pathlib.Path(q['path']).parts]
for q in manifest['files']:
 p=D/q['path'];assert p.stat().st_size==q['bytes'];h=hashlib.sha256()
 with p.open('rb') as f:
  while b:=f.read(1048576):h.update(b)
 assert h.hexdigest()==q['sha256'],q['path']
manifest['total_bytes']=sum(q['bytes'] for q in manifest['files']);(D/'GENERATED_MANIFEST.json').write_text(canon(manifest)+'\n')
save('MANIFEST_SCOPE_CORRECTION.json',dict(kind='BOOKKEEPING_ONLY',issue='The first scientific manifest also listed mutable delivery-only ledgers. Those administrative copies changed when their repair counters were updated.',fix='Exclude delivery_ledgers from the immutable scientific manifest; independently stream and verify every retained byte hash.',removed_administrative_paths=[q['path'] for q in removed],scientific_files_verified=len(manifest['files']),scientific_values_changed=False,scientific_seal_unchanged=True,charged_logic_repairs_unchanged=2))
save('DELIVERY_READY.json',dict(clock=clock('delivery_ready',delivery=True),formal='FAILED_CONTROL',source_rule='NO_TEXT',full_main_complete=True,STARTUP_STALL=0,repairs=dict(logic=2,no_value=2,formatting=2),scientific_seal_unchanged=True,pending_rows_folded=2,map_tests_passed=11,artifact_budget='PASS before final small delivery metadata additions; final staged check follows',no_eye_run=True,no_score_change=True,delivery='Ready for commit and push; success is verified by Git after this receipt.'))
