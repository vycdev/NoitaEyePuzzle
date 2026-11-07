"""Budgeted exposed pilot, no fresh plants or Eye access."""
from em1173_search import *
EXPOSED=[(1170100000,'generated/em1170/inputs/ladder0.json','generated/em1170/answers/ladder0.json'),(1170100001,'generated/em1170/inputs/ladder1.json','generated/em1170/answers/ladder1.json'),(1167100000,'generated/zs1167/inputs/ladder_M10.json','generated/zs1167/answers/ladder_M10.json'),(1167100001,'generated/zs1167/inputs/ladder_M11.json','generated/zs1167/answers/ladder_M11.json')]
def spec_for(case,rung):
 seed,ip,ap=case;truth=read(ROOT/ap);truth['key'].setdefault('bank',bank());truth['key'].setdefault('model','M1');spec=dict(ciphertext=read(ROOT/ip)['ciphertext'],model='M1',search_seed=1173000000+seed%10000)
 if rung.startswith('C'):spec['crib']=[row[:min(int(rung[1:]),OPEN[b])] for b,row in enumerate(truth['plaintext'])]
 return spec,truth

def main():
 clock('stage1_pilot_start');assert read(R/'CONTROLS1173.json')['status']=='PASS'
 policy=dict(ceiling_seconds=600,selected_call_cap_seconds=200,search_seconds_per_engine=20,linear_seconds=45,certifier='Remaining shared cap divided equally across BOTH final engine proposals; soft hints only.',calls=12,order=['C24','C12','R'],seeds=[x[0] for x in EXPOSED],forecast_seconds=2400,reason='Twelve600s calls exceed Stage1. Two200s calls per exposed cohort at each rung fit both plants and both engines inside minute80.',earliest_likelihood_tie_wins=True,no_prefix_objective=True)
 write(R/'PILOT_POLICY1173.json',policy);rows=[]
 for rung in policy['order']:
  outputs=[]
  for case in EXPOSED:
   sp,tr=spec_for(case,rung);tag=f'power_{rung}_{case[0]}';out,se=run(sp,200,tag);outputs.append((case,sp,tr,out,se));
   write(R/'PILOT_PARTIAL1173.json',dict(rows=rows,sealed_current=[x[4] for x in outputs],not_yet_graded_current=True))
  write(R/f'PILOT_{rung}_OUTPUT_SEAL1173.json',dict(seals=[x[4] for x in outputs],all_four_sealed_before_grading=True))
  for case,sp,tr,out,se in outputs:rows.append(dict(seed=case[0],rung=rung,seal=se,seconds=out['seconds'],**diagnostics(out,tr,sp)))
  powered=[r for r in ('C24','C12','R') if sum(x['success'] and x['rung']==r for x in rows)>=2]
  write(R/'PILOT1173.json',dict(rows=rows,powered_rungs=powered,not_fresh=True,success='>=1007certifiedcharacters exact nine-body reencryption. Atleasttwoexposedplants to power rung.'))
 # Uniform mutant, exactly same random seeds, starts, linear budget and engine
 # durations as first C24 call. Full certifier costs are unchanged too.
 sp,tr=spec_for(EXPOSED[0],'C24');sp['uniform_lm']=True;out,se=run(sp,200,'uniform_C24');dd=diagnostics(out,tr,sp)
 production=[r for r in rows if r['seed']==EXPOSED[0][0] and r['rung']=='C24'][0];pc=max(p['correct'] for p in production['proposals']);uc=max(p['correct'] for p in dd['proposals']);old=read(R/'UNIFORM_LM1173.json');old.update(status='PASS' if uc+50<pc else 'UNINFORMATIVE_ZERO_MASS' if all(p['zero_mass'] for p in production['proposals']+dd['proposals']) else 'MUTANT_NOT_CLEARLY_WORSE',production_proposal_correct=pc,uniform_proposal_correct=uc,production=production,uniform=dd,seal=se,criterion='Same-start uniform search loses at least50correctletters. A tied zero-mass plateau fails to establish language-search power.');write(R/'UNIFORM_LM1173.json',old)
 with (ROOT/'notes/EMSA_20261107.md').open('a') as f:f.write('\nStage1: exactforward and finitekey controls pass. Exposed pilot '+str([(r['seed'],r['rung'],r['status'],r['certified_correct']) for r in rows])+'. Uniform mutant '+old['status']+'.\n')
 clock('stage1_complete');checkpoint('stage1 hard-key engines exact controls and exposed pilot')
if __name__=='__main__':main()
