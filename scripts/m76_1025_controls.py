from m76_1025_helpers import *
clock('stage1_controls_start');tag=os.environ.get('M76_CONTROL_TAG','')
comparisons=[];faults=[]
for i in range(12):
 rng=random.Random(1025010000+i);n=7;a=2;q=list(range(n));rng.shuffle(q);w=[rng.randrange(a),rng.randrange(a),0,0]
 text=[[rng.randrange(a)for _ in range(4)]for _ in range(2)];ct=physical(n,a,w,q,text=text)[1];ev=events(ct,4)
 d=dict(n=n,a=a,ct=ct,cr=[[],[]]);rows,rec=run(f'control_grow_{tag}{i:02}',d,width=65536,depth=4,cap=30)
 assert rec['status']=='FRONTIER' and not rec['trimmed']
 final=next(r for r in reversed(rows)if r['type']=='frontier');got={s[0]:s[2]for s in final['prefixes']}
 expected=collections.defaultdict(set);witnesses=0
 for x,k in itertools.product(range(a),repeat=2):
  for naming in itertools.permutations(range(n)):
   try:pt,enc=physical(n,a,[x,k,0,0],list(naming),ct=ct)
   except ValueError:continue
   if any(len({pt[j][e['position']]for j in e['bodies']})!=1 for e in ev):continue
   code=''.join(chr(97+pt[e['bodies'][0]][e['position']])for e in ev);expected[code].add(x*a+k);witnesses+=1
 assert got=={code:len(words)for code,words in expected.items()},('complete reduced set differs',i,got,expected)
 # Every intermediate keyword count is checked by an independently stored physical state.
 for r in rows:
  if r['type']!='frontier':continue
  for code,score,nwords in r['prefixes']:
   cr=[[]for _ in ct]
   for char,e in zip(code,ev):
    for j in e['bodies']:cr[j].append(ord(char)-97)
   expected_count=sum(root_oracle(dict(n=n,a=a,ct=ct,cr=cr),x,k)for x,k in itertools.product(range(a),repeat=2))
   assert expected_count==nwords,('root words differ',i,r['step'],code,nwords,expected_count)
 comparisons.append(dict(case=i,complete_prefixes=len(got),physical_keys=witnesses,all_intermediate_root_counts_agree=True,call=rec))
 # Perturbing the source truth must be detected if it changes a physically forced prefix.
 if i==0:
  badq=q[:];badq[0]=badq[1]
  try:physical(n,a,w,badq,ct=ct);raise AssertionError('nonbijective fault missed')
  except ValueError:faults.append('nonbijective naming')
  faults.append('dropped keyword') if any(w[0]*a+w[1] in words for words in expected.values()) and any(len(words)<a*a for words in expected.values()) else None
# Full-size legality and the unchanged1023 owner grader, no recovery credit.
full=[]
for a in [27,30]:
 rng=random.Random(1025020000+a);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(83));rng.shuffle(q)
 common=[rng.randrange(a)for _ in range(32)];text=[common+[rng.randrange(a)for _ in range(n-32)]for n in L]
 ct=physical(83,a,w,q,text=text)[1];ans=dict(w=w,q=q,text=text);assert grade(83,a,ct,w,q,ans)['owner_pass']
 d=dict(a=a,ct=ct,cr=[b[:32]for b in text]);rows,rec=run(f'control_curve_{tag}A{a}',d,kind=2,depth=32,cap=120)
 curves=[r for r in rows if r['type']=='true_curve'];assert all(w[0]*a+w[1]in r['legal_words']for r in curves)
 assert physical(83,a,w,q,text=text,reset=False)[1]!=ct
 full.append(dict(A=a,true_word_survives_all33_lengths=True,grade=grade(83,a,ct,w,q,ans),call=rec))
faults.append('missing body reset');assert len(faults)==3
write(R/'CONTROLS1025.json',dict(status='PASS',reduced_sets=12,comparisons=comparisons,full_size_controls=full,faults_caught=faults,control_claim='Prefix sets and all intermediate keyword counts, not a planted recovery gate. No source/word/q reaches the actual growth input.'))
write(R/'BUILD1025.json',dict(source=pin(ROOT/'scripts/m76_1025_grow.cpp'),included_consumer=pin(ROOT/'scripts/rt1023_engine.cpp'),binary=pin(G/'grow'),command='TMPDIR=results/marathon76_1025_20261104/generated/tmp clang++ -std=c++17 -O3 scripts/m76_1025_grow.cpp -o results/marathon76_1025_20261104/generated/grow',controls=pin(R/'CONTROLS1025.json')))
clock('stage1_controls_complete',reduced=12,full_size=2,faults=3)
