import json,statistics,math,time,random
from scipy.stats import nct,t
from run586 import P,G,save,clock
clock('before_pilot_finalizer_rerun')
rs=json.loads((G/'pilot_scores.json').read_text());fixture=json.loads((P/'RETURN_SHIFT_CONTROL.json').read_text());checks={}
for lang in ('en','fi'):
 by={(x['id'],x['trial']):x for x in rs if x['language']==lang};ts=sorted(x['trial'] for x in rs if x['language']==lang and x['id']=='K0');d=[by['K0',x]['E8']-by['DICE24',x]['E8'] for x in ts if by['K0',x]['E8'] is not None and by['DICE24',x]['E8'] is not None];sd=statistics.stdev(d) if len(d)>1 else None;p=float(nct.sf(t.ppf(.95,15),15,.15*4/sd)) if sd else None
 checks[lang]={'n':len(ts),'undefined_pairs':len(ts)-len(d),'paired_differences':d,'sd':sd,'power_n16':p}
clocks=[json.loads(x) for x in (P/'CLOCK.jsonl').read_text().splitlines()];elapsed=next(x['elapsed'] for x in clocks if x['stage']=='before_pilot');conservative=time.time()-1793347015-elapsed; forecast=4*conservative
power=all(v['undefined_pairs']<=1 and v['power_n16'] is not None and v['power_n16']>=.8 for v in checks.values());control=fixture['power']>=.8
status='FAILED_CONTROL' if not control else 'UNPOWERED' if not power else 'BUDGET_STOP' if forecast>5400 else 'PASS'
save(P/'PILOT_GATE.json',{'status':status,'checks':checks,'return_shift_control':fixture,'conservative_twice_main_forecast_seconds':forecast,'sampler_failures':0,'fix':'Cast scipy-derived numpy scalar to native int for JSON; pilot packets and scores were unchanged. Original finalizer failed before producing gate; one rerun.'});clock('pilot_gate_checkpoint');print(json.dumps({'status':status,'checks':checks,'forecast':forecast},indent=2))
