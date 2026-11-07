"""Exposed synthetic power checks; no fresh or Eye answers."""
from em1170_pipeline import *
EXPOSED=[('1167100000','generated/zs1167/inputs/ladder_M10.json','generated/zs1167/answers/ladder_M10.json'),('1167100001','generated/zs1167/inputs/ladder_M11.json','generated/zs1167/answers/ladder_M11.json'),('1164100000','generated/cm1164/inputs/ladder0.json','generated/cm1164/answers/ladder0.json')]
def spec_for(case,rung):
 seed,ip,ap=case;truth=read(ROOT/ap);key=truth['key'];key.setdefault('bank',bank());key.setdefault('model','M1');truth['key']=key;spec=dict(ciphertext=read(ROOT/ip)['ciphertext'],model='M1',diagnostic_truth=truth)
 if rung=='K':spec['supplied_naming']=key['reset']
 elif rung.startswith('C'):spec['crib']=[row[:min(int(rung[1:]),OPEN[b])] for b,row in enumerate(truth['plaintext'])]
 return spec,truth
def main():
 clock('stage1_pilot_before');rows=[];outputs=[]
 assert read(R/'CONTROLS1170.json')['status']=='PASS'
 for case in EXPOSED:
  spec,truth=spec_for(case,'K');out,seal=run(spec,600,'pilot_K_'+case[0]);outputs.append((case,'K',out,seal,truth));write(R/'PILOT_PARTIAL1170.json',dict(outputs=[dict(seed=c[0],rung=r,output=s) for c,r,o,s,t in outputs],not_yet_graded=True))
 write(R/'PILOT_K_OUTPUT_SEAL1170.json',dict(seals=[x[3] for x in outputs],all_three_sealed_before_grade=True))
 for case,rung,out,seal,truth in outputs:
  d=diagnostics(out,truth);rows.append(dict(seed=int(case[0]),rung=rung,correct=correct(out,truth),success=correct(out,truth) is not None and correct(out,truth)>=1007,status=out['result']['status'],diagnostics=d,seconds=out['seconds'],seal=seal))
 weak=not any(r['success'] for r in rows);write(R/'PILOT1170.json',dict(rows=rows,status='EM_K_WEAK' if weak else 'K_POWERED',not_fresh=True,success='>=1007certifiedletters/1027;exactninebodyreencryption',R='Fallback diagnostic if K fails all three; no plant or Eye recovery credit'))
 # Required uniform-language control uses identical starts and schedule.
 sp,tr=spec_for(EXPOSED[0],'K');sp['uniform_lm']=True
 out,seal=run(sp,120,'uniform_control_K')
 if out['result']['status']=='CAPPED':out,seal=run(sp,600,'uniform_control_K_rerun')
 dd=diagnostics(out,tr);prod=rows[0]['diagnostics'];write(R/'LM_MUTANT1170.json',dict(status='PASS' if dd.get('raw_selected_correct',0)<prod.get('raw_selected_correct',0) else 'WEAK_CONTROL',production_raw_correct=prod.get('raw_selected_correct'),uniform_raw_correct=dd.get('raw_selected_correct'),production_certified_correct=rows[0]['correct'],uniform_certified_correct=correct(out,tr),criterion='Same-start uniform-LM Viterbi proposal has fewer correct characters; raw proposal comparison gives no recovery credit.',diagnostics=dd,seal=seal))
 # If K is strong, try the lowest-input pilot while the stage1deadline fits.
 rrows=[]
 if not weak:
  for case in EXPOSED:
   if clock('pilot_R_schedule')+620>3600:break
   sp,tr=spec_for(case,'R');out,seal=run(sp,600,'pilot_R_'+case[0]);rrows.append(dict(seed=int(case[0]),rung='R',correct=correct(out,tr),status=out['result']['status'],diagnostics=diagnostics(out,tr),seal=seal))
 pilot=read(R/'PILOT1170.json');pilot['R_rows']=rrows;write(R/'PILOT1170.json',pilot)
 with (ROOT/'notes/EMDEC_20261107.md').open('a') as f:f.write('\nStage 1: numerical dense/FFT/finite-difference and Viterbi checks pass; six complete1164keysets and two1027character true-start controls pass. Exposed K pilot: '+str([(r['seed'],r['status'],r['correct'],r['diagnostics'].get('raw_selected_correct')) for r in rows])+'. '+pilot['status']+'. Uniform-language mutant '+read(R/'LM_MUTANT1170.json')['status']+'. No fresh recovery or gate credit.\n')
 clock('stage1_complete',status=pilot['status']);checkpoint('stage1 EM numerical controls exposed K pilot and uniform language mutant')
if __name__=='__main__':main()
