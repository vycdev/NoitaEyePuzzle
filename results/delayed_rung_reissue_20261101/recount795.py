"""Independent post-seal recount, including null fields and true rendered rows."""
print('795_RECOUNT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common795 import *
from verdict795 import finalize,render,independent_validate,seal
clock('stage5_independent_recount_before')
rs=read('GRADED_ROWS.json');out=read('FINAL_LABEL.json');state=read('FINAL_STATE.json');raw=read('MAIN_ROWS_UNGRADED.json');sealed=read('MAIN_OUTPUT_SEAL.json');assert objsha(raw)==sealed['row_sha'];assert len(rs)==24 and len({x['tag'] for x in rs})==24
table={}
for line in (D/'TABLES.md').read_text().splitlines():
 if line.startswith('|I|') or line.startswith('|R|'):table[line[1]]=line.strip('|').split('|')
rowtable={}
for line in (D/'ROW_TABLE.md').read_text().splitlines()[2:]:
 fields=line.strip('|').split('|');rowtable[int(fields[0])]=fields
counts={}
for family in ['I','R']:
 originals=[x for x in rs if x['family']==family and x['role']=='main'];nulls=[x for x in rs if x['family']==family and x['role']=='null'];assert len(originals)==8 and len(nulls)==4
 hits=[x for x in originals if x['status']=='FOUND'];events=[x['event_cpu'] for x in hits];nfound=len(hits);label='ROUTE' if nfound>5 else 'WALL' if nfound<2 else 'MIDDLE';v=out['families'][family]
 count=dict(n=8,found=nfound,capped=sum(x['status']=='CAP' for x in originals),missing=0,plant=sum(x.get('plant_equivalent') is True for x in hits),rival=sum(x.get('plant_equivalent') is False for x in hits),null_n=4,null_found=sum(x['status']=='FOUND' for x in nulls),null_capped=sum(x['status']=='CAP' for x in nulls),null_unsat=sum(x['status']=='UNSAT' for x in nulls),inclusive_cpu=sum(x['consumed_cpu'] for x in originals+nulls))
 assert label==v['label'] and all(v[k]==val for k,val in count.items()) and v['event_cpu']==events
 parsed=table[family];assert parsed[1]==label
 assert list(map(int,parsed[2:10]))==[count[k] for k in ['n','found','capped','missing','plant','rival','null_n','null_found']];assert abs(float(parsed[10])-count['inclusive_cpu'])<1e-6
 censored={x['tag']:x for x in v['censoring']}
 for r in originals+nulls:
  assert r['cap_cpu']==(180 if r['role']=='main' else 30)
  watch=read(f"generated/{r['tag']}_unknown_0.watch.json");assert watch['collected'] and watch['cpu_seconds']==r['consumed_cpu'] and not watch['startup_stall'] and not watch['cpu_error']
  if r['role']=='main':assert censored[r['tag']]['right_censored']==r['capped'] and censored[r['tag']]['endpoint_cpu']==(r['event_cpu'] if r['status']=='FOUND' else 180)
  fields=rowtable[r['tag']];assert fields[1:4]==[family,r['role'],r['status']];assert abs(float(fields[5])-r['consumed_cpu'])<1e-6
  assert (fields[4]=='—')==(r['event_cpu'] is None)
  if r['event_cpu'] is not None:assert abs(float(fields[4])-r['event_cpu'])<1e-6
 counts[family]=dict(label=label,**count)
clocks=[json.loads(x) for x in (D/'CLOCK.jsonl').read_text().splitlines()];at={x['stage']:x['awake_seconds'] for x in clocks}
assert at['stage1_checkpoint']<at['stage1_node_checkpoint']<at['stage2_checkpoint']<at['final_input_guard_freeze']<at['stage3_pilot_before']<at['stage3_pilot_checkpoint']<at['stage4_main_before']<at['stage4_main_checkpoint']<at['stage5_validation_checkpoint']
assert at['stage1_node_checkpoint']<35*60 and at['stage2_checkpoint']-at['stage2_before']<20*60 and at['stage3_pilot_checkpoint']-at['stage3_pilot_before']<15*60 and at['stage4_main_checkpoint']-at['stage4_main_before']<60*60
rig=read('RIG_ROWS.json');assert sum(x['status']=='FOUND' for x in rig)==sum(x['status']=='UNSAT' for x in rig)==2
new=G/'independent_rebuild';assert not new.exists();new.mkdir();seal('generated/independent_rebuild/state.json',state);save('generated/independent_rebuild/rows.json',rs);rebuilt=finalize('generated/independent_rebuild/state.json','generated/independent_rebuild/rows.json');assert objsha(rebuilt)==objsha(out);text=render(rebuilt);assert text==(D/'TABLES.md').read_text();independent_validate(rebuilt,'generated/independent_rebuild/state.json','generated/independent_rebuild/rows.json',text)
save('INDEPENDENT_RECOUNT.json',dict(pass_=True,counts=counts,all_24_row_table_numbers=True,null_counts_independently_recounted=True,event_and_censoring_endpoints_verified=True,per_row_wait4_cpu_verified=True,control_order_verified=True,all_stage_budgets_verified=True,second_empty_storage_rebuild=True,clock=clock('stage5_independent_recount_checkpoint')))
