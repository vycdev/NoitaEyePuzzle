import sys;print('811_CHILD_ENTRY',flush=True);import faulthandler;faulthandler.enable()
import datetime,hashlib,json,signal
from pathlib import Path
signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
runs=[json.loads(s) for s in (D/'RUNTIME.jsonl').read_text().splitlines()]
attempts=[a for r in runs for a in r['attempts']]
measured=sum(r['inclusive_cpu_seconds'] for r in runs)
assert len(attempts)==10 and all(a['collected'] for a in attempts)
assert abs(measured-18.044697)<.00001
charge=measured+len(runs)
assert charge<600
now=datetime.datetime.now(datetime.timezone.utc)
start=datetime.datetime.fromisoformat('2026-11-01T08:30:26+00:00')
elapsed=(now-start).total_seconds();assert elapsed<3*3600
receipt=dict(utc=now.isoformat(),measured_snapshot_inclusive_cpu_seconds=measured,launchers=len(runs),tail_launch_allowance_per_launcher_cpu_seconds=1,conservative_inclusive_cpu_charge_seconds=charge,science_limit_seconds=600,units='ru_utime+ru_stime seconds; supervisor self plus child descendants, without double-counting child snapshots',all_supervised_scientific_children_collected=True,supervised_children=10,worker_descendants=0,startup_stalls=0,relaunches=0,elapsed_awake_seconds=elapsed,wall_charged_as_awake=True,delivery_in_progress=True)
(D/'CPU_ACCOUNTING.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
p=ROOT/'notes/IDEAS.md';s=p.read_text();old='Science18.044697 inclusive CPU seconds,10/10 supervised children collected';new='Science18.044697 measured inclusive CPU seconds,28.044697 conservative charge including1second per launcher tail/launch overhead,10/10 supervised children collected';assert old in s;s=s.replace(old,new);p.write_text(s)
p=ROOT/'data/research-map.json';data=json.loads(p.read_text())
for target in (data['history'][0],next(n for n in data['nodes'] if n['id']=='stateful')):
    field='summary' if 'summary' in target else 'observed'
    target[field]=target[field].replace('18.044697 inclusive CPU seconds','18.044697 measured inclusive CPU seconds/28.044697 conservative charge')
p.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
with (D/'CHECKPOINTS.jsonl').open('a') as f:f.write(json.dumps(dict(stage='closeout_accounting',utc=now.isoformat(),conservative_cpu_charge_seconds=charge),sort_keys=True)+'\n')
print(json.dumps(receipt,sort_keys=True),flush=True)
