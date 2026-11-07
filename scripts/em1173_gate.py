from em1173_ladder import *
def main():
 clock('stage3_before');rung=read(R/'LADDER1173.json')['Lstar'];needed=4*400+120
 if rung not in ('C24','C12','R') or clock('gate_timecheck')+needed>10200:
  write(R/'GATE_NOT_POWERED.json',dict(status='GATE_NOT_POWERED',Lstar=rung,attempted=0,successes=0,per_plant_correct=[],reason='No frozen naming-hidden rung certified both fresh plants with clean nulls.' if rung is None else 'Full fourplant/fournull frozen budget exceeds minute170.'));clock('stage3_complete');checkpoint('stage3 gate not powered no gate draws');return
 write(R/'GATE_FREEZE1173.json',dict(before_plants=True,rung=rung,decoder=pin(R/'DECODER_FREEZE1173.json'),call_cap=200,plants=list(range(1173400000,1173400004)),nulls=list(range(1173450000,1173450004)),success='>=3/4,>=1007/1027correct with proven residualequivalence, full exact reencryption, no certified/readable nulls;3/4marginal.'));checkpoint('stage3 gate freeze before four fresh draws');m=child('scripts/em1173_inputs.py',['gate'],120,'generate_gate');assert m['reason']=='EXIT';outputs=[]
 for row in read(R/'GATE_INPUT_SEAL1173.json')['rows']:
  for null in (False,True):
   sp=spec_for(row,rung,null);out,se=run(sp,200,f'gate_{row["case"]}'+('_null' if null else '')) if sp else (dict(result=dict(status='CAPPED',reason='NullConstructor')),None);outputs.append((row,null,sp,out,se))
 write(R/'GATE_OUTPUT_SEAL1173.json',dict(seals=[x[4] for x in outputs],all_eight_sealed_before_grading=True));plants=[grade(row,o,sp) for row,n,sp,o,se in outputs if not n];nulls=[grade(row,o,sp,True) for row,n,sp,o,se in outputs if n];successes=sum(x['success'] for x in plants);passed=successes>=3 and all(x['status']!='SAT' and not x['readable'] and not x['proposal_readable'] for x in nulls) and all(sp is not None and se is not None for row,n,sp,o,se in outputs);write(R/'GATE1173.json',dict(status='PASS' if passed else 'FAIL',rung=rung,plants=plants,nulls=nulls,successes=successes,passed=passed,marginal=passed and successes==3));clock('stage3_complete');checkpoint('stage3 sealed fourplant recovery gate')
if __name__=='__main__':main()
