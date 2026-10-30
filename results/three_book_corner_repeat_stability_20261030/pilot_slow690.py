import json,time
import measure690 as m,raw_audit690 as a,pilot690 as p
x={}
for study in ('644','661'):
 p.clock('pilot_independent_discovery_'+study+'_before');src=p.ROOT/'results'/p.FOLDERS[study]/'generated/main/packets.jsonl';packet=json.loads(src.open().readline());t=time.monotonic();assert a.rediscover(packet['S'])==packet['H'];x[study]=time.monotonic()-t;p.clock('pilot_independent_discovery_'+study+'_checkpoint')
# Charge the earlier two-archive full identity scan 220s; consumers scaled linearly from both exposed pilots.
pil={s:json.loads((m.D/('PILOT_'+s+'.json')).read_text()) for s in ('644','661')}
projected=220+sum(pil[s]['per_carrier_seconds']*n + pil[s]['consumers_seconds']*n/pil[s]['packet_count'] for s,n in [('644',16384),('661',45056)])+112*x['644']+80*x['661']+50+120
now=p.clock('runtime_gate');bound=2*projected+1200
z={'status':'PASS' if bound <= 5400-now and bound <=10800-now else 'STOP_RUNTIME','discovery_seconds_per_packet':x,'remaining_work_projection_seconds':projected,'twice_projection_plus_delivery_seconds':bound,'elapsed_since_original_start':now,'target_remaining_seconds':5400-now,'hard_remaining_seconds':10800-now}
(m.D/'RUNTIME_GATE.json').write_text(json.dumps(z,indent=2)+'\n');print(json.dumps(z));assert z['status']=='PASS'
