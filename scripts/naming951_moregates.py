from naming951_gate import *
import shutil
GLOBAL_START=time.monotonic()

def run_more(newcells):
 cfg=read(R/'GATE_FREEZE.json');assert all(sha(ROOT/p)==v for p,v in cfg['scientific_files'].items());e=Engine();ind=Independent();seals=read(R/'GATE_SEAL.json')['outputs'][:];start=GLOBAL_START
 for cell in cfg['cells']:
  if cell['cell']not in newcells:continue
  ident=cell['cell'];rule=cell['rule'];family=cell['family'];config=read(R/f'GATE_CONFIG951_{ident}.json');menu=read(G/f'menu_{family}.json')
  for case in config['cases']:
   name=f'{ident}_{case["kind"]}{case["index"]}';seed=case['seed'];clock('stage3_gate_'+name);rng=random.Random(seed)
   if case['kind']=='PLANT':
    pt,prov=natural(case['book'],seed);w=key(seed+1)[:6];n=rng.choice(menu);ct=ind.encrypt(pt,w,n['map'],rule);answer=dict(word=w,naming=n,plaintext=pt,provenance=prov)
   else:parent=standin(seed,{});ct,cert=structural(parent,seed+1,{});answer=dict(parent=parent,certificate=cert)
   ip=G/f'gate/inputs/{name}.json';ap=G/f'gate/answers/{name}.json';op=G/f'gate/outputs/{name}.json';write(ip,dict(ciphertext=ct,rule=rule,family=family));write(ap,answer)
   cap=config['case_cap_seconds'];assert used()+time.monotonic()-start+cap+2400<8400,'RESERVE_MACHINE_BUDGET'
   out=e.search(ct,rule,family,cap=cap)
   if rule=='B2':
    from naming951_v3 import accepted
    for h in out['hits']:h['accepted_v3']=accepted(h['plaintext'])
   write(op,out);seals.append(dict(cell=ident,rule=rule,family=family,name=name,kind=case['kind'],input=str(ip.relative_to(R)),answer=str(ap.relative_to(R)),output=str(op.relative_to(R)),input_sha256=sha(ip),answer_sha256=sha(ap),output_sha256=sha(op)))
 write(R/'GATE_SEAL.json',dict(outputs=seals,all_outputs_sealed_before_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))


def main():
 for name in ['COST.json','GATE_FREEZE.json','GATE_SEAL.json']:
  target=R/('INITIAL_'+name);assert not target.exists();shutil.copyfile(R/name,target)
 write(R/'ADMISSION_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_gate_grading=not(R/'GATE_RESULTS.json').exists(),reason='Initial batch settled far below conservative reserved cost. No solver, source, key-domain, seed, cap, selection or gate success change. Re-admit unstarted cells by original ranked first-fit using exact original forecasts and actual remaining numerical budget, before any grades. Prior planned reservations end when their searches finish. Each new protocol frozen before generation; no old output rerun.',forecast='Original17*unknown_forecast per admitted cell; remaining minus2400seconds reserve; repeat while any pending cell fits. No outcome-dependent admission.',runner_sha256=sha(Path(__file__))))
 assert not(R/'GATE_RESULTS.json').exists(),'NO_POSTGRADE_ADMISSION'
 admissions=[]
 for batch in range(1,20):
  clock('stage3_settled_admission_'+str(batch));cost=read(R/'COST.json');done={x['cell']for x in read(R/'GATE_FREEZE.json')['cells']};remaining=8400-used()-(time.monotonic()-GLOBAL_START);planned=0;new=[]
  for row in cost['rows']:
   ident=row['rule']+'_'+row['family']
   if ident in done or row['label']=='TOO_BIG':continue
   debit=17*row['forecast_seconds']
   if planned+debit<=remaining-2400:
    planned+=debit;new.append(ident);row['selected']=True;row['label']='AFFORDABLE';row.pop('reason',None);cost['selected'].append(dict(rule=row['rule'],family=row['family'],case_cap_seconds=row['case_cap_seconds'],forecast_seconds=row['forecast_seconds']))
  if not new:break
  cost['admission_policy']='ADMISSION_FREEZE.json, settlement only before any grade';write(R/'COST.json',cost);freeze();cfg=read(R/'GATE_FREEZE.json');cfg['scientific_files']['scripts/naming951_moregates.py']=sha(Path(__file__));cfg['admission_freeze_sha256']=sha(R/'ADMISSION_FREEZE.json');write(R/'GATE_FREEZE.json',cfg)
  receipt=dict(batch=batch,cells=new,remaining_seconds=remaining,planned_seconds=planned,freeze_sha256=sha(R/'GATE_FREEZE.json'),before_generation=True);write(R/f'ADMISSION_BATCH{batch}.json',receipt);shutil.copyfile(R/'GATE_FREEZE.json',R/f'GATE_FREEZE_BATCH{batch}.json');run_more(set(new));admissions.append(receipt)
 write(R/'ADMISSIONS.json',dict(batches=admissions,before_any_grading=True,initial_cells=read(R/'INITIAL_GATE_FREEZE.json')['cells'],final_cells=read(R/'GATE_FREEZE.json')['cells'],no_repeated_outputs=len(read(R/'GATE_SEAL.json')['outputs'])==len({x['name']for x in read(R/'GATE_SEAL.json')['outputs']})))
if __name__=='__main__':stage('stage3_settled_moregates',main)
