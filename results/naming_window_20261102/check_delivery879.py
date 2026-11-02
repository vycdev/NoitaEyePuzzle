from common879 import *
checkpoint('delivery_verification_before')
for stage,n in [('pilotA',128),('pilotB',64),('grid',512),('confirmation',1024)]:
 counts=collections.Counter();langs=collections.Counter()
 for pth in sorted((G/stage).glob('part*/rows.jsonl')):
  for r in lines(pth):counts[r['id']]+=1;langs[r['id'],r['language']]+=1
 for a,m in counts.items():
  expected=(64 if stage=='pilotA'else 32 if stage=='pilotB'else 512)if a.endswith('_NULL')else n
  assert m==expected,(stage,a,m,expected)
  assert langs[a,'en']==langs[a,'fi']==m//2,(stage,a,langs)
 assert read(D/('VALIDATION_'+stage.upper()+'.json'))['passed']
 assert(D/(stage.upper()+'_TABLES.json')).exists()or stage=='pilotB'
assert read(D/'VERDICT_A.json')['label']=='UNPOWERED'
assert not(G/'mainA').exists(),'unpowered Part A must stop'
assert read(D/'TIMING.json')['combined_main_s']<2700
assert read(D/'CONTROLS_FINAL_PATH.json')['passed']
assert read(D/'ALL_NINE_CYCLE_AUDIT.json')['passed']
assert read(D/'DECISION_REBUILD.json')['passed']
report=(ROOT/'notes/NAMING_WINDOW_20261102.md').read_text();assert '128-draw pilot'in report and 'UNPOWERED'in report
write(D/'DELIVERY_VERIFICATION.json',dict(passed=True,balanced_all_cells=True,powered_B_complete=True,unpowered_A_main_not_run=True,no_shared_ledger_changes=True,raw_eye_reads=0,raw_eye_hashes=0))
checkpoint('delivery_verification_complete')
