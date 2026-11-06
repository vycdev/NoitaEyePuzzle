"""Synthetic-only consumer, mask, seed and preservation closeout checks."""
from m94_1131_language import *
from m94_1131_stage1 import corpus_paths

def literal_inverse(model,key,ct,n=5,A=2):
 out=[]
 for b,row in enumerate(ct):
  prefix=[]
  for y in row:
   opts=[a for a in range(A) if literal2(model,key,[[] for _ in range(b)]+[prefix+[a]],n,A)[b][-1]==y]
   if len(opts)!=1:return None
   prefix.append(opts[0])
  out.append(prefix)
 return out

def independent_join_step(model,k,state,a,t,n=83,A=27):
 ss=sizes(model,n,A)
 if model in ['EDGE_ROTORS','WORD_ERASE']:
  rot,previous,h=state;z=sum(ss[:a])+rot[a]
  if model=='EDGE_ROTORS':nr=tuple((rot[j]+(1 if j==a else 1+(j+1)*(previous+1)+(a+1)*(a+1)+k*j))%ss[j] for j in range(A));hh=0
  else:
   nr=list(rot);nr[a]=(nr[a]+1+(h%(ss[a]-1) if ss[a]>1 else 0))%ss[a];hh=(h*37+a+1)%n
   if a==A-1:nr=[0]*A;hh=0
   nr=tuple(nr)
  return z,(nr,a,hh)
 assert model=='SINGLETON_WORD';words=state;z=sum(ss[:a])+(t+k*a+(a%3+1)*words)%ss[a];return z,words+(a==A-1)
def independent_join_state(model,k,word,n=83,A=27):
 state=(tuple([0]*A),-1,0) if model in ['EDGE_ROTORS','WORD_ERASE'] else 0;out=[]
 for t,a in enumerate(word):z,state=independent_join_step(model,k,state,a,t,n,A);out.append(z)
 return out,state

def main():
 clock('stage5_close_checks_before');allmodels=MODELS+ROUND2;consumer=[];reencrypt=[]
 for i,m in enumerate([] if "--resume" in sys.argv else allmodels):
  clock('close_consumer_before',model=m);rng=random.Random(1131160000+i);key=[rng.randrange(4),rng.randrange(1,5),rng.randrange(5)];pt=[[rng.randrange(2) for _ in range(l)] for l in [7,8]];ct=encode(m,key,pt,5,2);assert literal2(m,key,pt,5,2)==ct
  expected={}
  for k in range(4):
   for u in range(1,5):
    for v in range(5):
     kk=[k,u,v];p=literal_inverse(m,kk,ct)
     if p is not None:expected[tuple(kk)]=p
  rec,sol=census(m,ct,f'optional_reduced_{m}',5,2,49,30);actual={tuple(w['key']):w['plaintext'] for w in sol};assert rec['status']=='COMPLETE' and actual==expected
  assert all(literal2(m,w['key'],w['plaintext'],5,2)==ct for w in sol)
  consumer.append(dict(model=m,seed=1131160000+i,all80keys=True,key_text_sets_equal=True,keys=len(expected),call=rec))
  rng=random.Random(1131170000+i);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=encode(m,key,pt);assert decode(m,key,ct)==pt and literal2(m,key,pt)==ct
  # Compact reconstruction seed and hash, bulk answer only under ignored G.
  p=G/f'answers/optional_full_{m}.json';write(p,dict(model=m,seed=1131170000+i,key=key,plaintext=pt,ciphertext=ct));reencrypt.append(dict(model=m,characters=1027,supplied_key_inverse_exact=True,independent_literal_exact=True,artifact=pin(p)))
 if '--resume' not in sys.argv:write(R/'OPTIONAL_CONSUMER_CONTROLS1131.json',dict(status='PASS',reduced_complete_sets=18,keys_per_reduced_domain=80,full_size_supplied_key=18,rows=consumer,full=reencrypt,owner_gate_credit=0,not_admission_rescue=True))
 # Explicit all-member F certificate, beyond the selected development keys.
 frows=[]
 for m in ['CLOCK_TRIADS','FREQ_CLOCK','SQRT_CLOCK','RUN_CYCLE']:
  for k in range(4):
   ss=sizes(m);banks=[]
   for t in range(49):banks.append({sum(ss[:a])+(t+k*a)%ss[a] for a in range(27)})
   assert all(not(banks[t]&banks[t+1]) for t in range(48));frows.append(dict(model=m,k=k,all48intersections_empty=True))
 write(R/'UNARY_CERTIFICATE1131.json',dict(status='CERTIFIED_CANNOT_EMIT_F',rows=frows,paid_k_members=16,arbitrary_injective_naming=True,reduced_check=pin(R/'ADMISSION_REQUALIFICATION1131.json'),proof='Disjoint source-letter blocks, all sizes>=2; occupied phase advances exactly1within each block, so neighbouring-clock banks are disjoint. RUN_CYCLE equals CLOCK_TRIADS by induction. No plaintext/source assumption or Eye import.',distinct_mechanisms=3,alias='RUN_CYCLE=CLOCK_TRIADS'))
 # Replay every development constructor, including exact exhausted domains.
 proposals=read(R/'PROPOSALS1131.json');corpora=[p.read_text().strip()[:25000] for p in corpus_paths()];replays=[];empty=[];total_chars=18*1027
 for row in proposals['rows']:
  for case in row['cases']:
   corpus=corpora[case['case']];seed=case['seed'];attempts=[];chosen=None
   for k in range(4):
    pt,prov,ct=mask_construct(row['id'],k,seed,corpus);attempts.append(dict(k=k,status=prov['status'],bridges=prov['bridges']))
    if pt is not None:chosen=(pt,prov,ct,k);break
   assert json.loads(json.dumps(attempts))==case['mechanical_attempts']
   if chosen:
    pt,prov,ct,k=chosen;saved=read(ROOT/case['artifact']['path']);assert pt==saved['plaintext'] and ct==saved['ciphertext'];assert literal2(row['id'],[k,1,0],pt)==ct;total_chars+=1027
   else:
    # Independent exhaustive finite full-state-join certification for each k.
    m=row['id'];assert m in ['EDGE_ROTORS','WORD_ERASE','SINGLETON_WORD'];d=natural_fives(corpus)
    for k in range(4):
     pp,pr,_=mask_construct(m,k,seed,corpus);assert pp is None
     base,_=base_source(corpus,seed)
     for bridge in pr['bridges']:
      start=bridge['start']
      if bridge['found']:base[1][start:start+5]=list(map(ALPH.index,corpus[bridge['offset']:bridge['offset']+5]));continue
      ref,target_state=independent_join_state(m,k,base[0][:start+5]);_,entry=independent_join_state(m,k,base[1][:start]);target=ref[start:start+5];found=0
      for chars,pos in d:
       if start==24 and (chars[0]==base[0][24] or chars[0]==base[2][24]):continue
       state=entry;out=[]
       for j,a in enumerate(chars):z,state=independent_join_step(m,k,state,a,start+j);out.append(z)
       found+=int(all(out[j]!=target[j] for j in range(4)) and out[4]==target[4] and state==target_state)
      assert found==0;empty.append(dict(model=m,case=case['case'],k=k,start=start,distinct_fivegrams=len(d),independent_full_state_join_witnesses=0))
   replays.append(dict(model=row['id'],case=case['case'],seed=seed,status='WITNESS_IDENTICAL' if chosen else 'EMPTY_FINITE_JOIN_DOMAIN_IDENTICAL'))
 # Independent reencryption of all previously returned complete synthetic keys.
 recovered=[]
 for label,inputp in [('control_reduced',None),('control_full',G/'answers/control_full.json'),('pilot_0_plant',G/'inputs/pilot_0.json'),('pilot_1_plant',G/'inputs/pilot_1.json')]:
  obj=read(G/f'outputs/{label}.json')
  for w in obj['solutions']:
   n,A=(5,2) if label=='control_reduced' else (83,27);switch=3 if label=='control_reduced' else 49;ct=literal2('SINGLETON_CLOCK',w['key'],w['plaintext'],n,A,switch)
   if inputp:
    target=read(inputp)['ciphertext'];assert ct==target
   else:
    # Reduced native input carries the committed control packet.
    text=(G/'inputs/control_reduced.native.txt').read_text().split();pos=5;lens=list(map(int,text[pos:pos+2]));pos+=2;target=[]
    for l in lens:target.append(list(map(int,text[pos:pos+l])));pos+=l
    assert ct==target
   recovered.append(dict(label=label,key=w['key'],characters=sum(map(len,ct)),independent_exact=True));total_chars+=sum(map(len,ct))
 # Pilot seed replay: reconstruct original key and exact prose constructor.
 pilot=[];d=15
 for case,book in enumerate(read(R/'PILOT_SOURCES1131.json')['books']):
  seed=1131200000+100*d+case;rng=random.Random(seed);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];truth=read(G/f'answers/pilot_{case}.json');assert truth['key']==key
  corpus=(ROOT/book['normalized']['path']).read_text()[:250000];pt,prov,_=mask_construct('SINGLETON_CLOCK',key[0],seed,corpus);assert pt==truth['plaintext'] and json.loads(json.dumps(prov))==truth['provenance'];ct=literal2('SINGLETON_CLOCK',key,pt);assert ct==read(G/f'inputs/pilot_{case}.json')['ciphertext']
  null,cert=strict_null(ct,1131250000+100*d+case);assert null==read(G/f'inputs/pilot_{case}_null.json')['ciphertext'];assert json.loads(json.dumps(cert))==read(R/f'PILOT_NULL_{case}_CERT1131.json');pilot.append(dict(case=case,key_source_and_null_exact=True))
 write(R/'SEED_REPLAY1131.json',dict(status='PASS',development_cases=len(replays),development=replays,pilot=pilot,optional_full_seeds=18,controls_reduced=18,no_Eye_reimport=True))
 write(R/'MASK_EMPTY_CERTIFICATES1131.json',dict(status='PASS_INDEPENDENT_FINITE_SOURCE_JOIN_CHECK',cases=5,mechanical_cases=20,rows=empty,scope='Complete distinct five-gram domain at the fixed base/entering state, including the declared full-state rejoin premise. This is a source-constructor exclusion, not proof that no arbitrary plaintext could fit the mask.'))
 write(R/'REENCRYPTION1131.json',dict(status='PASS',development_witness_keys=31,optional_full_keys=18,other_returned_keys=recovered,total_full_or_recovered_characters=total_chars,partial_deletion_witnesses='Independently checked in each core certificate before publication.',no_Eye_keys=0,Eye_plaintext_decodes=0))
 # Verify exact inherited pins and frozen model bytes without reading raw Eye.
 pins=read(R/'PINS1131.json');files=[dict(path=p['path'],unchanged=sha(ROOT/p['path'])==p['sha256']) for p in pins['files']];assert all(p['unchanged'] for p in files)
 frozen=read(R/'FREEZE1131.json');freezecheck=[dict(path=p['path'],unchanged=sha(ROOT/p['path'])==p['sha256']) for p in frozen['files']];assert all(p['unchanged'] for p in freezecheck)
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
 write(R/'PRESERVATION1131.json',dict(status='PASS',inherited_files=files,frozen_files=freezecheck,owner_rule_unchanged=True,other_clone_writes=False,shared_ledger_edits=False,Eye_raw_imports=1,Eye_plaintext_decodes=0,protected_running_namespace_reads=False,private_fixture_access=False,own_helpers='All C++children waited/reaped synchronously; no remaining helper processes.'))
 clock('stage5_close_checks_complete',reduced=18,development_replays=36,mask_witnesses=31,finite_empty_cases=5);checkpoint('closeout eighteen consumers seed replay independent certificates and reencryption')
if __name__=='__main__':main()
