"""Use an unpowered gate window for previously unrun synthetic ladder calls.

This changes no model, input, per-call cap, solver, selector or success rule.
It is reserved before any ladder accuracy grade. The original125minute stage
receipt is preserved; only truly unrun calls can use the remaining synthetic
window, ending at155minutes and before the Eye freeze/import.
"""
from zs1167_ladder import *
def main():
 clock('stage3_synthetic_completion_before');lad=read(R/'LADDER1167.json')
 if any(r in ('C24','C12','R') for r in lad['Lstar'].values()):
  write(R/'SYNTHETIC_COMPLETION1167.json',dict(status='RESERVE_FOR_POWERED_GATE',calls=[]));return
 write(R/'LADDER_STAGE2_ORIGINAL1167.json',lad);cases=read(R/'LADDER_INPUT_SEAL1167.json')['rows'];bycase={(c['model'],c['case']):c for c in cases};pending=[]
 for ri,row in enumerate(lad['rows']):
  for case,g in enumerate(row['plants']):
   if g['status']=='UNRUN_TIME_LIMIT':
    # Cover a missing ciphertext-only rung, then an unknown-bank diagnostic,
    # before adding another case at an already attempted weaker rung.
    rank=0 if row['model']=='M1' and row['rung']=='R' and case==0 else 1 if row['model']=='M2' and case==0 else 2 if row['rung']=='R' else 3
    pending.append((rank,case,ri))
 pending.sort();done=[];seals=[]
 for _,case,ri in pending:
  r=lad['rows'][ri];cap=900 if r['rung']=='R' and case==0 else 600
  if (dt.datetime.now(dt.timezone.utc)-START).total_seconds()+cap+300+5>9300:continue
  row=bycase[(r['model'],case)];sp=spec_for(row,r['rung']);ns=spec_for(row,r['rung'],True);tag=f'stage3_complete_{r["model"]}_{r["rung"]}_{case}'
  o,s,raw=call(sp,cap,tag+'_plant');no,ss,nraw=call(ns,300,tag+'_null');done.append((ri,case,row,sp,ns,o,no));seals.extend([s,ss])
 write(R/'STAGE3_COMPLETION_OUTPUT_SEAL1167.json',dict(seals=seals,sealed_before_all_new_accuracy_grades=True));checkpoint('stage3 seal previously unrun synthetic ladder outputs before grades')
 for ri,case,row,sp,ns,o,no in done:
  r=lad['rows'][ri];r['plants'][case]=grade(row,o,sp);r['plants'][case]['executed_in_stage3_synthetic_window']=True;r['nulls'][case]=grade_null(no,ns)
 for r in lad['rows']:
  r['powered']=all(g['success'] for g in r['plants']) and all(n['status']!='UNRUN_TIME_LIMIT' and n.get('tested',False) and not n['readable'] for n in r['nulls']);r['status']='RECOVERED_BOTH' if r['powered'] else 'WALL'
 lad['Lstar']={model:next((x for x in ('R','C12','C24','K') if any(r['model']==model and r['rung']==x and r['powered'] for r in lad['rows'])),None) for model in ('M1','M2')};lad['stage3_completion_calls']=len(done);write(R/'LADDER1167.json',lad)
 write(R/'SYNTHETIC_COMPLETION1167.json',dict(status='COMPLETE_WITHIN_UNUSED_GATE_WINDOW',calls=[dict(model=lad['rows'][ri]['model'],rung=lad['rows'][ri]['rung'],case=case,plant=compact(o),null=compact(no)) for ri,case,row,sp,ns,o,no in done],original_stage2=pin(R/'LADDER_STAGE2_ORIGINAL1167.json'),unchanged='Per-callbudgets,primarymodel,inputs,solver,selector,grades;no previouslyrun callrerun orcreditedtwice.',hard_synthetic_stop_minutes=155))
 horizons=[]
 for r in lad['rows']:horizons.append(dict(model=r['model'],rung=r['rung'],plants=[dict(case=p['case'],status=p['status'],certified_prefix=p.get('solver',{}).get('certified_prefix',0),seconds=p.get('solver',{}).get('seconds'),nodes=p.get('solver',{}).get('nodes')) for p in r['plants']]))
 write(R/'WALL_HORIZON1167.json',dict(rows=horizons,rule='Only independent legal-key prefix reencryption counts.',stage3_completion=True))
 clock('stage3_synthetic_completion_complete',calls=len(done),Lstar=lad['Lstar']);checkpoint('stage3 complete remaining synthetic ladder calls within unused gate window')
if __name__=='__main__':main()
