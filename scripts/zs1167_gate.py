"""Conditional four-case owner recovery gate; seal all outputs before grades."""
from zs1167_ladder import *
def main():
 clock('stage3_before');ladder=read(R/'LADDER1167.json');choices=[(model,rung) for model,rung in ladder['Lstar'].items() if rung in ('C24','C12','R')]
 if not choices:
  write(R/'OWNER_GATE1167.json',dict(status='NOT_POWERED',correct_counts=[],plants_generated=0,reason='NoC24orlowerrecoveredbothfreshplants;Ksuppliednamingisdiagnosticonly.'));clock('stage3_complete',status='NOT_POWERED');checkpoint('stage3 owner recovery gate not powered');return
 results=[]
 for model,rung in choices:
  write(R/f'GATE_FREEZE_{model}1167.json',dict(status='FROZEN_BEFORE_GENERATION',model=model,rung=rung,decoder=pin(R/'DECODER_FREEZE1167.json'),seeds=list(range(1167400000,1167400004)),null_seeds=list(range(1167450000,1167450004)),plant_cap=600,null_cap=300,owner_success='3of4>=1007/1027,legalexactreencryptionofeverymessageandresidualequivalence,no readable matched null; single3/4marginal.'));checkpoint('stage3 freeze '+model+' '+rung+' fresh owner gate')
  mon=child('scripts/zs1167_inputs.py',['generate','gate',model],120,'generate_gate_'+model);assert mon['reason']=='EXIT';cases=read(R/'GATE_INPUT_SEAL1167.json')['rows'];cases=[r for r in cases if r['model']==model];outs=[];nulls=[];seals=[];specs=[]
  for case,row in enumerate(cases):
   sp=spec_for(row,rung);ns=spec_for(row,rung,True);specs.append((sp,ns))
   if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+900>9300:
    outs.append(dict(status='UNRUN_TIME_LIMIT'));nulls.append(dict(status='UNRUN_TIME_LIMIT'));continue
   o,s,r=call(sp,600,f'gate_{model}_{rung}_plant{case}');no,ss,rr=call(ns,300,f'gate_{model}_{rung}_null{case}');outs.append(o);nulls.append(no);seals.extend([s,ss])
  write(R/f'GATE_{model}_OUTPUT_SEAL1167.json',dict(seals=seals,all_eight_outputs_sealed_before_any_accuracy_grade=True));checkpoint('stage3 seal all '+model+' gate outputs before revealing grades')
  grades=[grade(row,o,sp[0]) for row,o,sp in zip(cases,outs,specs)];ng=[grade_null(o,sp[1]) for o,sp in zip(nulls,specs)];success=sum(g['success'] for g in grades);passed=success>=3 and all(no['status']!='UNRUN_TIME_LIMIT' and g['tested'] and not g['readable'] for no,g in zip(nulls,ng));results.append(dict(model=model,rung=rung,status='GATE_PASS' if passed else 'GATE_FAIL',correct_counts=[g['correct'] for g in grades],successes=success,marginal=success==3,plants=grades,nulls=ng,authorizes_ciphertext_only_Eye=passed and rung=='R'))
 write(R/'OWNER_GATE1167.json',dict(status='COMPLETE',rows=results));clock('stage3_complete');checkpoint('stage3 fresh owner recovery gate disposition')
if __name__=='__main__':main()
