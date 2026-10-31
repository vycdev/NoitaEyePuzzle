print('777_SOURCE_ORDER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from campaign777 import *
from validate777 import replay
clock('source_order_fix_before');native();arms=read(D/'MAIN_ALLOCATION.json')['cells']+REFS
# Replay the actual rejected source before calling any encoder in this process.
original=W.codec;calls=[]
def forbidden(*args,**kwargs):calls.append(True);raise AssertionError('encoder before source acceptance')
W.codec=forbidden
ss,why=prepare_sources(777100169,169,read(D/'MENU_SELECTION.json')['selected']+['K0_W1','R_6_3_W2'],collections.Counter());assert why is not None and not calls
W.codec=original
# Audit every serialized accepted source, then regenerate eight balanced full trial objects.
count=0
for s in rows(G/'pilot/sources.jsonl'):assert no24(s)is None;count+=1
rep=replay('pilot');save('SOURCE_ORDER_REPLAY.json',rep)
old=sha(D/'campaign777_before_source_order.py');new=sha(D/'campaign777.py');r=read(D/'REPAIRS.json');r['no_value_repairs']+=1;r['events'].append(dict(kind='post_stage5_no_value',number=r['no_value_repairs'],description='Source acceptance ordering corrected: all required sources now screened before any encoder. The rejected pilot trial777100169 was previously discovered at its last reference source, after4 arm encodes; all its packets were excluded from every measured cell. Accepted values unchanged, no statistical rule/source/seed/law changed.',accepted_source_audits=count,replayed_trials=8,old_campaign_sha256=old,new_campaign_sha256=new,wrong_value=False));save('REPAIRS.json',r);st=state();st['no_value_repairs']=r['no_value_repairs'];seal(st)
save('SOURCE_ORDER_BOOKKEEPING.json',dict(passed=True,old_campaign_hash=old,new_campaign_hash=new,actual_failed_source_replayed_before_any_encoder=True,encoder_calls_on_rejection=len(calls),accepted_sources_checked=count,accepted_object_replay='SOURCE_ORDER_REPLAY.json',all_accepted_values_identical=True,explicit_scope='Timing/order repair after first Stage5; original discarded attempted encodes acknowledged, not relabelled as prechecked. No wrong measured value or fresh redraw needed.',sealed_repair_count=st['no_value_repairs']))
# A measured F1 source-only timing supplements the pilot, which has no F1 cell.
timer=time.monotonic()
for i in range(16):q=B.make_source(777045000+i,i,'F1');assert no24(q)is None
f1per=(time.monotonic()-timer)/16;a=read(D/'MAIN_ALLOCATION.json');p=read(D/'PILOT_TIMING.json');c=p['components'];orig=sum(v for k,v in p['expected'].items()if not k.endswith('_NULL'));null=sum(v for k,v in p['expected'].items()if k.endswith('_NULL'));forecast=dict(source_BACK3=a['n']*c['source_BACK3']/256,source_W1=a['n']*c['source_W1']/256,source_W2=a['n']*c['source_W2']/256,source_F1=a['n']*f1per,codec=(len(a['cells'])+len(a['refs']))*a['n']*c['codec']/orig,counter=(len(a['cells'])+len(a['refs']))*a['n']*c['counter']/orig,null_channel=len(a['cells'])*a['nulln']*c['null']/null,null_counter=len(a['cells'])*a['nulln']*c['null_counter']/null)
a['component_forecast_seconds']=forecast;a['initial_count_scaled_forecast_seconds']=a['forecast_seconds'];a['forecast_seconds']=sum(forecast.values());a['source_F1_measured_seconds_per_block']=f1per;a['all_cohorts_kept_under_available_time']=a['forecast_seconds']<12900-clock('main_source_forecast')['awake_seconds']-1200;assert a['all_cohorts_kept_under_available_time'];save('MAIN_ALLOCATION.json',a)
save('PRE_MAIN_SEAL.json',dict(code={p.name:sha(p)for p in D.iterdir()if p.suffix in['.py','.cpp','.cjs']},repair_hash=sha(D/'SOURCE_ORDER_BOOKKEEPING.json'),ledger_hash=sha(D/'CONTROL_LEDGER.json'),allocation_hash=sha(D/'MAIN_ALLOCATION.json')))
checkpoint('source_order',passed=True,forecast_seconds=a['forecast_seconds'])
