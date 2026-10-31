print('774_PILOT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from schedule774 import *
from consumers774 import *
clock('stage2_pilot_before');start=time.time();rows=[]
# Prepare oracle inputs in this evaluator-capable scheduler, not in either unknown search.
pilots=[r for r in read('COHORT.json') if r['role']=='pilot']
for r in pilots:
 ans=read(f'generated/evaluator/{r["tag"]}.json');save(f'generated/oracle/{r["tag"]}.key.json',ans['key'])
print('774_CONTROLLER_READY',flush=True)
for r in pilots:
 tag=r['tag'];stem=f'pilot_cnf_{tag}';out,watch,exitcode=run_serial('cnf774.py',[tag,'kissat404',90,stem,D/f'generated/oracle/{tag}.json'],stem,330)
 rows.append(dict(method='kissat404',tag=tag,first_class=bool(out and out['classes']),cpu=watch.get('cpu'),exit=exitcode));save('PILOT_ROWS.json',rows)
 stem=f'oracle_sampler_{tag}';out,watch,exitcode=run_serial('oracle_sampler774.py',[tag],stem,180)
 rows.append(dict(method='sampler_oracle',tag=tag,first_class=bool(out and out['classes']),cpu=watch.get('cpu'),exit=exitcode));save('PILOT_ROWS.json',rows)
for i,tag in enumerate(range(753500000,753500006)):
 stem=f'pilot_sampler_{tag}';out,watch,exitcode=run_serial('worker774.py',[tag,'first',240,774060000+i,stem],stem,480)
 rows.append(dict(method='sampler',tag=tag,first_class=bool(out and out['classes']),cpu=watch.get('cpu'),exit=exitcode));save('PILOT_ROWS.json',rows)
cnf=sum(r['first_class'] for r in rows if r['method']=='kissat404')>=1
sampler=sum(r['first_class'] for r in rows if r['method']=='sampler')>=5 and all(r['first_class'] for r in rows if r['method']=='sampler_oracle')
state=ledger_load(D/'CONTROL_LEDGER.json');state.update(audit_pass=read('AUDIT_STATUS.json')['pass_all'],cnf=read('CNF_ADMISSION.json')['label'],instruments={'sampler':sampler,'kissat404':cnf});seal_state(state)
powers={f'ge6_p{p}':sum(math.comb(8,k)*p**k*(1-p)**(8-k) for k in range(6,9)) for p in [.9,.5]};powers.update({f'le1_p{p}':sum(math.comb(8,k)*p**k*(1-p)**(8-k) for k in range(2)) for p in [.1,.5]})
save('PILOT_STATUS.json',dict(instruments=state['instruments'],powers=powers,middle='Eight cannot reliably separate middle success rates',never_pooled=True,seconds=time.time()-start,checkpoint=clock('stage2_checkpoint')))
