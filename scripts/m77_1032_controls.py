from m77_1032_models import *
import shutil
clock('stage2_before');shutil.copy2(H19/'generated/batch_engine',G/'engine')
assert sha(G/'engine')==read(ROOT/'results/hybrid_naming_1019_20261104/BUILD1019.json')['binary_sha256']
ctx=dict(random=random,itertools=itertools,collections=collections,GEN=G,LENGTHS=L,SHAPE=SHAPE)
definitions(ROOT/'scripts/rt1023_sources.py',['target_lcp','lcp','plant_text'],ctx)
tree=ast.parse((ROOT/'scripts/rt1023_sources.py').read_text());ctx['COPIES']=next(ast.literal_eval(n.value)for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets))
books=[b for b in read(ROOT/'results/marathon76_1025_20261104/RESERVATIONS1025.json')['new_books']if b['role']=='pilot']
for b in books:
 src=ROOT/f'results/marathon76_1025_20261104/generated/books/A{b["A"]}_{b["book"]}.txt';assert sha(src)==b['normalized_sha256'];shutil.copy2(src,G/'books'/src.name)
allrows=[];allfaults=[];full=[];replay_chars=0
for model in MODELS:
 for n,a in [(6,2),(83,27),(83,30)]:table(model,n,a)
 for mutant in ['inverse_pull','identity_zero','swapped_letters']:table(model,6,2,mutant)
 fixtures=[]
 for i in range(12):
  rng=random.Random(1032010000+i);n=6;a=2;w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(n));rng.shuffle(q)
  text=[[rng.randrange(a)for _ in range(5)]for j in range(2)];ct=physical(model,n,a,w,q,text=text)[1];cr=[b[:i%3]for b in text]
  expected=set()
  for x,k in itertools.product(range(a),repeat=2):
   for naming in itertools.permutations(range(n)):
    try:pt,enc=physical(model,n,a,[x,k,0,0],list(naming),ct=ct)
    except ValueError:continue
    if all(b[:len(c)]==c for b,c in zip(pt,cr)):expected.add((x,k,*naming))
  p=packet(ct,cr,a,n,en=1);hs,rec=call(f'control_{model}_{i:02}',model,p);got={(h['keyword'][0],h['keyword'][1],*h['q'])for h in hs}
  assert rec['status']in['EXHAUSTIVE','EMPTY']and got==expected,(model,i,len(got),len(expected))
  for h in hs:
   dec=decode(model,n,a,h['keyword'],h['q'],ct);ind,enc=physical(model,n,a,h['keyword'],h['q'],ct=ct);assert dec==ind and enc==ct;replay_chars+=sum(map(len,ct))
  fixtures.append(dict(case=i,p=p,expected=expected));allrows.append(dict(model=model,case=i,complete_keys=len(expected),call=rec))
 # Brute-force fault selection precedes calling the faulty consumer. Each
 # mutated action table must be a valid permutation table and change answers.
 for mutant in ['inverse_pull','identity_zero','swapped_letters']:
  data=(G/f'{model}_N6_A2_{mutant}.actions').read_bytes();chosen=None
  for f in fixtures:
   p=f['p'];bad=set()
   for x,k in itertools.product(range(2),repeat=2):
    acts=[list(data[((x*2+k)*2+z)*6:((x*2+k)*2+z+1)*6])for z in range(2)]
    for q in itertools.permutations(range(6)):
     valid=True
     for ct,cr in zip(p['ct'],p['cr']):
      deck=list(range(6));pt=[]
      for g in ct:
       z=next((z for z in range(2)if deck[3*z]==q[g]),None)
       if z is None:valid=False;break
       pt.append(z);deck=[deck[v]for v in acts[z]]
      if not valid or pt[:len(cr)]!=cr:valid=False;break
     if valid:bad.add((x,k,*q))
   if bad!=f['expected']:chosen=(f,bad);break
  assert chosen is not None,('FAILED_CONTROL_NO_SENSITIVE_FAULT',model,mutant)
  f,bad=chosen;hs,rec=call(f'fault_{model}_{mutant}',model,f['p'],mutant=mutant);got={(h['keyword'][0],h['keyword'][1],*h['q'])for h in hs}
  assert got==bad and got!=f['expected'];allfaults.append(dict(model=model,mutant=mutant,case=f['case'],normal_keys=len(f['expected']),fault_keys=len(bad),symmetric_difference=len(bad^f['expected']),caught=True,call=rec))
 for i,b in enumerate(books):
  a=b['A'];rng=random.Random(1032020000+i);text,source=ctx['plant_text'](b['book'],a,1032030000+i);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(83));rng.shuffle(q);ct=physical(model,83,a,w,q,text=text)[1]
  assert decode(model,83,a,w,q,ct)==text;assert all(x!=y for row in ct for x,y in zip(row,row[1:]));assert physical(model,83,a,w,q,text=text,reset=False)[1]!=ct
  p=packet(ct,text,a,cap=30,limit=1);hs,rec=call(f'full_{model}_{i}',model,p);assert hs
  gr=grade(model,a,ct,hs[0]['keyword'],hs[0]['q'],dict(text=text,w=w,q=q));assert gr['owner_pass']and gr['correct']==1027;replay_chars+=1027
  write(G/f'answers/control_{model}_{i}.json',dict(model=model,A=a,text=text,w=w,q=q,ct=ct,source=source))
  full.append(dict(model=model,case=i,A=a,grade=gr,call=rec,book=b['book']))
# Replay the pinned independent1023 grader and1011 exact/leading certificates
# on BASE A4 only. Changed puzzle rules receive their own direct two-key proof.
base=dict();definitions(ROOT/'scripts/rt1023_common.py',['readers','action','physical','grade'],base)
ph={};definitions(ROOT/'scripts/hy1019_physical.py',['physical_key','encrypt','decode'],ph)
cert=dict(MODEL='M61_A4',digest=digest,**ph);definitions(ROOT/'scripts/tq1011_certificate.py',['legal','construct','certificate','passes'],cert)
cal=[]
for a in [27,30]:
 rng=random.Random(1032040000+a);q=list(range(83));rng.shuffle(q);w=[1,2,0,0];text=[[0]+[rng.randrange(a)for _ in range(n-1)]for n in L];ct=base['physical'](83,a,w,q,text=text)[1];ans=dict(w=w,q=q,text=text)
 assert base['grade'](83,a,ct,w,q,ans)['owner_pass'];assert cert['passes'](cert['certificate'](ans,ans,ct,a))
 alt,proof=cert['construct'](ans,1,a);c=cert['certificate'](alt,ans,ct,a);assert cert['passes'](c)and c['correct']==1018
 cal.append(dict(A=a,independent1023=True,exact1011=True,leading1011=c['correct']))
write(R/'CONTROLS1032.json',dict(status='PASS',reduced_sets_per_candidate=12,comparisons=allrows,answer_changing_faults=allfaults,exposed_full_size=full,legacy_graders=cal,witness_reencrypted_characters=replay_chars,scope='Control truth recovery is supplied whole-text, not unknown-crib recovery or a gate. No model tuning from these results.'))
write(R/'BUILD1032.json',dict(binary=pin(G/'engine'),unchanged_P1=True,models=pin(ROOT/'scripts/m77_1032_models.py'),tables=[pin(G/f'{m}_N83_A{a}_normal.actions')for m in MODELS for a in[27,30]],commands=[PY+' scripts/m77_1032_controls.py']))
clock('stage2_complete',reduced_sets=24,full_truths=8,faults=6)
