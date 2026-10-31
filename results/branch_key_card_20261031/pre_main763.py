print('PREMAIN763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,ast
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
clock('main_preflight');parsed=[]
for p in sorted(P.glob('*.py')):ast.parse(p.read_text(),filename=str(p));parsed.append(p.name)
a=load(P/'MAIN_ALLOCATION.json');s=state();save('MAIN_PREFLIGHT.json',dict(status='PASS',syntax_files=parsed,allocation=a,controls_done=s['controls_done'],powered=s['powered'],complete=s['complete'],timer_sha256=sha(P/'main763.py'),repairs=s['repairs']))
if a['report_n']==0:save('REPORT_ONLY_STATUS.json',dict(status='NOT_RUN',cells={k:dict(status='NOT_RUN',planned=512 if k!='saved_prose_branch'else 256,observed=None)for k in('K0_BRANCH_w1','K0_BRANCH_w3','R_6_3_BRANCH','K0_LOW_BRANCH','saved_prose_branch')},reason='Frozen time-only shrink drops report cells first; preserves certified primary allocation when point forecast fits60-minute main cap.'))
print(canon(dict(allocation=a,gate=s['powered'],s2_lost=s['s2_lost'],floors_lost=s['floors_lost'])),flush=True)
a.update(cumulative_stage_cap_seconds=3600,retired_stage3_seconds_charged=900,fresh_stage_cap_seconds=2700,draw_cap_seconds=2640)
s=state()
if a['forecast_seconds']/2>2700:
 s.update(powered=False,complete=True);seal_state(s);save('TIME_UNPOWERED.json',dict(reason='Powered allocation point forecast exceeds remaining cumulative Stage3 budget',forecast_seconds=a['forecast_seconds']/2,remaining_seconds=2700))
save('MAIN_ALLOCATION.json',a);save('CUMULATIVE_TIME_CHECK.json',dict(status='PASS'if s['powered']else'UNPOWERED',forecast_point_seconds=a['forecast_seconds']/2,remaining_seconds=2700,prior_main_charge_seconds=900))
