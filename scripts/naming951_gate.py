from naming951_native import *
from naming951_parents import standin,structural
from naming951_sources import natural,BIDS

def freeze():
 rows=[]
 for cell in read(R/'COST.json')['selected']:
  rule=cell['rule'];family=cell['family'];ident=f'{rule}_{family}';base=951400000+FAMILIES.index(family)*100000+RULES.index(rule)*10000
  cfg=dict(cell,A=27,seedbase=base,cases=[dict(index=j,kind='PLANT'if j<4 else'NULL',seed=base+j*100,book=BIDS[j]if j<4 else None)for j in range(8)],supplied=0,selection='lexicographic canonical naming parameter then six rule-word values',acceptance='946v3'if rule=='B2'else'LEGALITY',success='>=3/4 texts>=98% plus exact legal re-encryption certificates of all residuals. If plaintext unique, exact required. Every case complete; all nulls zero legal keys.',seal='all cases in all gates saved and sealed before any grading',case_cap_seconds=cell['case_cap_seconds'])
  write(R/f'GATE_CONFIG951_{ident}.json',cfg);p=R/f'GATE951_{ident}.md';p.write_text('# GATE951 '+ident+'\n\nFrozen before generation. Four fresh public-book plants (one verbatim word-aligned window per body), four independently certified synthetic-parent nulls from950 builder. No Eye arrays. Entire frozen naming menu and all six rule-word symbols unknown. '+cfg['success']+' Selection: '+cfg['selection']+'. '+cfg['seal']+'. Null legal keys block regardless of v3. Caps are unresolved and block the gate.\n\n```json\n'+json.dumps(cfg,sort_keys=True,indent=2)+'\n```\n');rows.append(dict(rule=rule,family=family,cell=ident,config_sha256=sha(R/f'GATE_CONFIG951_{ident}.json'),protocol_sha256=sha(p)))
 scientific=['common.py','native.py','engine.cpp','independent.cpp','free.cpp','model.py','sources.py','parents.py','null759.cpp','detect759.cpp','v3.py','gate.py']
 files={f'scripts/naming951_{s}':sha(ROOT/f'scripts/naming951_{s}')for s in scientific};files.update({str(p.relative_to(ROOT)):sha(p)for p in (G/'v3').glob('*')if p.is_file()})
 write(R/'GATE_FREEZE.json',dict(cells=rows,scientific_files=files,menu_sha256=sha(R/'MENU_FREEZE.json'),sources_sha256=sha(R/'SOURCES.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),freeze_before_generation=True,blinding='Input-only engine gets ciphertext and frozen key menu; answer files separated by path; no OS isolation or human-blinding claim.'))

def run():
 cfg=read(R/'GATE_FREEZE.json');assert all(sha(ROOT/p)==v for p,v in cfg['scientific_files'].items());e=Engine();ind=Independent();seals=[];start=time.monotonic()
 for cell in cfg['cells']:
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

def grade():
 seal=read(R/'GATE_SEAL.json');ind=Independent();rows=[];cells=[]
 for sr in seal['outputs']:
  for name in ['input','answer','output']:assert sha(R/sr[name])==sr[name+'_sha256']
  inp=read(R/sr['input']);answer=read(R/sr['answer']);out=read(R/sr['output']);rule=sr['rule'];hits=out['hits'];texts={digest(h['plaintext'])for h in hits}
  for h in hits:assert ind.encrypt(h['plaintext'],h['word'],h['map'],rule)==inp['ciphertext']
  accepted=[h for h in hits if h.get('accepted_v3',True)];accepted.sort(key=lambda h:(h['parameter'],h['word']));chosen=accepted[0]if accepted else None
  row=dict(cell=sr['cell'],name=sr['name'],kind=sr['kind'],keys=len(hits),accepted_keys=len(accepted),texts=len(texts),capped=out['capped'],seconds=out['seconds'],body_depths=out['body_depths'],output_sha256=sr['output_sha256'])
  if sr['kind']=='PLANT':
   right=sum(a==b for a,b in zip(sum(chosen['plaintext'],[]),sum(answer['plaintext'],[])))if chosen else 0;exact=right==1027;equiv=bool(chosen);passed=equiv and right>=math.ceil(.98*1027)and(len(texts)>1 or exact)
   row.update(correct=right,total=1027,exact=exact,accuracy=right/1027,equivalence_certified=equiv,passed=bool(passed),planted_retained=any(h['word']==answer['word']and h['map']==answer['naming']['map']for h in hits))
  else:row['passed']=not hits and not out['capped']
  rows.append(row)
 for config in read(R/'GATE_FREEZE.json')['cells']:
  rr=[r for r in rows if r['cell']==config['cell']];pp=[r for r in rr if r['kind']=='PLANT'];nn=[r for r in rr if r['kind']=='NULL'];success=sum(r['passed']for r in pp);label='INCOMPLETE'if any(r['capped']for r in rr)else'NULL_ACCEPTS'if any(r['keys']for r in nn)else'GATE_PASSES'if success>=3 else'GATE_FAILS'
  cells.append(dict(cell=config['cell'],rule=config['rule'],family=config['family'],label=label,plants_passed=success,plants_exact=sum(r['exact']for r in pp),correct=[r['correct']for r in pp],null_keys=[r['keys']for r in nn],seconds=sum(r['seconds']for r in rr),rows=rr))
 write(R/'GATE_RESULTS.json',dict(cells=cells,rows=rows,seal_sha256=sha(R/'GATE_SEAL.json'),all_sealed_before_grade=True,no_eye_access=True))
if __name__=='__main__':stage('stage3_gate_'+sys.argv[1],{'freeze':freeze,'run':run,'grade':grade}[sys.argv[1]])
