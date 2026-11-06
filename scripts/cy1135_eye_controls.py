"""Batch naming and independent physical-prefix controls, then synthetic price."""
from cy1135_eye_engine import *
from cy1135_language import strict_null

def qualify():
 clock('batch_certificate_controls_before');attach();build_eye();reduced=[];parts=[]
 for i in range(12):
  family=['FINITE','DECK'][i%2];n=7;A=2;mask=i%4;rng=random.Random(1135200000+i);key=[rng.randrange(1,n),rng.randrange(n)];pt=[[rng.randrange(A) for _ in range(3)]];ct=literal(family,mask,key,pt,n,A)
  if i%3==0:ct[0][i%3]=rng.randrange(n)
  expected={}
  for u in range(1,n):
   for v in range(n):
    for w in itertools.product(range(A),repeat=3):
     if literal(family,mask,[u,v],[w],n,A)==ct:expected[u,v]=[list(w)];break
  rec,sol=batch(family,mask,ct,f'batch_reduced_{i}',n,A);actual={tuple(s['key']):s['plaintext'] for s in sol};assert rec['status']=='COMPLETE' and actual==expected
  reduced.append(dict(case=i,family=family,mask=mask,exact_all42key_text_sets_agree=True,keys=len(actual)))
  missing=[g if rng.randrange(3) else -1 for g in ct[0]];oracle=[]
  for u in range(1,n):
   for v in range(n):
    for w in itertools.product(range(A),repeat=3):
     cy=literal(family,mask,[u,v],[w],n,A)[0]
     if all(g<0 or cy[t]==g for t,g in enumerate(missing)):oracle.append(([u,v],list(w)));break
  r=partial(family,mask,missing,n,A);assert (r['status']=='SAT')==bool(oracle) and r['status']!='CAPPED'
  if oracle:assert r['key']==oracle[0][0]
  parts.append(dict(case=i,family=family,mask=mask,partial=missing,exhaustive_exists=bool(oracle),native_status=r['status'],independent_literal_key_word=True))
 faults=[]
 for family in ['FINITE','DECK']:
  premise=dict(family=family,n=7,A=2,mask=3,proof='The27bankargumentreducesBto{0,3};allRorTRTsuccessorreadbanksaredisjointfromB. Henceadjacentidenticalglyphisimpossibleunderanyinjectiveaffinenaming. Independentlyenumerateevery42keyand4sourcewordpairsbeforebatchcalls.')
  assert all((lambda cy:cy[0]!=cy[1])(literal(family,3,[u,v],[w],7,2)[0]) for u in range(1,7) for v in range(7) for w in itertools.product(range(2),repeat=2))
  write(R/f'BATCH_FAULT_PREMISE_{family}_1135.json',premise);rec,sol=batch(family,3,[[2,2]],f'batch_fault_{family}',7,2);r=partial(family,3,[2,2],7,2);assert rec['status']=='COMPLETE' and not sol and r['status']=='UNSAT';faults.append(dict(family=family,batch_empty=True,independent_partial_empty=True))
 write(R/'BATCH_CERTIFICATE_CONTROLS1135.json',dict(status='PASS',reduced=reduced,partial=parts,proven_faults=faults,disagreements=0,Eye_reads=0));checkpoint('stage3 batched complete key sets and independent physical-prefix certificates qualify')

def price():
 clock('eye_price_before');rows=[]
 with (G/'part_deck_screen.jsonl').open() as fh:
  for line in fh:
   r=json.loads(line)
   if r['status']=='ADMITTED':rows.append(r)
   if len(rows)==2:break
 assert len(rows)==2;inputs=[];records=[];proofs=[]
 write(R/'PRICE_PROTOCOL1135.json',dict(before_price_calls=True,designs=[r['id'] for r in rows],source='Reuse the two already sealed natural-prose power plaintexts solely for implementation/price; no fresh or owner-gate credit. Reencode under two admittedDECKrules with new deterministic uniform names1135220000-1.',names=6806,strict_null_seeds=list(range(1135230000,1135230004)),certificate_price='For each parent, replace clock11bythefirstglyph0..82makingits12cellprefiximpossible;thenindependentlyderiveandverifyadeletionminimalcore. This is a synthetic fault only.',cap_seconds=30,core_cap_seconds=10,forecast='Twice the slowestcomplete fivecensus call cost plus twice the slowest full minimal-core cost per design; include all designs, allfour parentnulls and certificates.60minutecomputeceiling;rank by maskwitnesssize then ID.',Eye_reads=0));checkpoint('stage3 freeze synthetic batch price before Eye plan')
 for case,row in enumerate(rows):
  answer=read(G/f'answers/power_plant_{case}.json');rng=random.Random(1135220000+case);key=[rng.randrange(1,83),rng.randrange(83)];pt=answer['plaintext'];ct=native_encode(row['family'],row['mask'],key,pt);assert literal(row['family'],row['mask'],key,pt)==ct;ip=G/f'inputs/price_plant_{case}.json';write(ip,dict(ciphertext=ct));inputs.append(dict(row=row,ct=ct));rec,sol=batch(row['family'],row['mask'],ct,f'price_plant_{case}');assert rec['status']=='COMPLETE' and any(s['key']==key and s['plaintext']==pt for s in sol)
  for s in sol:assert literal(row['family'],row['mask'],s['key'],s['plaintext'])==ct
  records.append(dict(kind='plant',case=case,id=row['id'],call=rec,input=pin(ip),true_key_retained=True,all_returned_keys_literal=True))
  # This input is synthetic; its core supplies timing only, never Eye facts.
  bad=ct[0][:12];chosen=None
  for g in range(83):
   trial=bad[:];trial[11]=g;r=partial(row['family'],row['mask'],trial)
   if r['status']=='UNSAT':chosen=trial;break
  assert chosen is not None,'No12cellfaultpriced';tick=time.monotonic();proof=minimal(row['family'],row['mask'],chosen);assert proof['status']=='UNSAT' and proof['deletion_minimal'];seconds=time.monotonic()-tick;pp=G/f'price_core_{case}.json';write(pp,proof);proofs.append(dict(case=case,id=row['id'],seconds=seconds,certificate=pin(pp)))
 for i in range(4):
  parent=inputs[i%2];row=parent['row'];ct,cert=strict_null(parent['ct'],1135230000+i);cp=G/f'price_null_{i}_cert.json';write(cp,cert);ip=G/f'inputs/price_null_{i}.json';write(ip,dict(ciphertext=ct));rec,sol=batch(row['family'],row['mask'],ct,f'price_null_{i}');assert rec['status']=='COMPLETE';records.append(dict(kind='null',case=i,id=row['id'],call=rec,input=pin(ip)))
 perdesign=2*(5*max(r['call']['seconds'] for r in records)+max(p['seconds'] for p in proofs));write(R/'PRICE1135.json',dict(status='COMPLETE',records=records,certificates=proofs,conservative_seconds_per_design=perdesign,compute_ceiling=3600,formula='2*(5*maxobservedcensusseconds+maxobservedfullcoreseconds)',Eye_reads=0));clock('eye_price_complete',seconds_per_design=perdesign);checkpoint('stage3 price all6806names fiveparents and complete minimal-core certification')
if __name__=='__main__':qualify();price()
