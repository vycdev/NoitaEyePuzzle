"""Paired original-engine full scans confirm the3x crossover without extrapolation.

A capped original scan at ceil(3*fast_full_time) proves its full sweep takes
longer than3times the measured completed fast sweep on the SAME exposed input.
"""
from bp1206_common import *
from bp1206_engine3 import serialize
from bp1206_supervisor import run

def main():
 clock('absorbing_tail_exact_speed_crossover');rows=[]
 for i in range(2):
  tag=f'dev3_M1_STERN17_{i}';spec=read(G/f'inputs/{tag}.json');fast=read(G/f'outputs/{tag}.json');assert fast['global_settings']==17423360 and fast['status']=='SAT';cap=math.ceil(3*fast['seconds']);assert remaining()>cap+600,'TIME_LIMIT: exact speed crossover plus closeout cannot fit'
  ip=G/f'tmp/speed_crossover_{i}.txt';op=G/f'outputs/speed_crossover_{i}.json';ip.write_text(serialize(spec,cap))
  with(G/f'logs/speed_crossover_{i}.log').open('w')as f:m=run([str(G/'baselinesweep'),str(ip),str(op)],cap+5,G/f'logs/speed_crossover_{i}.resource.json',stdout=f,heartbeat=lambda:print('SPEED_CROSSOVER',i,utc(),flush=True))
  if m['reason']=='EXIT':
   old=read(op);confirmed=(old['status']=='CAPPED'and old['seconds']>=3*fast['seconds'])or(old['status']=='COMPLETE_SWEEP'and old['seconds']/fast['seconds']>=3)
   row=dict(language=['EN','FI'][i],fast_full_seconds=fast['seconds'],old=old,cap=cap,threefold_confirmed=confirmed,ratio=old['seconds']/fast['seconds'],ratio_is_lower_bound=old['status']=='CAPPED',same_input=True)
  else:row=dict(language=['EN','FI'][i],fast_full_seconds=fast['seconds'],resource=m,threefold_confirmed=False,reason='No complete native counter receipt; no speed proof credited')
  rows.append(row);dump('SPEED_CONFIRMATION1206',dict(rows=rows,all_confirmed=all(r['threefold_confirmed']for r in rows)and len(rows)==2,no_approximated_baseline=True,Eye_imports=0,no_gate_credit=True));print(json.dumps(row),flush=True)
 checkpoint('absorbing tail paired original-engine3x full-sweep crossover')
if __name__=='__main__':main()
