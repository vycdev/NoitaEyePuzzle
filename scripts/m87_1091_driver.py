"""Serial stage2 orchestration; each solve and grade is a separate process."""
from m87_1091_common import *
def run(*args):
 subprocess.run([PY,'-B',str(ROOT/'scripts/m87_1091_campaign.py'),*args],cwd=ROOT,check=True)
def main():
 clock('stage2_before');run('freeze');order=read(R/'DECODE_FREEZE1091.json')['ordered'];rows=[]
 for name in order:
  for action in ['prepare','run','grade']:run(action,name,'pilot')
  rows.append(dict(id=name,pilot=read(R/f'{name}_pilot_GRADE1091.json')['verdict']))
  write(R/'STATUS1091.json',dict(stage='pilot',rows=rows))
 eligible=[name for name in order if read(R/f'{name}_pilot_GRADE1091.json')['passed']][:3]
 write(R/'GATE_SELECTION1091.json',dict(eligible=eligible,at_most_three=True,other_pilot_passers_deferred=[name for name in order if read(R/f'{name}_pilot_GRADE1091.json')['passed'] and name not in eligible],rule='First3pilotpassers in frozen order, no replacement by gateoutcome.'))
 checkpoint('stage2 seal at most three fresh owner gate candidates')
 for name in eligible:
  for action in ['prepare','run','grade']:run(action,name,'gate')
 rows=[]
 for name in order:
  p=R/f'{name}_pilot_GRADE1091.json';g=R/f'{name}_gate_GRADE1091.json'
  rows.append(dict(id=name,decode_test='Exact free-naming census; zero hiddenupdatebits',pilot=read(p),gate=read(g) if g.exists() else dict(verdict='DEFERRED_GATE_CAP'),eye='Pending freshgatepass only'))
 write(R/'STATUS1091.json',dict(stage='stage2_complete',rows=rows))
 clock('stage2_complete',gates=len(eligible),gate_passes=sum(read(R/f'{n}_gate_GRADE1091.json')['passed'] for n in eligible))
 checkpoint('stage2 complete exact censuses pilots and fresh owner gates')
if __name__=='__main__':main()
