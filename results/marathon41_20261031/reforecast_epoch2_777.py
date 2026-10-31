print('777_REFORECAST_EPOCH2_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from campaign777 import *
clock('epoch2_component_forecast_before');a=read(D/'MAIN_ALLOCATION.json');p=read(D/'PILOT_TIMING.json');old=read(G/'retired_epoch1/receipts/MAIN_ALLOCATION.json');c=p['components'];orig=sum(v for k,v in p['expected'].items()if not k.endswith('_NULL'));null=sum(v for k,v in p['expected'].items()if k.endswith('_NULL'));f1per=old['source_F1_measured_seconds_per_block']
def forecast(a):
 n=a['n'];refs=a['refs'];v=dict(source_BACK3=n*c['source_BACK3']/256 if a['cells']else 0,source_W1=n*c['source_W1']/256 if'K0_W1'in refs else 0,source_W2=n*c['source_W2']/256 if'R_6_3_W2'in refs else 0,source_F1=n*f1per if'K0_F1'in refs else 0,codec=(len(a['cells'])+len(refs))*n*c['codec']/orig,counter=(len(a['cells'])+len(refs))*n*c['counter']/orig,null_channel=len(a['cells'])*a['nulln']*c['null']/null,null_counter=len(a['cells'])*a['nulln']*c['null_counter']/null,key_and_table_allowance=180)
 return v
available=12900-clock('epoch2_budget_check')['awake_seconds']-1200
if sum(forecast(a).values())>available and len(a['cells'])>1:a['cells']=a['cells'][:1];a['shrink'].append('one cell only, measured component time')
if sum(forecast(a).values())>available and'K0_F1'in a['refs']:a['refs'].remove('K0_F1');a['shrink'].append('K0_F1 NOT_RUN, measured component time')
if sum(forecast(a).values())>available:
 a.update(n=2048,nulln=1024);a['shrink'].append('2048 primaries/proportional nulls, measured component time');pw=power(2048,1024);st=state();st['powered']=pw['powered'];seal(st)
a['component_forecast_seconds']=forecast(a);a['initial_count_scaled_forecast_seconds']=a['forecast_seconds'];a['forecast_seconds']=sum(a['component_forecast_seconds'].values());a['available_before_validation_delivery']=available;a['all_cohorts_kept_under_available_time']=a['forecast_seconds']<=available;assert a['all_cohorts_kept_under_available_time'];a['source_F1_measured_seconds_per_block']=f1per;a['epoch']=2;save('MAIN_ALLOCATION.json',a)
save('EPOCH2_PRE_MAIN_SEAL.json',dict(code={p.name:sha(p)for p in D.iterdir()if p.suffix in['.py','.cpp','.cjs']},allocation_hash=sha(D/'MAIN_ALLOCATION.json'),ledger_hash=sha(D/'CONTROL_LEDGER.json'),CLOCK=clock('epoch2_pre_main_seal'),retired_epoch1_credit=0));print('EPOCH2_ALLOCATION',canon(a),flush=True)
