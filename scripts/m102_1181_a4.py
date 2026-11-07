"""Development accuracy with naming hidden; failures never earn gate credit."""
from m102_1181_decode import *

def grade(spec,out,answer):
 rr=read(out);aa=read(answer);ct=aa['ciphertext'];pt=aa['plaintext'];correct=0;eq=False
 if rr['status']=='SAT':
  actual=explicit_encode(spec['name'],rr['key'],rr['plaintext']) if spec['name'] in PORT and not rr.get('seeded_key') else encode(spec['name'],rr['key'],rr['plaintext'])
  assert actual==ct;correct=sum(a==b for a,b in zip(sum(pt,[]),sum(rr['plaintext'],[])));eq=True
 return dict(status=rr['status'],correct=correct,total=1027,exact_reencryption=eq,all_residuals_equivalent=eq,success=correct==1027 and eq,seconds=rr.get('seconds'),output=pin(out),answer=pin(answer))

def main():
 clock('stage2_A4_start');rows=[]
 for ad in read(R/'A3_FINAL1181.json'):
  if not ad['A3_admitted']:continue
  name=ad['name'];a1=next(x for x in read(R/'A1_FINAL1181.json') if x['name']==name);answer=ROOT/a1['artifact']['path'];plant=read(answer);crib=[row[:24] for row in plant['plaintext']];spec=dict(name=name,ct=plant['ciphertext'],crib=crib,seconds=600);sp=G/f'inputs/a4_{name}.json';out=G/f'outputs/a4_{name}.json';write(sp,spec)
  cr=child('scripts/m102_1181_decode.py',[sp,out],610,'a4_'+name);rr=grade(spec,out,answer) if out.exists() else dict(status='CAPPED',success=False,reason=cr['reason']);rows.append(dict(name=name,**rr));write(R/'A4_1181.json',rows)
 passed=[x for x in rows if x['success']];flex={x['name']:x for x in read(R/'A3_FINAL1181.json')};
 for x in rows:x['margin_speed_score']=(flex[x['name']]['iid_median']-255)/max(1e-9,x['seconds']) if x['success'] else 0
 ranked=sorted(rows,key=lambda x:(not x['success'],-(flex[x['name']]['iid_median'] or 0),x.get('seconds') or 1e9))
 chosen=(passed if passed else ranked)[:3 if passed else 2];code=[pin(p) for p in sorted((ROOT/'scripts').glob('m102_1181_*.py'))]
 write(R/'DECODER_FREEZE1181.json',dict(designs=[x['name'] for x in chosen],joint_A3_A4_survivors=len(passed),near_passing_only=not passed,ranked=ranked,missing_bar=None if passed else 'A4 exact naming-hidden recovery',ranking='Successful A4 first, then certified A3 lower-bound survival, then A4 time. No successful A3-margin/A4-speed product exists if all A4 tests fail.',caps=dict(crib=600,R=900),rungs=['C24','C12','C8','R'],plants={x['name']:[1181130000+100*DESIGNS.index(x['name'])+i for i in range(2)] for x in chosen},nulls={x['name']:[1181150000+100*DESIGNS.index(x['name'])+i for i in range(2)] for x in chosen},threshold='Two of two plants >=1007/1027 plus joint residual equivalence/exact re-encryption, zero readable nulls; no first-plant stop.',files=code+read(R/'DEPENDENCIES1181.json')['files'],transition_tables=read(R/'TRANSITION_TABLES1181.json'),readability=pin(R/'READABILITY1181.json'),source_cap_seconds=40,Eye_imports=0))
 # Reused 1176 rigid numbers are a declared reference, not rerun or new credit.
 write(R/'POWER_CHECK1181.json',dict(rigid_reference=dict(path='notes/PHASEWIDE_20261107.md',BEATTY17_iid_median=119,COSTAS19_iid_median=122,STERN17_iid_median=125,PROUHET13_iid_median=134,widened_PROUHET13_iid_median=184),flexible_certificates=[dict(name=x['name'],iid_median_lower_bound=x['iid_median']) for x in flex.values() if x['A3_admitted']],power_check='PASS' if any(x['A3_admitted'] for x in flex.values()) else 'TOO_WEAK',scope='Separates at least one historically rigid design from a current exact-SAT design passing255. Does not make all other capped first deaths exact.'))
 clock('stage2_complete');checkpoint('stage2 A4 development results and decoder ranking freeze')
if __name__=='__main__':main()
