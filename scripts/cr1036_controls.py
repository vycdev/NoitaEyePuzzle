from cr1036_models import *
from cr1036_physical import physical,geometry,physical_table
clock('stage1_controls_before')
models=read(R/'PRICING1036.json')['admitted'];assert len(models)>=4
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/cr1033_checker.cpp'),'-o',str(G/'physical_checker')],check=True)
rng=random.Random(1036100000);sample=set(rng.sample(models,min(10,len(models))))
# Cover every distinct generator branch in addition to the frozen random sample.
paths={}
for m in models:
 s=SPECS[m];v=next(v for v in VARIANTS if v['id']==m);field=v['change']['field'];path=field
 if field in ['omit','index','order']:path+=':'+str(v['change']['value'])
 paths.setdefault(path,m)
sample.update(paths.values());write(R/'CONTROL_PROTOCOL1036.json',dict(status='FROZEN_BEFORE_CONTROLS',random_seed=1036100000,random_at_least10=True,selected=sorted(sample),unique_paths=paths,tiny_cases_per_variant=12,full_truths_per_variant=2,faults=['inverse_pull','identity_zero','swapped_letters'],fault_selection='For first sampled variant with a sensitive brute-force fixture; search the12frozen cases; do not claim insensitive corruption caught.',eye_payload_read=False))
source=read(OG/'answers/control_PRETURN_0.json')['text'];summaries=[];reduced=[];faults=[];truths=[];tables=[]
for mi,m in enumerate(models):
 clock('stage1_control_variant',model=m)
 pt=physical_table(m);assert pt.read_bytes()==tablepath(m).read_bytes(),('PHYSICAL_TABLE_MISMATCH',m);tables.append(dict(model=m,rows=27**3,table=pin(tablepath(m)),physical_table=pin(pt),all_rows_agree=True))
 if m in sample:
  n=8 if next(v for v in VARIANTS if v['id']==m)['group']=='RESERVE'else 7;a=3;table(m,n,a);physical_table(m,n,a);fixtures=[]
  for i in range(12):
   rng=random.Random(1036110000+100*mi+i);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(n));rng.shuffle(q);text=[[rng.randrange(a)for _ in range(6+j)]for j in range(3)];ct=physical(m,n,a,w,q,text=text)[1]
   if i%4==3:ct[-1][-1]=(ct[-1][-1]+1)%n
   fixtures.append(packet(ct,text,a,n))
  brute,bc=batch('brute_'+m,m,fixtures,independent=True,brute=True);out,rec=batch('tiny_'+m,m,fixtures)
  assert all(b['status']==o['status']=='ROOT_CENSUS'and b['survivor_ids']==o['survivor_ids']for b,o in zip(brute,out)),('TINY_MISMATCH',m)
  reduced.append(dict(model=m,n=n,cases=12,brute=bc,census=rec,roots=[b['survivor_ids']for b in brute]))
  for mut in ['inverse_pull','identity_zero','swapped_letters']:
   if any(f['fault']==mut for f in faults):continue
   table(m,n,a,mut);bad,brec=batch('fault_brute_'+m+'_'+mut,m,fixtures,independent=True,brute=True,mutant=mut)
   chosen=next((i for i,(b,g)in enumerate(zip(brute,bad))if b['survivor_ids']!=g['survivor_ids']),None)
   if chosen is None:continue
   got,grec=batch('fault_'+m+'_'+mut,m,[fixtures[chosen]],mutant=mut)
   assert got[0]['survivor_ids']==bad[chosen]['survivor_ids']!=brute[chosen]['survivor_ids']
   faults.append(dict(model=m,fault=mut,case=chosen,caught=True,normal_roots=brute[chosen]['survivor_ids'],fault_roots=got[0]['survivor_ids'],brute=brec,census=grec))
 tests=[];roots=[]
 for i in range(2):
  rng=random.Random(1036120000+100*mi+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);ct=physical(m,83,27,w,q,text=source)[1];assert physical(m,83,27,w,q,ct=ct)[0]==source
  write(G/f'answers/truth_{m}_{i}.json',dict(w=w,q=q,text=source,ct=ct));roots.append(27*w[0]+w[1]);tests.append(packet(ct,[b[:s]for b,s in zip(source,SHAPE)]))
 out,rec=batch('truth_'+m,m,tests);ind,irec=batch('truth_ind_'+m,m,tests,independent=True)
 assert all(o['status']==b['status']=='ROOT_CENSUS'and t in o['survivor_ids']and o['survivor_ids']==b['survivor_ids']for t,o,b in zip(roots,out,ind)),('TRUTH_FALSE_DEATH',m)
 truths.append(dict(model=m,roots=roots,results=out,census=rec,physical=irec,characters=2054));summaries.append(dict(model=m,status='PASS',tiny_sets=12 if m in sample else 0,full_truths=2))
 write(R/'CONTROLS1036.json',dict(status='IN_PROGRESS',summaries=summaries,reduced=reduced,faults=faults,truths=truths,tables=tables))
assert len(faults)==3
write(R/'CONTROLS1036.json',dict(status='PASS',passing_variants=models,summaries=summaries,reduced=reduced,faults=faults,truths=truths,tables=tables,scope='Independent physical-position table construction and independent forward-position root checker; full-crib reduced sets against complete-key brute force. Root survival at full size is necessary compatibility only, not complete-key existence. No unknown-key recovery or owner-gate credit.'))
clock('stage1_complete',passing=len(models),brute_variants=len(sample),faults=len(faults),truths=2*len(models))
