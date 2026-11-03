#!/usr/bin/env python3
"""Rolling timing-only admission; never opens synthetic truth or Eye input."""
from a27_eye957_common import *
ORDER=['H2','T1','H3']
def plan(rule):
 checkpoint('forecast_'+rule+'_before')
 status=subprocess.check_output([str(Path('/Users/vycdev/eyeloop/longjob_runner.sh')),'status'],text=True).strip()
 # Only explicit terminal or idle status permits two workers.
 terminal=any(s in status.lower()for s in [' failed,',' completed,',' finished,','no long job','idle'])
 workers=2 if terminal and not any(s in status.lower()for s in [' starting',' running'])else 1
 old=read(ROOT/'results/a27_eye_run_20261102/PILOT_RATE.json')['estimated_gate_seconds']
 records=[json.loads(s)for s in(R/'MACHINE.jsonl').read_text().splitlines()]if(R/'MACHINE.jsonl').exists()else[]
 finished=[r for r in ORDER[:ORDER.index(rule)]if(R/f'COST_{r}.json').exists()]
 # B3 measured all=2903.874 (includes first collector), explicit collect=1180.283.
 # Only the worker-search/coordinator part is scaled; collectors stay serial.
 reference=finished[-1]if finished else 'B3';ratio=old[rule]/(old[reference]if reference in old else 2079.9799033210065)
 if finished:
  c=read(R/f'COST_{reference}.json');all_s=c['gate_all_elapsed'];collect=c['gate_collect_elapsed'];w=c['workers'];extra=c['gate_native_extra'];runner=c['runner_elapsed']or 345.551864417037;eye=c['eye_elapsed']or 208.96407674998045;other=max(92.820862125,c['other_elapsed'])
 else:
  reference='L1';c=read(ROOT/'results/a27_eye_run_952_20261103/COST_L1.json');all_s=c['gate_all_elapsed'];collect=c['gate_collect_elapsed'];w=c['workers'];extra=c['gate_native_extra'];runner=c['runner_elapsed'];eye=c['eye_elapsed'];other=max(120.237670417,c['other_elapsed'])
 forecasts=read(ROOT/'results/a27_speed_20261102/FORECAST.json')
 ratio=forecasts['forecasts'][rule]['gate_package_hours']/forecasts['forecasts'][reference]['gate_package_hours']
 all_forecast=(max(0,all_s-collect)*w/workers+collect)*ratio
 collect_forecast=collect*ratio
 forecast_awake=all_forecast+collect_forecast+runner+eye+other
 forecast_machine=forecast_awake+extra*ratio
 now=datetime.datetime.now(datetime.timezone.utc);awake=(now-datetime.datetime.fromisoformat(read(R/'START.json')['utc'])).total_seconds()
 fits=forecast_awake<=14400-awake-1200 and forecast_machine<=14400-used()-1200
 row=dict(rule=rule,reference=reference,workers=workers,longjob_status=status,forecast_awake_seconds=forecast_awake,forecast_machine_seconds=forecast_machine,remaining_awake_seconds=14400-awake,remaining_machine_seconds=14400-used(),closeout_reserve_seconds=1200,decision='START'if fits else'DEFERRED_TO_SLOT',components=dict(gate_all=all_forecast,explicit_collect=collect_forecast,runner=runner,eye=eye,freeze_frame_recount=other,native_extra=extra*ratio),method='Timing-only rolling last completed rule; worker scaling applies only outside serial collector; full elapsed plus native worker time charged conservatively.')
 save(R/f'PLAN_{rule}.json',row);checkpoint('forecast_'+rule+'_after',**row);return row
if __name__=='__main__':plan(sys.argv[1])
