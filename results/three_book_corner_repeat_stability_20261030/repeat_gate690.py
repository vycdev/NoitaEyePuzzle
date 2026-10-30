import json
import measure690 as m,pilot690 as p
elapsed=p.clock('repeat_census_runtime_gate');old=[json.loads((m.D/('CENSUS_'+s+'.json')).read_text()) for s in ('644','661')];estimate=sum(x['seconds'] for x in old)+90
# Previously completed full table, raw sample and replay validations remain applicable only if the repeat census and sample objects are byte-identical.
bound=2*estimate+1200
out={'elapsed':elapsed,'remaining_work_projection':estimate,'twice_plus_delivery_reserve':bound,'target_remaining':5400-elapsed,'hard_remaining':10800-elapsed,'status':'PASS' if bound<=5400-elapsed and bound<=10800-elapsed else 'STOP_RUNTIME','reuse_condition':'repeat compact rows and samples byte-identical; otherwise prior table and sample validation cannot be reused'}
(m.D/'REPEAT_RUNTIME_GATE.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out));assert out['status']=='PASS'
