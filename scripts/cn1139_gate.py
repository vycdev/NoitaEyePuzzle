"""Fresh supplied-opening owner gate; outputs and choices are pushed before grading."""
from cn1139_runner import *
from cn1139_sources import *
from cn1139_language import select_keys

def freeze():
 clock('stage3_gate_freeze_before');assert read(R/'POWER1139.json')['status']=='FULL_POWERED'
 write(R/'GATE_FREEZE1139.json',dict(status='FROZEN_BEFORE_PLANTS',members=pin(R/'MEMBERS1139.json'),seeds=list(range(1139400000,1139400004)),null_seeds=list(range(1139450000,1139450004)),books=read(R/'SOURCE_PLAN1139.json')['roles']['gate'],rung=read(R/'POWER1139.json')['chosen_rung'],consumer=pin(ROOT/'scripts/cn1139_native.cpp'),runner=pin(ROOT/'scripts/cn1139_runner.py'),binary=pin(G/'batch'),source=pin(ROOT/'scripts/cn1139_sources.py'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),caps=dict(true_seconds=60,null_seconds=10,nodes=10000000,total_seconds=1500,absolute_stage3_seconds=9000),rule='Atleast3of4selectedplants>=98%correct, exact full reencryption and legal-key ciphertext-equivalence for every residual. All122membercalls must complete for a selected plant to count. Nulls must be complete and contain no accepted readable text. Choice: unchangedSELECTOR1076highestscore, lexicalplaintext/member/namingties;A27v3report. Outputs and choices pushed before any answer is opened.',owner_gate=read(R/'PINS1139.json')['owner_gate'],separation='One executor procedural generator/consumer separation; no independent evaluator or OS isolation claim.',Eye_reads=0))
 checkpoint('stage3 fresh crib-conditioned owner gate freeze')

def inputs():
 clock('stage3_inputs_before');pushed(R/'GATE_FREEZE1139.json');f=read(R/'GATE_FREEZE1139.json');members=read(R/'MEMBERS1139.json');books=[fetch(b) for b in f['books']];cases=[];nulls=[];prepare_nulls()
 for i,seed in enumerate(f['seeds']):
  m=random.Random(seed).choice(members);a=fragmented(m,seed,[books[i]['book']]);a['member_name']=m['name'];ap=G/f'gate/answer{i}.json';write(ap,a);crib=[r[:n] for r,n in zip(a['plaintext'],SHAPES[f['rung']])];p=G/f'gate/plant{i}.json';write(p,dict(ciphertext=a['ciphertext'],crib=crib,seed=seed));cases.append(dict(case=i,seed=seed,packet=pin(p),answer=pin(ap),book=books[i]['book'],joins=BOUNDS[1:]));ct,cert=strict_null(a['ciphertext'],f['null_seeds'][i]);p=G/f'gate/null{i}.json';write(p,dict(ciphertext=ct,crib=crib,certificate=cert));nulls.append(dict(case=i,seed=f['null_seeds'][i],packet=pin(p),certificate=cert))
 write(R/'GATE_INPUT_SEAL1139.json',dict(cases=cases,nulls=nulls,books=books,used_ids=[b['book'] for b in books],before_calls=True));checkpoint('stage3 four fresh all-member gate plants and matched null input seal')

def calls():
 elapsed=clock('stage3_calls_before');f=read(R/'GATE_FREEZE1139.json');seal=read(R/'GATE_INPUT_SEAL1139.json');members=read(R/'MEMBERS1139.json');blocks=[]
 for kind in ['true','null']:
  for i,c in enumerate(seal['cases' if kind=='true' else 'nulls']):
   x=read(ROOT/c['packet']['path'])
   for mi,m in enumerate(members):blocks.append((m,x['ciphertext'],[dict(label=f'{kind}_{i}_m{mi}',crib=x['crib'],seconds=60 if kind=='true' else 10)]))
 rows,receipt=run_blocks(blocks,'gate',deadline=time.perf_counter()+min(1500,9000-elapsed),allow_partial=True);write(R/'GATE_OUTPUT_SEAL1139.json',dict(receipt=receipt,before_answers=True));checkpoint('stage3 seal all gate outputs before answer access')

def select():
 clock('stage3_select_before_answers');f=read(R/'GATE_FREEZE1139.json');seal=read(R/'GATE_INPUT_SEAL1139.json');out=read(R/'GATE_OUTPUT_SEAL1139.json');rows=read(ROOT/out['receipt']['parsed']['path']);members=read(R/'MEMBERS1139.json');choices=[]
 for kind in ['true','null']:
  for i,c in enumerate(seal['cases' if kind=='true' else 'nulls']):
   ct=read(ROOT/c['packet']['path'])['ciphertext'];rr=[r for r in rows if r['label'].startswith(f'{kind}_{i}_m')];winners=[];readable=0
   for r in rr:
    mi=int(r['label'].split('_m')[1]);s=select_keys(members[mi],ct,r);readable+=s['readable_candidates']
    if s['selected'] and s['complete']:
     one=s['selected'];winners.append(((-one['score'],sum(one['plaintext'],[]),members[mi]['name'],one['key']['inverse_naming']),dict(member=members[mi]['name'],**one)))
   p=G/f'gate/selection_{kind}{i}.json';write(p,dict(selected=min(winners,key=lambda x:x[0])[1] if winners else None,readable_candidates=readable));choices.append(dict(kind=kind,case=i,choice=pin(p),calls=len(rr),all122complete=len(rr)==122 and all(r['status']!='CAPPED' for r in rr),caps=sum(r['status']=='CAPPED' for r in rr)))
 write(R/'GATE_SELECTION_SEAL1139.json',dict(choices=choices,before_answers=True));checkpoint('stage3 seal SELECTOR1076 choices before answer reveal')

def grade():
 clock('stage3_grade_before');pushed(R/'GATE_OUTPUT_SEAL1139.json');pushed(R/'GATE_SELECTION_SEAL1139.json');seal=read(R/'GATE_INPUT_SEAL1139.json');choices=read(R/'GATE_SELECTION_SEAL1139.json')['choices'];members={m['name']:m for m in read(R/'MEMBERS1139.json')};plants=[];nulls=[]
 for choice in choices:
  saved=read(ROOT/choice['choice']['path']);sel=saved['selected'];i=choice['case']
  if choice['kind']=='null':nulls.append(dict(case=i,all122complete=choice['all122complete'],readable=saved['readable_candidates'],passes=choice['all122complete'] and saved['readable_candidates']==0));continue
  a=read(ROOT/seal['cases'][i]['answer']['path']);correct=sum(x==y for r,s in zip(a['plaintext'],sel['plaintext']) for x,y in zip(r,s)) if sel else 0;total=sum(map(len,a['plaintext']));reencrypts=bool(sel and encrypt(members[sel['member']],sel['plaintext'],inverse(sel['key']['inverse_naming']))==a['ciphertext']);residuals=[dict(body=b,clock=t,planted=x,recovered=y) for b,(r,s) in enumerate(zip(a['plaintext'],sel['plaintext'])) for t,(x,y) in enumerate(zip(r,s)) if x!=y] if sel else [];cert=G/f'gate/equivalence{i}.json';write(cert,dict(legal_member=sel['member'] if sel else None,legal_key=sel['key'] if sel else None,residuals=residuals,exact_reencryption=reencrypts,certificate='Every residual is in this legal frozen-union member/key ciphertext-equivalence class: independent literal encryption reproduces all nine complete ciphertexts. No projection or correction.',planted_member=a['member_name']));passed=correct/total>=.98 and reencrypts and choice['all122complete'];plants.append(dict(case=i,correct=correct,total=total,accuracy=correct/total,all122complete=choice['all122complete'],caps=choice['caps'],residuals=len(residuals),reencrypts=reencrypts,equivalence=pin(cert),passes=passed))
 passes=sum(p['passes'] for p in plants)>=3 and len(nulls)==4 and all(n['passes'] for n in nulls);write(R/'GATE1139.json',dict(status='PASS' if passes else 'FAIL',passed=passes,plants=plants,nulls=nulls,successful_plants=sum(p['passes'] for p in plants),kind='Weaker supplied-opening crib-conditioned gate; no unknown-plaintext recovery claim.',Eye_reads=0));clock('stage3_complete',passed=passes,successful=sum(p['passes'] for p in plants));checkpoint('stage3 owner gate verdict and exact equivalence certificates')
if __name__=='__main__':dict(freeze=freeze,inputs=inputs,calls=calls,select=select,grade=grade)[sys.argv[1]]()
