"""Freeze then serial exposed P4 arms, with no language prior or Eye reads."""
from ls1101_common import *
from ls1101_calls import call
from ls1101_run import verify
ANATOMY=['nodes','max_depth','root_open_latent_classes','deepest_open_latent_classes','minimum_open_latent_classes','root_open_bank_coordinates','deepest_open_bank_coordinates','exact_matching_calls','first_exact_matching_depth','guard_calls','guard_activations','latent_branches','naming_branches','bank_branches','reader_branches','action_branches','root_open_readers','deepest_open_readers','root_open_actions','deepest_open_actions','leaves','support_calls','support_probes','support_failed_hypotheses','support_values_removed','support_action_images_removed','support_refutations','support_limited_probes','early_latent_branches']
LENGTHS={'P4':[96,96,96,20,36,20,80,80,80],'P2':[48,48,48,10,18,10,40,40,40],'P1':[24,24,24,5,9,5,20,20,20]}
def grade(p,z,s,answer=None):
 row=dict(name=s['name'],status=z['status'],seconds=s['seconds'],call=s,reencryption=False,anatomy={k:z[k] for k in ANATOMY if k in z})
 assert z['status'] not in ('FAILED_CONTROL',),z
 if z['status']=='SAT':
  verify(p,z['key'],z['plaintext']);row.update(reencryption=True,legal_key=True)
  if answer is not None:
   pt=read(answer)['source']['pt'];correct=sum(a==b for a,b in zip(sum(pt,[]),sum(z['plaintext'],[])))
   row.update(status='RECOVERED' if correct>=.98*sum(L) else 'SAT_ALTERNATE',correct=correct,total=sum(L),exact_plaintext=pt==z['plaintext'],residual_ciphertext_equivalence=True)
   diff=[dict(body=b,position=t,planted=pt[b][t],returned=v) for b,r in enumerate(z['plaintext']) for t,v in enumerate(r) if v!=pt[b][t]]
   write(G/s['kind']/(s['name']+'.equivalence.json'),dict(differences=diff,all_bodies_reencrypted=True,legal_key=z['key']))
 return row

def freeze():
 for name in ['FAULT_CONTROLS1101','REDUCED_CONTROLS1101','BRANCH_CONTROLS1101','FULL_CONTROLS1101','STRESS1101']:assert read(R/(name+'.json'))['passed']
 assert not (R/'CONTROL_FAILURE1101.json').exists()
 write(R/'LATENTSUPPORT1101.json',dict(qualified_freeze=True,before_any_benchmark=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),binary=pin(G/'solver'),sources=[pin(p) for p in sorted((ROOT/'scripts').glob('ls1101_*')) if p.is_file()],controls=[pin(R/(n+'.json')) for n in ['FAULT_CONTROLS1101','REDUCED_CONTROLS1101','BRANCH_CONTROLS1101','FULL_CONTROLS1101','STRESS1101']],soundness_note=pin(ROOT/'notes/LATENTSUPPORT_20261106.md'),budgets=dict(exposed_P4_seconds=450,weak_report_only_seconds=1200,fresh_per_call_seconds=600),pilot_pass='an arm >=2/4 exact or >=98% plus certified ciphertext-equivalence and exact all-nine-body re-encryption',arms=dict(A='cut on; inherited branch order',B='cut on; latent class of size2/3 first'),arm_order='A0,A1,A2,A3,B0,B1,B2,B3; B3 run conservatively because A does not count counterfactual B opportunities',arm_selection='most qualifying recoveries, then total call seconds, then A',module_schedule='all repeated classes, unbounded primitive probes on reduced;4 unresolved repeated classes/full propagation, smallest domain then rotating ties;2048 primitive tasks per hypothesis; unknown retained',weak_selection='among calls with support_action_images_removed>0 choose largest max_depth, then fewest deepest_open_latent_classes, then smallest plant, then A; at most one1200s report-only call',ladder=dict(order=['P4','P2','P1'],lengths=LENGTHS,stop='first rung below3/4 or180min',wrong_crib='extra-book prefix, no legal re-encrypting witness accepted',wrong_origin='origin+1 mod83'),fresh=dict(books=read(R/'RESERVATIONS1101.json')['reserved_ids'],source_seeds=[1101101000+i for i in range(5)],key_seeds=[1101201000+i for i in range(4)],naming_seeds=[1101111000+i for i in range(4)],solver_seeds=[1101123000+i for i in range(4)],law='unchanged964 source/context3 repair,867 key and affine naming'),KL='true-origin cube, affine naming, no language prior, all passages/forks retained',workers=1,production_repairs=0,owner_gate_credit=0,eye_input_read=False))
 clock('stage1_freeze_checkpoint',binary=sha(G/'solver'))

def pilot():
 clock('stage2_before');assert read(R/'LATENTSUPPORT1101.json')['qualified_freeze'];rows=[]
 plants=read(ROOT/'results/bankfirst_1092_20261106/FRESH_PLANTS1092.json')['plants']
 for arm in ['A','B']:
  for i,row in enumerate(plants):
   assert clock('stage2_before_call',plant=i,arm=arm)<135*60-450
   p=read(ROOT/f'generated/bf1092/ladder/P4_plant{i}.input.json');p['cube']=dict(origin=row['true_origin'],path=[],depth=0);p['affine_prior']=True;p['arm']=arm;p['support_cut']=True
   z,s=call(p,f'pilot_{arm}_P4_plant{i}',450,'pilot');r=grade(p,z,s,ROOT/row['answer']['path']);r.update(plant=i,arm=arm);rows.append(r)
   assert z['status']!='UNSAT','TRUE_PILOT_PACKET_UNSAT'
   write(R/'PILOT_CHECKPOINT1101.json',dict(rows=rows));clock('stage2_call_checkpoint',plant=i,arm=arm,status=r['status'],anatomy=r['anatomy'])
 recovered={arm:sum(x['status']=='RECOVERED' for x in rows if x['arm']==arm) for arm in ['A','B']};times={arm:sum(x['seconds'] for x in rows if x['arm']==arm) for arm in ['A','B']}
 chosen=min(['A','B'],key=lambda a:(-recovered[a],times[a],a));passed=recovered[chosen]>=2
 write(R/'PILOT1101.json',dict(passed=passed,recoveries=recovered,seconds_by_arm=times,chosen_arm=chosen,verdict='LATENT_POWER2' if passed else 'LATENT_WEAK2',rows=rows,owner_gate_credit=0))
 if not passed:
  eligible=[r for r in rows if r['anatomy'].get('support_action_images_removed',0)>0]
  if eligible:
   selected=min(eligible,key=lambda r:(-r['anatomy'].get('max_depth',-1),r['anatomy'].get('deepest_open_latent_classes',1000000),r['plant'],r['arm']));i=selected['plant'];arm=selected['arm'];row=plants[i]
   assert clock('stage2_before_report_only',plant=i,arm=arm)<135*60-1200
   p=read(ROOT/f'generated/bf1092/ladder/P4_plant{i}.input.json');p['cube']=dict(origin=row['true_origin'],path=[],depth=0);p['affine_prior']=True;p['arm']=arm;p['support_cut']=True
   z,s=call(p,f'weak_{arm}_P4_plant{i}_1200',1200,'time_test');r=grade(p,z,s,ROOT/row['answer']['path']);r.update(plant=i,arm=arm,report_only=True)
   write(R/'TIME_TEST1101.json',dict(row=r,changes_pilot_grade=False,eligibility='Cut directly removed action image values in this pilot call.'))
 clock('stage2_checkpoint',recoveries=recovered,passed=passed,next_stage=3 if passed else 5)
 return passed
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='pilot':pilot()
