"""Brute-force, settled-member and fresh synthetic inversion controls."""
from m89_1103_science import *

def reduced():
 rows=[];rng=random.Random(1103010000)
 for kind in ['C0','C1']:
  designs=[]
  for z in [2,3]:
   B=[0,z]
   for p in range(5):
    if set(B)&{(a+p+1)%5 for a in B}:continue
    fixed={(a+2+p)%5 for a in B};rest=sorted(set(range(5))-fixed)
    for perm in itertools.permutations(rest) if kind=='C1' else [tuple(rest)]:
     E=list(range(5))
     for a,b in zip(rest,perm):E[a]=b
     designs.append(dict(n=5,bank=B,starts=[2],late=3,phases=[p],tail=[0],early=[E]))
  for case in range(12):
   if case<6:
    p=rng.choice(designs);naming=rng.sample(range(5),5);ct=encoded(p,[[rng.randrange(2) for _ in range(8)]],naming)
   else:
    ct=[[rng.randrange(5) for _ in range(8)]]
    if case==6:ct[0][4]=ct[0][3]
   brute=False;visited=0
   for p in designs:
    T=literal(p,[8]);domains={y:set(range(5)) for y in ct[0]}
    for t,y in enumerate(ct[0]):domains[y]&=set(T[0][t])
    for naming in itertools.permutations(range(5)):
     visited+=1
     if all(naming[y] in d for y,d in domains.items()):brute=True;break
    if brute:break
   result=solve(ct,kind,n=5,A=2,starts=[2],late=3,cap=10)
   assert result['verdict']==('SAT' if brute else 'UNSAT'),(kind,case,result)
   rows.append(dict(kind=kind,case=case,ct=ct,verdict=result['verdict'],designs=len(designs),literal_namings=visited,seconds=result['seconds']))
  assert {r['verdict'] for r in rows if r['kind']==kind}=={'SAT','UNSAT'}
 write(R/'REDUCED1103.json',dict(status='PASS',cases=rows,CP_and_literal_independent=True))

def historical():
 rows=[];chosen=[]
 for dirname,step in [('bs1094',1094),('m88_1098',1098)]:
  seen=set()
  for line in (ROOT/f'generated/{dirname}/calls{step}.jsonl').read_text().splitlines():
   c=json.loads(line);label=c['label']
   if '_eye_' in label.lower() or label.lower().startswith('eye'):continue
   if c['status']!='COMPLETE':continue
   if step==1094 and not label.startswith('FAMILY_gate_plant'):continue
   if step==1098 and not any(label.startswith(k+'_gate_plant') for k in ['REED16','ROTOR4','OFFSET4']):continue
   d=read(ROOT/c['input']['path']);m=d['recipe'];key=(step,m['name'])
   if key in seen:continue
   seen.add(key);chosen.append((step,c,d))
  assert len(seen)==(351 if step==1094 else 48),(step,len(seen))
 for step,c,d in chosen:
  m=d['recipe'];ct=d['ciphertext'];n=m['n'];B=m['bank'];ph=[0]*9
  if step==1098 and m['family']=='OFFSET4':ph=[0]+[(m['key']>>((b-1)%4))&1 for b in range(1,9)]
  shifts=[0]+[((7*b+1)+(3 if step==1098 and m['family']=='OFFSET4' else 1+((m['key']>>((b-1)%4))&1) if step==1098 and m['family']=='ROTOR4' else 0))%(n-len(B)) for b in range(1,9)]
  p=dict(n=n,bank=B,starts=[49]*9 if step==1098 else SWITCH,late=49,phases=ph,tail=shifts,early=[list(range(n)) for _ in range(9)])
  T=literal(p,list(map(len,ct)));r=fixed_tables(T,ct,n);want='SAT' if c['classes'] else 'UNSAT';assert r['verdict']==want,(c['label'],r['verdict'],want)
  rows.append(dict(step=step,label=c['label'],member=m['name'],verdict=want,input=c['input'],parameters=p))
 # A deterministic sample from the 1102 retained catalogue, on both exposed parents.
 cat=read(ROOT/'results/phasefork_1102_20261106/CATALOGUE1102.json');members=read(ROOT/cat['members']['path']);ex=read(ROOT/'generated/ph1102/catalogue_screen.json')['exposed']
 ns=dict(globals(),FAMILIES=['PHASE_AFTER_FORK','EARLY_FIXED_BOUNDARY_SWAP'])
 defs(ROOT/'scripts/ph1102_models.py',{'swap_pair','table_part','bit_for','table'},ns)
 for ent in random.Random(1103012000).sample(members,32):
  m=ent['member'];T=ns['table'](m)
  # Frozen price calls hold the exact historical ciphertext and recorded census status.
  price=next(x for x in read(ROOT/'results/phasefork_1102_20261106/PRICE_PILOT1102.json')['cases'] if x['family']==m['family'])
  calls=read(ROOT/price['result']['member_calls']['path']);call=next(x for x in calls if x['member']['name']==m['name'])
  sample=ex[price['case']];true=next(e['member'] for e in members if e['member']['name']==price['true_member']);TT=ns['table'](true)
  ct=[[sample['naming'][TT[b][t][a]] for t,a in enumerate(row)] for b,row in enumerate(sample['plaintext'])];r=fixed_tables(T,ct,83)
  if call['status']=='COMPLETE':assert r['verdict']==('SAT' if call['classes'] else 'UNSAT')
  p=dict(n=83,bank=m['bank'],starts=m['switches'],late=49,phases=[ns['bit_for'](m,b) if m['family']=='PHASE_AFTER_FORK' else 0 for b in range(9)],tail=[0]+[(7*b+1)%56 for b in range(1,9)],early=[list(range(83)) for _ in range(9)])
  if m['family']=='EARLY_FIXED_BOUNDARY_SWAP':
   for b in range(1,9):
    if ns['bit_for'](m,b):
     a,z=ns['swap_pair'](83,tuple(m['bank']),m['switches'][b],b);p['early'][b][a],p['early'][b][z]=z,a
  assert literal(p,L)==[list(map(list,row)) for row in T]
  rows.append(dict(step=1102,member=m['name'],verdict=r['verdict'],historical_status=call['status'],exposed_case=price['case'],parameters=p))
 out=G/'controls/historical.json';write(out,dict(rows=rows));write(R/'SETTLED_CONTROLS1103.json',dict(status='PASS',members=len(rows),by_step=dict(collections.Counter(x['step'] for x in rows)),literal_table_specialization=True,receipt=pin(out),qualification='Parameters fixed first, then exact SAT injective-site assignment on exposed synthetic packets. UNKNOWN historical calls are never asserted UNSAT. No historical Eye packet read.'))

def plants():
 clock('stage1_fresh_sources_before');books=sources(8);checkpoint('stage1 reserve eight new public prose sources before controls')
 rows=[]
 for i,b in enumerate(books):
  kind='C0' if i<4 else 'C1';seed=1103020000+i;p=random_params(seed,kind);pt,prov,copies=source_join(seed,(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(seed+100).shuffle(sig);ct=encoded(p,pt,sig)
  T=literal(p,L);fixed_result=fixed_tables(T,ct,83);assert fixed_result['verdict']=='SAT'
  out=G/f'controls/fresh{i}.json';write(out,dict(kind=kind,seed=seed,parameters=p,naming=sig,plaintext=pt,ciphertext=ct,provenance=prov,book=b['book']))
  clock('stage1_fixed_call_before',kind=kind,case=i)
  r=solve(ct,kind,cap=30,fixed=p,count=1);assert r['verdict']=='SAT',(kind,i,r)
  rows.append(dict(kind=kind,case=i,book=b['book'],artifact=pin(out),fixed_true_parameters=r))
  write(R/'FRESH_CONTROLS1103.json',dict(status='IN_PROGRESS',rows=rows))
 write(R/'FRESH_CONTROLS1103.json',dict(status='PASS',rows=rows,plants=8,true_parameters_certified=8,qualification='These are exposed existence controls, not blind recovery gates. Fixing true design parameters permits a different legal naming.'))

if __name__=='__main__':globals()[sys.argv[1]]()
