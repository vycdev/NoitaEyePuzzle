"""Synthetic-only catalogue screening, exact puzzle controls and price pilot."""
from ph1102_science import *
from ph1102_independent import physical,brute

def controls():
 rows=[]
 for fi,fam in enumerate(FAMILIES):
  reduced=[];full=[];faults=[];rng=random.Random(1102020000+fi)
  for k in range(10):
   rn=7+k//4;m=member(fam,0,k%4,rn,2);pt=[[rng.randrange(2) for _ in range(12+b)] for b in range(3)];sig=list(range(rn));rng.shuffle(sig)
   T=physical(m,pt);assert table(m,list(map(len,pt)))==[tuple(map(tuple,b)) for b in T]
   ct=[[sig[T[b][t][a]] for t,a in enumerate(row)] for b,row in enumerate(pt)];assert encode(m,pt,sig)==ct
   expected,keys=brute(m,ct);o=census(m,ct,5,65536);assert o['status']=='COMPLETE';actual={tuple(map(tuple,w['text'])) for w in o['witnesses']};assert expected==actual
   for w in o['witnesses']:replay_witness(m,ct,w,T)
   reduced.append(dict(case=k,key=m['key'],n=rn,A=2,all_namings=math.factorial(rn),classes=len(actual),legal_keys=keys,exact=True))
  for k in range(2):
   m=member(fam,k,rng.randrange(512 if fi==0 else 256));pt=[[rng.randrange(27) for _ in range(n)] for n in L];sig=list(range(83));rng.shuffle(sig)
   T=physical(m,pt);assert table(m)==[tuple(map(tuple,b)) for b in T];ct=[[sig[T[b][t][a]] for t,a in enumerate(row)] for b,row in enumerate(pt)];assert encode(m,pt,sig)==ct and inverse(m,ct,sig)==pt
   o=census(m,ct,5,65536,supplied=sig);assert o['status']=='COMPLETE' and o['classes']==1 and o['witnesses'][0]['text']==pt
   p=G/f'controls/{fam}_full{k}.json';write(p,dict(member=m,plaintext=pt,naming=sig,ciphertext=ct));full.append(dict(artifact=pin(p),characters=sum(L),inverse_exact=True))
  base=read(ROOT/full[0]['artifact']['path']);m=base['member'];T=physical(m,base['ciphertext'])
  for j,(b,t,u) in enumerate([(0,61,60),(1,0,1),(8,112,111)]):
   assert not set(T[b][t])&set(T[b][u]);bad=copy.deepcopy(base['ciphertext']);bad[b][t]=bad[b][u]
   cert=certify(m,bad,T,bad[b][t],[(b,t),(b,u)]);p=G/f'controls/{fam}_fault{j}.json';write(p,dict(ciphertext=bad,certificate=cert,proof_before_solver=True));o=census(m,bad,5,65536);assert o['status']=='COMPLETE' and o['classes']==0
   faults.append(dict(proof=pin(p),status=o['status'],classes=o['classes']))
  rows.append(dict(family=fam,reduced=reduced,full=full,faults=faults,status='PASS'))
 write(R/'CONTROLS1102.json',dict(status='PASS',rows=rows,seeds=[1102020000,1102020001]))

def quotient():
 # Exhaust coordinate renamings of a reduced ordered public word, including
 # all uniform initial shifts and all binary body-clock/chart members.
 rows=[]
 for fam in FAMILIES:
  normalized={};unnormalized={};pairs=0
  for k in range(8):
   m=member(fam,0,k,7,2);w=[x for b in table(m,[8]*3) for r in b for x in r];sig=tuple(pattern(w));normalized[k]=sig
   for theta in range(7):
    shifted=[(x+theta)%7 for x in w];count=0
    for perm in itertools.permutations(range(7)):
     if all(perm[x]==y for x,y in zip(w,shifted)):count+=1
    assert count==1;unnormalized[k,theta]=tuple(pattern(shifted));pairs+=5040
  assert all(unnormalized[k,t]==normalized[k] for k in normalized for t in range(7))
  rows.append(dict(family=fam,n=7,members=8,initial_shifts=7,coordinate_permutations_checked=pairs,normalized_distinct=len(set(normalized.values())),gauge_exact=True))
 write(R/'KEY_QUOTIENT1102.json',dict(status='PASS',reduced=rows,global_shift_factor=83,bank0=0,initial_clock=0,phase_vector_not_quotiented='A uniform post-fork bit is not a uniform coordinate shift: switches differ, and the common starting chart fixes it. No such quotient taken.',proof='Translating every output site and conjugating every chart by the same shift is absorbed by the free naming. Normalize the common initial shift and B0 to zero. In body0 alone the first49ordered tables are B+t for every member. Its rank0 fixes sites0..48, every rank interval meets these because98>83, forcing every normalized ordered bank offset. Thus bank geometries distinct. Within one geometry body0first49tables cover all83sites, forcing any source-preserving coordinate relabelling to identity. Distinct stored normalized tables are therefore distinct keys; duplicate tables are removed explicitly. Unused glyph completions are quotiented by the unchanged census.'))

def prepare():
 clock('stage1_before');pushed(R/'PINS1102.json')
 definition=dict(before_any_screen=True,base_pairs=PAIRS,base_count=len(PAIRS),choice='Six named1094banks with prior supplied/free naming gates, plus gated1098OFFSET4bank. All have25gaps3and2gaps4, so an inserted tick2 cannot cause a double. Other1098banks with gap2 are omitted because a phase jump2 lacks this no-double proof. This is a bounded seven-bank catalogue, not all351geometries.',families=[dict(name=FAMILIES[0],candidates=7*512,keys='All9independentbinarypostforkphasebits; common initial clockshift normalized0.'),dict(name=FAMILIES[1],candidates=7*256,keys='All8independentbinaryearlytranspositions,bodies1..8;body0identity. Deterministic transposition selected outside the switch bank, composed after the late1094chart.')],switches=SWITCHES,late_switch=49,screens=['1054scalarinvariantsonbothfixednaturalplants','exactUNARY_SCREEN1100Fadmission','1085copiedtransportonbothplants'],filter='Every retained member must pass all three in order; no Eye packet consulted. Each switch is strictly after every required shared-opening fork; E1/W1unchangedthrough48.',maximum_total_members=5376,whole_family_unary_seconds_limit=2700,cap_seconds=30,class_cap=65536,workers=1,decoder='unchanged1091/1094free-naming matching census with new complete public rule-table adapter',pilot_cases=2,selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),source='Two already exposed1094FAMILYplants, unchanged text/source/naming. No fresh recovery credit.',null_seeds=[1102040000+k for k in range(4)],owner_gate='3/4>=98% plus legal ciphertext-equivalent residuals, exact9bodyreencryption, uniqueplaintext exact; all4strictnulls no readable text; any capped family call unresolved; freeze before freshplants and seal before answers.')
 write(R/'CATALOGUE_PLAN1102.json',definition);checkpoint('stage1 freeze synthetic catalogue plan before screens')
 controls();quotient();build_detectors()
 old=ROOT/'results/banksweep_1094_20261106/FAMILY_INPUT_SEAL1094.json';exposed=[]
 for c in read(old)['cases'][:2]:
  a=read(ROOT/c['answer']['path']);exposed.append(dict(plaintext=a['plaintext'],naming=a['naming'],answer_pin=pin(ROOT/c['answer']['path'])))
 rows=[];kept=[];signatures=set();stats=collections.Counter();tick=time.monotonic()
 for fi,fam in enumerate(FAMILIES):
  clock('stage1_family_before',family=fam)
  for g in range(7):
   for k in range(512 if fi==0 else 256):
    m=member(fam,g,k);T=table(m);r=dict(family=fam,geometry=g,key=k);checks=[];cts=[]
    # Every table is source-injective and every adjacent occupied set disjoint.
    assert all(len(set(xs))==27 for b in T for xs in b)
    assert all(not set(a)&set(b) for body in T for a,b in zip(body,body[1:]))
    for c in exposed:
     ct=encode(m,c['plaintext'],c['naming']);f=invariant_facts(ct,0);checks.append(f);cts.append(ct)
    r['invariants']=checks
    if not all(c['pass'] for c in checks):r['status']='1054_INVARIANT_REJECT'
    else:
     screen=unary_screen(T);r['F']=screen
     if not screen['admits_F']:r['status']='F_REJECT'
     else:
      ms=[measures(ct,COPIES)[0] for ct in cts];r['transport']=ms
      ok=[all(v for z,v in transport_facts(x).items() if z in ['copies','non_identity','detected','merged','closures','noncommuting']) for x in ms]
      if not all(ok):r['status']='1085_TRANSPORT_REJECT'
      else:
       digest=hashlib.sha256(canon(T).encode()).hexdigest()
       if digest in signatures:r['status']='DUPLICATE_TABLE'
       else:signatures.add(digest);r['status']='RETAINED';r['table_sha256']=digest;kept.append(dict(member=m,table_sha256=digest))
    stats[fam+':'+r['status']]+=1;rows.append(r)
   print('CATALOGUE',fam,g,dict(stats),round(time.monotonic()-tick,2),flush=True);clock('stage1_geometry_complete',family=fam,geometry=g)
   write(G/'catalogue_progress.json',dict(rows=rows,kept=kept))
 write(G/'catalogue_screen.json',dict(rows=rows,kept=kept,exposed=exposed));write(R/'SCREEN1102.json',dict(counts=dict(stats),candidates=len(rows),retained=len(kept),details=pin(G/'catalogue_screen.json')))
 # Measure full unary-domain computation on exposed synthetic packets only.
 pilot=[]
 for fam in FAMILIES:
  members=[x for x in kept if x['member']['family']==fam]
  if not members:continue
  for ci,c in enumerate(exposed):
   true=members[(ci*max(1,len(members)//2))%len(members)]['member'];ct=encode(true,c['plaintext'],c['naming']);start=time.monotonic();opens=0
   for ent in members:opens+=all(unary(ent['member'],ct).values())
   seconds=time.monotonic()-start
   # Whole-family decoder pilot includes unknown member and unchanged selector.
   # Census + selector measured on all members, not just the true member.
   from ph1102_selector import sweep
   start2=time.monotonic();result=sweep(ct,members,f'pilot_{fam}_{ci}',budget=300);pipe=time.monotonic()-start2
   obj=read(ROOT/result['union']['path']);assert any(w['text']==c['plaintext'] for w in obj['witnesses'])
   pilot.append(dict(family=fam,case=ci,true_member=true['name'],members=len(members),unary_open=opens,unary_seconds=seconds,whole_family_pipeline_seconds=pipe,result=result))
 write(R/'PRICE_PILOT1102.json',dict(report_only=True,cases=pilot,exposed_cases_per_family=2,maximum_whole_family_unary_seconds=sum(max((p['unary_seconds'] for p in pilot if p['family']==fam),default=0) for fam in FAMILIES),scope='Exact timing on all retained members, two exposed plants per family. ForecastEyeunarynotaworstcasebound; unary work shape is inputindependent.'))
 forecast=sum(max((p['unary_seconds'] for p in pilot if p['family']==fam),default=0) for fam in FAMILIES)
 status='FROZEN' if kept and forecast<2700 and all(p['result']['unresolved']==0 for p in pilot) else 'CATALOGUE_FAIL'
 # Complete tables are serialized once per retained member; ignored bulk manifest.
 tables=G/'catalogue_tables.jsonl'
 with tables.open('w') as f:
  for ent in kept:f.write(canon(dict(**ent,table=table(ent['member'])))+'\n')
 write(G/'catalogue_members.json',kept)
 write(R/'CATALOGUE1102.json',dict(status=status,before_eye_access=True,plan=pin(R/'CATALOGUE_PLAN1102.json'),screen=pin(R/'SCREEN1102.json'),controls=pin(R/'CONTROLS1102.json'),quotient=pin(R/'KEY_QUOTIENT1102.json'),pilot=pin(R/'PRICE_PILOT1102.json'),members=pin(G/'catalogue_members.json'),complete_tables=pin(tables),member_counts=dict(collections.Counter(x['member']['family'] for x in kept)),unary_forecast_seconds=forecast,execution_pins=[pin(p) for p in sorted((ROOT/'scripts').glob('ph1102_*.py'))],decoder_pin=pin(ROOT/'scripts/m87_1091_census.py'),selector_pin=pin(ROOT/'scripts/bs1094_select.py'),null_law=pin(ROOT/'scripts/m86_1084_nulls.py')))
 clock('stage1_complete',status=status,retained=len(kept),forecast_seconds=forecast);checkpoint('stage1 seal screened complete catalogues and decoder before Eye unary access')
if __name__=='__main__':prepare()
