"""Frozen synthetic pilot and crib ladder; one serial numerical child."""
from lb1097_common import *
from lb1097_calls import call
from lb1097_run import verify
ANATOMY=['nodes','max_depth','root_open_latent_classes','deepest_open_latent_classes','minimum_open_latent_classes','root_open_bank_coordinates','deepest_open_bank_coordinates','exact_matching_calls','first_exact_matching_depth','guard_calls','guard_activations','latent_branches','naming_branches','bank_branches','reader_branches','action_branches','root_open_readers','deepest_open_readers','root_open_actions','deepest_open_actions','leaves']
LENGTHS={'P4':[96,96,96,20,36,20,80,80,80],'P2':[48,48,48,10,18,10,40,40,40],'P1':[24,24,24,5,9,5,20,20,20]}
def grade(p,z,s,answer=None):
 row=dict(name=s['name'],status=z['status'],seconds=s['seconds'],call=s,reencryption=False,anatomy={k:z[k] for k in ANATOMY if k in z})
 assert z['status'] not in ('FAILED_CONTROL',),z
 if z['status']=='SAT':
  verify(p,z['key'],z['plaintext']);row.update(reencryption=True,legal_key=True)
  if answer is not None:
   pt=read(answer)['source']['pt'];correct=sum(a==b for a,b in zip(sum(pt,[]),sum(z['plaintext'],[])))
   row.update(status='RECOVERED' if correct>=.98*sum(L) else 'SAT_ALTERNATE',correct=correct,total=sum(L),exact_plaintext=pt==z['plaintext'],residual_ciphertext_equivalence=True,certificate=dict(output=s['output'],planted_ciphertext=s['input'],reason='Both legal plaintext/key witnesses re-encrypt to this exact ciphertext; per-position differences listed in bulk certificate.'))
   diff=[dict(body=b,position=t,planted=pt[b][t],returned=v) for b,r in enumerate(z['plaintext']) for t,v in enumerate(r) if v!=pt[b][t]]
   write(G/s['kind']/(s['name']+'.equivalence.json'),dict(differences=diff,all_bodies_reencrypted=True,legal_key=z['key']))
 return row

def freeze():
 for name in ['FAULT_CONTROLS1097','GUARD_AUDIT1097','REDUCED_CONTROLS1097','FULL_CONTROLS1097']:assert read(R/(name+'.json'))['passed']
 write(R/'LATENTBANK1097.json',dict(qualified_freeze=True,before_any_benchmark=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),binary=pin(G/'solver'),preserved_binary_sha256='c5ae11a2e240e5b8ed55920c4f5a6554302b89f309ef0a24864e46cdb9311e9e',sources=[pin(p) for p in sorted((ROOT/'scripts').glob('lb1097_*')) if p.is_file()],controls=[pin(R/(n+'.json')) for n in ['FAULT_PREMISES1097','FAULT_CONTROLS1097','GUARD_PREMISES1097','GUARD_AUDIT1097','REDUCED_CONTROLS1097','FULL_CONTROLS1097']],budgets=dict(exposed_P4_seconds=450,weak_report_only_seconds=1200,fresh_per_call_seconds=600),pilot_pass='>=2/4 exact or >=98% plus certified ciphertext-equivalence and exact all-nine-body re-encryption',weak_selection='largest max_depth, then fewest deepest_open_latent_classes, then smallest plant index',ladder=dict(order=['P4','P2','P1'],lengths=LENGTHS,stop='first rung below3/4',wrong_crib='one next-extra-book prefix at each reached rung; must not return a key re-encrypting crib',wrong_origin='one origin+1 mod83 at each reached rung'),fresh=dict(books=read(R/'RESERVATIONS1097.json')['reserved_ids'],source_seeds=[1097101000+i for i in range(5)],key_seeds=[1097201000+i for i in range(4)],naming_seeds=[1097111000+i for i in range(4)],solver_seeds=[1097123000+i for i in range(4)],law='Unchanged964 word-window/context3 repaired source;867 key law and affine naming'),KL='affine naming true; true-origin cube; no language prior; all passages and forks retained',workers=1,production_repairs=0,owner_gate_credit=0,eye_input_read=False,scope='Development synthetic pilot/ladder, not an owner-rule gate. Guard isolation is an explicit watched-domain unit, not a claim of extra whole-physical solutions under a redundant-propagator deletion.'))
 clock('stage1_freeze_checkpoint',binary=sha(G/'solver'))

def pilot():
 clock('stage2_before');assert read(R/'LATENTBANK1097.json')['qualified_freeze'];rows=[]
 plants=read(ROOT/'results/bankfirst_1092_20261106/FRESH_PLANTS1092.json')['plants']
 for i,row in enumerate(plants):
  assert clock('stage2_before_call',plant=i)<95*60-450
  p=read(ROOT/f'generated/bf1092/ladder/P4_plant{i}.input.json');p['cube']=dict(origin=row['true_origin'],path=[],depth=0);p['affine_prior']=True
  z,s=call(p,f'pilot_P4_plant{i}',450,'pilot');r=grade(p,z,s,ROOT/row['answer']['path']);r['plant']=i;rows.append(r)
  assert z['status']!='UNSAT','TRUE_PILOT_PACKET_UNSAT'
  write(R/'PILOT_CHECKPOINT1097.json',dict(rows=rows));clock('stage2_call_checkpoint',plant=i,status=r['status'],anatomy=r['anatomy'])
 recovered=sum(x['status']=='RECOVERED' for x in rows);passed=recovered>=2
 write(R/'PILOT1097.json',dict(passed=passed,recoveries=recovered,verdict='LATENT_POWER' if passed else 'LATENT_WEAK',rows=rows,owner_gate_credit=0))
 if not passed:
  i=max(range(4),key=lambda i:(rows[i]['anatomy'].get('max_depth',-1),-rows[i]['anatomy'].get('deepest_open_latent_classes',1000000),-i));row=plants[i]
  assert clock('stage2_before_report_only',plant=i)<95*60-1200
  p=read(ROOT/f'generated/bf1092/ladder/P4_plant{i}.input.json');p['cube']=dict(origin=row['true_origin'],path=[],depth=0);p['affine_prior']=True
  z,s=call(p,f'weak_P4_plant{i}_1200',1200,'time_test');r=grade(p,z,s,ROOT/row['answer']['path']);r['plant']=i;r['report_only']=True
  write(R/'TIME_TEST1097.json',dict(selection_rule=read(R/'LATENTBANK1097.json')['weak_selection'],row=r,changes_pilot_grade=False))
 clock('stage2_checkpoint',recoveries=recovered,passed=passed,next_stage=3 if passed else 5)
 return passed
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 elif sys.argv[1]=='pilot':pilot()
