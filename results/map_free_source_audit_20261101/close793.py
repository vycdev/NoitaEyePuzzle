print('793_CLOSE_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *
from census793 import render as render_census
from refrain793 import render as render_refrain

def run():
 clock('close_before',delivery=True)
 for p in D.glob('*.py'):compile(p.read_bytes(),str(p),'exec')
 c=read(D/'CENSUS.json');b=read(D/'REFRAIN_CENSUS.json');a=read(D/'ANCESTRY.json');co=read(D/'ANCESTRY_CORES.json');decision=read(D/'DECISION.json')
 assert decision['label']=='CONTROL_ORDER_MISSED' and decision['flags']['late'] and not decision['flags']['failed']
 assert read(D/'REPAIRS.json')['numerical_value_changes']==0 and read(D/'REPAIRS.json')['late_control']
 assert render_census(c['groups'])==(D/'CENSUS.md').read_text() and render_refrain(b['books'])==(D/'REFRAIN_TABLE.md').read_text()
 report=(ROOT/'notes/MAP_FREE_SOURCE_AUDIT_20261101.md').read_text()
 assert (D/'CENSUS.md').read_text() in report and (D/'REFRAIN_TABLE.md').read_text() in report and (D/'ANCESTRY_TABLE.md').read_text() in report
 for law,expected in [('CIRCULATION_URN',(2037,2047)),('RECORD_LEMMA_FIELDS',(2020,2045)),('BASELINE',(21,395))]:
  assert tuple(c['groups'][law+'/all']['s'+str(s)]['terms']['largest5'] for s in [0,3])==expected
 full=read(G/'REFRAIN_CENSUS_FULL.json')
 for book in full['books']:
  old=book.pop('verified_window_hashes');current=next(x for x in b['books'] if x['book']==book['book']);copy=dict(current);path=copy.pop('verified_hashes_path');pin=copy.pop('verified_hashes_sha256')
  assert copy==book and read(D/path)==old and sha(D/path)==pin
 agg={};num=0
 for r in rows(G/'ancestry_native24_cores.jsonl'):
  key=r['stage']+'/'+r['law']+'/all';v=agg.setdefault(key,dict(sources=0,runs=0,native24_core_multilabel=collections.Counter(),first_sufficient_core=collections.Counter(),sources_with_donor24=0,donor_positions=0,total_positions=0))
  v['sources']+=1;v['runs']+=len(r['runs']);v['sources_with_donor24']+=any('donor' in x['native24_cores'] for x in r['runs'])
  for x in r['runs']:
   v['native24_core_multilabel'].update(x['native24_cores']);v['first_sufficient_core'][x['first_sufficient_core']]+=1;v['donor_positions']+=x['donor_positions'];v['total_positions']+=x['total_positions'];num+=1
 assert num==a['forbidden_runs']==6183
 assert all(v==co['groups'][k] for k,v in agg.items())
 totals=collections.Counter()
 for g in agg.values():totals.update(g['first_sufficient_core'])
 assert totals==dict(donor=6110,filler=1,**{'mixed-only':72})
 for row in read(D/'GENERATED_MANIFEST.json')['files']:assert (D/row['path']).stat().st_size==row['bytes'] and sha(D/row['path'])==row['sha256']
 native=G/'watch793';save('EXECUTABLE_MANIFEST.json',dict(path='generated/watch793',bytes=native.stat().st_size,sha256=sha(native),source_sha256=sha(D/'watch793.cpp'),scope='Task-owned compiler output; regeneration command in REPRODUCE.md. No machine benchmark.'))
 own_receipts=[dict(tag=p.name,**read(p)) for p in sorted(G.glob('*.watch.json'))]
 assert all(x['collected'] and not x['startup_stall'] and not x['capped'] and not x['cpu_error'] for x in own_receipts)
 assert read(G/'delivery_0.watch.json')['status']==0
 pins=read(D/'INPUT_ALLOWLIST.json')['files']+read(D/'SOURCE_REPLAY_FREEZE.json')['extra_input_pins']
 for pin in pins:
  if pin.get('available',True):assert sha(pin['path'])==pin['sha256']
 delivery=read(D/'DELIVERY_VALIDATION.json');delivery.update(report_sha256=sha(ROOT/'notes/MAP_FREE_SOURCE_AUDIT_20261101.md'),pending_sha256=sha(ROOT/'notes/pending/step793_IDEAS_ROWS.md'),task_code_sha256={p.name:sha(p) for p in sorted(D.glob('*.py'))},final_qualification='CONTROL_ORDER_MISSED; counts descriptive; no numerical repair or historical regrade')
 save('DELIVERY_VALIDATION.json',delivery)
 now=clock('close_after',delivery=True)
 clocks=list(rows(D/'CHECKPOINTS.jsonl'))
 def at(name):return next(x['awake_seconds'] for x in clocks if x['stage']==name)
 stages=dict(stage1=at('stage1_after'),stage2=at('stage2_after')-at('stage2_before'),stage3=at('stage3_after')-at('stage3_donor_before'),stage4_including_delivery=now['awake_seconds']-at('stage4_before'))
 if os.environ.get('STEP793_REPLAY')!='1':assert stages['stage1']<=1500 and stages['stage2']<=3000 and stages['stage3']<=3300 and stages['stage4_including_delivery']<=3000 and now['awake_seconds']<=10800
 save('FINAL_CHECKS.json',dict(status='PASS',label=decision['label'],manifest_rechecked=True,quoted_small_class_counts_checked=True,native24_core_rows=num,first_sufficient_core_totals=dict(totals),compact_refrain_numbers_unchanged=True,historical_pins_rechecked=True,prior_own_child_receipts=len(own_receipts),all_prior_collected=True,startup_stalls=0,stage_seconds=stages,awake_seconds_before_git=now['awake_seconds'],clock=now))
 print(canon(dict(label=decision['label'],core_totals=totals,stage_seconds=stages,awake_seconds=now['awake_seconds'])),flush=True)
if __name__=='__main__':run()
