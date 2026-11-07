"""Four fresh practice puzzles only after an unknown-naming rung is powered."""
from em1170_ladder import *
def main():
 clock('stage3_before');lad=read(R/'LADDER1170.json');rung=lad['Lstar'];remaining=9300-clock('stage3_budget')
 plantcap=900 if rung=='R' else 600;needed=4*(plantcap+300)+60;forecast=needed
 if rung in ('C24','C12','R'):
  plants=[read(G/f'outputs/ladder_{rung}_{i}.output.json')['seconds'] for i in range(2)];nulls=[read(G/f'outputs/ladder_{rung}_{i}_null.output.json')['seconds'] for i in range(2)];forecast=min(needed,4*(1.5*max(plants)+1.25*max(nulls))+120)
 if rung not in ('C24','C12','R') or remaining<forecast:
  write(R/'GATE_NOT_POWERED.json',dict(status='GATE_NOT_POWERED',Lstar=rung,gate_correct_counts=[],successes=0,attempted=0,reason='No unknown-naming rung recovered both fresh plants and cleared both nulls.' if rung not in ('C24','C12','R') else 'TIME_LIMIT: measured conservative forecast for allfourplants/fournulls exceeds stage3window.',remaining_stage3_seconds=remaining,full_cap_seconds=needed,measured_forecast_seconds=forecast));clock('stage3_complete',gate='NOT_POWERED');checkpoint('stage3 recovery gate not powered no fresh gate draws');return
 write(R/'GATE_FREEZE1170.json',dict(rung=rung,decoder=pin(R/'DECODER_FREEZE1170.json'),plants=list(range(1170400000,1170400004)),nulls=list(range(1170450000,1170450004)),caps=dict(plant=plantcap,null=300),rule='>=3/4 plants >=1007letters with full exact reencryption and certified residual equivalence; no certified/readable null; one3/4 marginal.',measured_forecast_seconds=forecast,full_cap_seconds=needed,forecast='Four times1.5*slowest successful ladderplant plus1.25*slowest null, plus120seconds; bounded above by fullcaps. Every started call retains its fullcap; unrun slots at155minutes prevent gate release.',before_plants=True));checkpoint('stage3 freeze selected recovery gate before fresh plants')
 m=child('scripts/em1170_inputs.py',['gate'],120,'generate_gate');assert m['reason']=='EXIT';cases=read(R/'GATE_INPUT_SEAL1170.json')['rows'];outputs=[]
 for row in cases:
  sp=rung_spec(row,rung)
  if clock('gate_plant_schedule',case=row['case'])+plantcap+10<=9300:out,se=run(sp,plantcap,f'gate_{row["case"]}')
  else:out=dict(result=dict(status='UNRUN_TIME_LIMIT'));se=None
  outputs.append((row,False,sp,out,se));ns=rung_spec(row,rung,True)
  if ns is not None and clock('gate_null_schedule',case=row['case'])+310<=9300:no,ne=run(ns,300,f'gate_{row["case"]}_null')
  elif ns is not None:no=dict(result=dict(status='UNRUN_TIME_LIMIT'));ne=None
  else:no=dict(result=dict(status='CAPPED',reason='ParentNullConstructionCap'));ne=None
  outputs.append((row,True,ns,no,ne))
 write(R/'GATE_OUTPUT_SEAL1170.json',dict(seals=[x[4] for x in outputs],all_eight_sealed_before_grading=True))
 plants=[grade(row,o,sp) for row,n,sp,o,s in outputs if not n];nulls=[grade(row,o,sp,True) for row,n,sp,o,s in outputs if n];passed=sum(x['success'] for x in plants)>=3 and all(x['status'] not in ('SAT','UNRUN_TIME_LIMIT') and not x.get('proposal_readable',False) for x in nulls) and all(x[2] is not None for x in outputs if x[1]) and all(x[4] is not None for x in outputs);write(R/'GATE1170.json',dict(status='PASS' if passed else 'FAIL',rung=rung,plants=plants,nulls=nulls,successes=sum(x['success'] for x in plants),passed=passed,marginal=passed and sum(x['success'] for x in plants)==3))
 clock('stage3_complete',gate=passed);checkpoint('stage3 sealed four-plant recovery gate and exact grades')
if __name__=='__main__':main()
