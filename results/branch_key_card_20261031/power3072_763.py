print('POWER3072_763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
clock('final_cumulative_budget_power');old=state();sim=dict(old,complete=True,powered=True);seal_state(sim)
from functools import lru_cache
D.tail=lru_cache(None)(D.tail);D.interval=lru_cache(None)(D.interval)
rng=np.random.default_rng(763065000);n=3072;results=[]
for rates in ((.001,.01,.015),(.001,.001,.015)):
 labels=collections.Counter()
 for rep in range(1000):
  k,b,r=[(rng.random(n)<p).tolist()for p in rates];nul=(rng.random(n//2)<.001).tolist();payload=json.loads(canon(dict(branch=b,K0=k,R=r,null=nul)));lab=finalizer(quickstats(payload['branch'],payload['K0'],payload['R'],payload['null']),dict(log2_LR=0))['map_label'];labels[lab]+=1
 success=sum(labels[x]for x in ('BRANCH_LEADS','BRANCH_LIFTS'))if rates[1]==.01 else labels['BRANCH_NO_GAIN'];results.append(dict(rates=list(rates),labels=dict(labels),power=success/1000,exact95=D.interval(success,1000)))
powered=all(r['power']>=.7 for r in results);p=load(P/'POWER.json');p['cohorts'].append(dict(n=n,null_n=n//2,results=results,reason='final cumulative-stage-budget sizing, before final replacement cohort'));p['allocation']=n;p['status']='PASS'if powered else'UNPOWERED';p['cumulative_stage3']=dict(limit_seconds=3600,retired_main_charge_seconds=900,fresh_main_limit_seconds=2700,fresh_draw_cap_seconds=2640);save('POWER.json',p);old.update(powered=powered,complete=not powered);seal_state(old)
# No numerical/scientific change: enforce the remaining cumulative Stage3 budget.
f=P/'main763.py';s=f.read_text().replace('>3540','>2640').replace('Stage3 60-minute cap; 60seconds held for cleanup','Stage3 cumulative60-minute cap; retired main charged900s; fresh draw cap2640s plus60s cleanup');f.write_text(s)
save('FINAL_ALLOCATION_FREEZE.json',dict(status='PASS'if powered else'UNPOWERED',utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),n=n,null_n=n//2,power=results,policy='Owner permits raising primary2048 to at most4096. The final repair makes no outcome-dependent selection: test3072 against the same exact whole-rule scenarios before any final replacement cases, to respect the cumulative60min Stage3 cap. No primary CM outcomes consulted.',retired_main_seconds_charged=900,fresh_main_cap=2700,draw_cap=2640,report_cells='NOT_RUN time-only shrink',source_key_CM_thresholds_unchanged=True,raw_Eye_opens=0));clock('final_cumulative_budget_power_complete',powered=powered)
