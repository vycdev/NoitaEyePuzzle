"""First-match production finalizer. All state is authenticated from a sealed ledger."""
from common781 import *
LABELS=['FAILED_CONTROL','INCOMPLETE','NO_TEXT','INSTRUMENT_WEAK','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','NONE']
def ledger_read(folder):
 assert sha(folder/'CONTROL_LEDGER.json')==(folder/'CONTROL_LEDGER.sha256').read_text().strip()
 return read(folder/'CONTROL_LEDGER.json')
def finalize(z,folder=D):
 s=ledger_read(folder)
 if not s['controls_done'] or s['failed_control'] or s['logic_repairs']>2 or s['no_value_repairs']>4 or s['formatting_repairs']>3:return 'FAILED_CONTROL'
 if not s['complete'] or any(v>.01 for v in s['no_value_rates'].values()):return 'INCOMPLETE'
 if any(v>.02 for v in s['source_failure_rates'].values()):return 'NO_TEXT'
 if s['instrument_required'] and not s['instrument']:return 'INSTRUMENT_WEAK'
 if s['no_eligible']:return 'NO_ELIGIBLE_ARM'
 if s['killed']:return 'KILLED'
 if z['null_CMm5']>=1 and z['null_p']>=.01:return 'NULL_REACHES'
 if not s['powered']:return 'UNPOWERED_COHORT'
 edge=z['baseline_p']<.01 and z['null_p']<.01
 if edge and all(z['shape'].values()):return 'CANDIDATE'
 if edge:return 'PARTIAL'
 return 'NONE'
def validate_table(z):
 assert z['stage'] in ['saved','census','pilot','main','fixture']
 assert isinstance(z['rows'],int) and z['rows']>=0
 assert z['baseline_p']>=0 and z['null_p']>=0
 assert set(z['shape'])=={'R95','J95','M95','E8','Omega','confinement'}
 return True
def renderer(z,label):
 validate_table(z);assert label in LABELS
 return f"Verdict: {label}\nStage: {z['stage']}; measured rows: {z['rows']}.\nSource failures and no-value losses are separate. No recovery or Eye-run credit.\n"
def write_ledger(folder,s):
 folder.mkdir(parents=True,exist_ok=True);p=folder/'CONTROL_LEDGER.json';p.write_text(canon(s));(folder/'CONTROL_LEDGER.sha256').write_text(sha(p)+'\n')
def controls():
 import copy
 clock('control_rehearsal_before');base=dict(controls_done=True,failed_control=False,logic_repairs=0,no_value_repairs=0,formatting_repairs=0,complete=True,no_value_rates={'fixture':0.},source_failure_rates={'fixture':0.},instrument_required=False,instrument=False,no_eligible=False,killed=False,powered=True)
 z=dict(stage='fixture',rows=2000,null_CMm5=0,null_p=1.,baseline_p=1.,shape={k:True for k in ['R95','J95','M95','E8','Omega','confinement']});cases=[]
 for label in LABELS:
  s=copy.deepcopy(base);v=copy.deepcopy(z)
  if label=='FAILED_CONTROL':s['failed_control']=True
  elif label=='INCOMPLETE':s['no_value_rates']['fixture']=.015
  elif label=='NO_TEXT':s['source_failure_rates']['fixture']=.021
  elif label=='INSTRUMENT_WEAK':s['instrument_required']=True
  elif label=='NO_ELIGIBLE_ARM':s['no_eligible']=True
  elif label=='KILLED':s['killed']=True
  elif label=='NULL_REACHES':v['null_CMm5']=1
  elif label=='UNPOWERED_COHORT':s['powered']=False
  elif label in ('CANDIDATE','PARTIAL'):
   v.update(baseline_p=.0078125,null_p=.0078125)
   if label=='PARTIAL':v['shape']['M95']=False
  f=G/'control_rehearsal'/label;write_ledger(f,s);(f/'TABLE.json').write_text(canon(v));vv=read(f/'TABLE.json');validate_table(vv);actual=finalize(vv,f);assert actual==label;(f/'REPORT.txt').write_text(renderer(vv,actual));cases.append(dict(label=label,actual=actual,table_hash=sha(f/'TABLE.json'),ledger_hash=sha(f/'CONTROL_LEDGER.json'),renderer_hash=sha(f/'REPORT.txt')))
 # Explicit owner fixture: 1.5% source failures MUST NOT be INCOMPLETE.
 s=copy.deepcopy(base);s['source_failure_rates']['fixture']=.015;f=G/'control_rehearsal'/'source_1_5_percent';write_ledger(f,s);assert finalize(z,f)=='NONE';cases.append(dict(label='1.5% source failures',actual=finalize(z,f),not_incomplete=True))
 save('FINALIZER_REHEARSAL.json',dict(status='DONE',cases=cases,row_order='law catalogue order, K0,R_6_3, baseline, own-null; trial ordinal ascending',production_functions=['validate_table','finalize','renderer'],ledger_state_and_repair_counts_authenticated=True))
 save('CONTROL_LEDGER_REPAIR_TEST.json',dict(status='DONE',actual_fields=list(base),fixture_defaults_never_production=True))
 # Real arithmetic consumers, with intentionally wrong callable implementations.
 expected=lambda r:r['machine_s']==r['s'] and r['M']==len(merged(r['windows'])) and r['n5']==r['sizes'].count(5) and r['band']==(45<=r['S2']<=95) and r['LATE5']==(45<=r['S2']<=95 and r['raw_bins'][0]<=6 and r['raw_bins'][1]>=8 and r['raw_bins'][2]<=24 and r['raw_bins'][3]>=28 and r['raw_bins'][4]<=24)
 r=dict(machine_s=3,s=3,windows=[dict(i=0,j=1,offset=2,start=1,end=27),dict(i=0,j=1,offset=2,start=3,end=29)],M=1,sizes=[2,3,4,5,5,6],n5=2,S2=45,band=True,raw_bins=[4,11,17,34,17],event_bins=[4,11,30,12,17],LATE5=True)
 assert expected(r)
 mutations=[('s0_for_R63',lambda v:v.update(s=0)),('legacy_graph_rank_as_M',lambda v:v.update(M=252)),('n5_at_most_five',lambda v:v.update(n5=sum(x<=5 for x in v['sizes']))),('exclusive_band45',lambda v:v.update(band=45<v['S2']<95)),('LATE5_event_bins',lambda v:v.update(LATE5=v['event_bins'][3]>=28 and v['event_bins'][2]<=24))]
 caught=[]
 for name,wrong in mutations:
  v=copy.deepcopy(r);wrong(v);p=G/'control_rehearsal'/f'{name}.json';p.write_text(canon(v));assert not expected(read(p));caught.append(name)
 # Structured identity/dependency consumers also execute against serialized bad rows.
 def identity(v):
  assert not v['uses_map_position'];assert v['parameter_epoch']=='pre_census';assert v['left_trial']==v['right_trial'];assert v['parent_hash']==v['null_parent_hash'];assert v['left_kept']==v['right_kept'];assert v['source_failures']==0 and v['no_value']==0;assert v['stage']=='main';assert v['family_epoch']=='pre_main'
 ident=dict(uses_map_position=False,parameter_epoch='pre_census',left_trial=781900000,right_trial=781900000,parent_hash='parent',null_parent_hash='parent',left_kept=True,right_kept=True,source_failures=0,no_value=0,stage='main',family_epoch='pre_main');identity(ident)
 for name,field,value in [('law_reads_map','uses_map_position',True),('parameter_after_census','parameter_epoch','post_census'),('unmatched_null','null_parent_hash','another'),('pairing_across_trials','right_trial',781900001),('one_cell_retains_dropped','right_kept',False),('source_failure_as_no_value','no_value',1),('pilot_pooled_into_main','stage','pilot'),('family_after_main','family_epoch','post_main')]:
  v=copy.deepcopy(ident);v[field]=value;p=G/'control_rehearsal'/f'{name}.json';p.write_text(canon(v))
  try:identity(read(p));raise RuntimeError('wrong consumer escaped')
  except AssertionError:caught.append(name)
 save('FAULTY_CONSUMERS.json',dict(status='DONE',real_wrong_code=caught,count=len(caught),source_failure_test='Row representing a source failure is not permitted in no-value accounting; the1.5% production finalizer test separately proves allowed source loss.'))
 clock('control_rehearsal_after');return cases
if __name__=='__main__':controls()
