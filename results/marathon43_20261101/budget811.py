import sys;print('811_CHILD_ENTRY',flush=True);import faulthandler;faulthandler.enable()
import datetime,json,signal
from pathlib import Path
signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent
runs=[json.loads(x) for x in (D/'RUNTIME.jsonl').read_text().splitlines()]
pilot=next(x for x in runs if x['stage']=='pilot')
assert pilot['attempts'][-1]['exit_code']==0
p=json.loads((D/'PILOT.json').read_text());controls=json.loads((D/'PREFLIGHT.json').read_text())
assert controls['status']=='PASS' and controls['required_late_controls']==0
assert p['case_count']==30 and p['trace_count']==22365 and p['status']=='CONSTRUCTIVE_SCREEN_COMPLETE'
spent=sum(x['inclusive_cpu_seconds'] for x in runs)
# A third pilot-sized equivalent allows independent final verification in
# addition to main and replay;10s explicitly covers cold/controller/child cost.
future_cpu=2*(3*pilot['inclusive_cpu_seconds']+10)
future_wall=2*(3*pilot['elapsed_seconds']+10)
now=datetime.datetime.now(datetime.timezone.utc)
deadline=datetime.datetime.fromisoformat('2026-11-01T11:30:26+00:00')
if sys.argv[1:]==['replay']:
    deadline=now+datetime.timedelta(hours=3)
remaining=(deadline-now).total_seconds()
r=dict(utc=now.isoformat(),status='PASS' if spent+future_cpu<600 and future_wall+1800<remaining else 'PILOT_TOO_SLOW',spent_inclusive_cpu_seconds=spent,pilot_inclusive_cpu_seconds=pilot['inclusive_cpu_seconds'],factor=2,future_cpu_allowance_seconds=future_cpu,total_science_forecast_seconds=spent+future_cpu,future_wall_allowance_seconds=future_wall,remaining_awake_seconds=remaining,delivery_reserve_seconds=1800,statistical_claim=False,deterministic_exact_domain_separation=True,expansions=0,extra_equivalent_for_independent_verification=True)
(D/'BUDGET_GATE.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print(json.dumps(r,sort_keys=True),flush=True)
assert r['status']=='PASS'
