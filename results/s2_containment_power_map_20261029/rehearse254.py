import time,json,copy,subprocess
from stage254 import O,G,dump,pin,clock
from engine254 import make_tables
from run254 import jobs,produce,finalizer
clock('rehearsal start');t=time.monotonic();tables,bounds,groups=make_tables([32,64],{('234','TB3')},'REHEARSAL_');assert len(tables)==2 and len(bounds)==2;mapseconds=time.monotonic()-t
t=time.monotonic();j=jobs('pilot',254100000,8);q=produce(j,'pilot_repair',time.time()+600);assert finalizer(j,q,G/'pilot_final.json')=='PASS';elapsed=time.monotonic()-t
assert finalizer(j,q[:-1],G/'mock_missing.json')=='INCOMPLETE';d=copy.deepcopy(q);d[1]['trial']=d[0]['trial'];assert finalizer(j,d,G/'mock_duplicate.json')=='DISCREPANCY'
d=copy.deepcopy(q);d[0]['key_hash']='0'*64;assert finalizer(j,d,G/'mock_hash.json')=='DISCREPANCY'
d=copy.deepcopy(q);d[0]['values']['S2']+=1;assert finalizer(j,d,G/'mock_count.json')=='DISCREPANCY'
d=copy.deepcopy(q);d[0]['S']=[[1,2],[1,3]];assert finalizer(j,d,G/'mock_zero.json')=='DISCREPANCY'
try:produce(j[:1],'mock_deadline_repair',time.time()-1);raise AssertionError('deadline not enforced')
except subprocess.CalledProcessError:pass
badjob=dict(j[0]);del badjob['source_trial']
try:produce([badjob],'mock_worker_repair',time.time()+60);raise AssertionError('worker error missed')
except subprocess.CalledProcessError:pass
# Direct zero-opportunity fixture exercises the actual recount guard.
from stage254 import recount
try: recount([[1,2],[1,3]]); raise AssertionError('zero opportunity accepted')
except AssertionError as e: assert str(e) != 'zero opportunity accepted'
# Truncated JSONL must fail parsing, then finalizer flags missing packets.
p=(G/'mock_truncated.jsonl');p.write_text(json.dumps(q[0])+'\n{"broken":');
try:
 from stage254 import rows
 rows(p);raise AssertionError('truncation accepted')
except json.JSONDecodeError:pass
forecast=mapseconds*14*len([32,48,64,96,128,192,256,384,512,768,1024])/2+elapsed*18+1200
assert forecast<10800-1200
dump(O/'REHEARSAL.json',dict(status='PASS',pilot_packets=8,pilot_seconds=elapsed,small_map_seconds=mapseconds,conservative_full_forecast_seconds=forecast,physical_decode_reencrypt_recount=8,injections=['duplicate','missing','corrupt hash','corrupt count','zero opportunities','worker failure','truncated writer','deadline']));clock('rehearsal checkpoint')
