from rc1140_batch import *
from rc1140_context import census_context
from rc1140_redteam import inventories,partial

def select(solutions):
 if not solutions:return None
 table=np.memmap(C35/'selector27.bin',dtype='<f8',mode='r');offset={j:sum(27**i for i in range(1,j)) for j in range(1,6)}
 def score(sol):
  value=0.
  for row in sol['plaintext']:
   ctx=0
   for t,a in enumerate(row):j=min(5,t+1);ctx=(ctx*27+a)%(27**j);value+=float(table[offset[j]+ctx])
  return value
 return min(solutions,key=lambda s:(-score(s),sum(s['plaintext'],[]),s['key']))

def controls_batch():
 rows=[]
 for i in range(12):
  family=['FINITE','DECK'][i%2];n=5+2*(i%2);A=2;rng=random.Random(1140310000+i);mask=i%2;key=[rng.randrange(1,n),rng.randrange(n)];pt=[[rng.randrange(A) for _ in range(4)] for _ in range(2)];ct=literal35(family,mask,key,pt,n,A);r=batch(family,mask,ct,n,A);expected=[]
  for u in range(1,n):
   for v in range(n):
    texts=[]
    for cy in ct:
     matches=[list(w) for w in itertools.product(range(A),repeat=4) if literal35(family,mask,[u,v],[w],n,A)[0]==cy]
     if not matches:break
     texts.append(matches[0])
    if len(texts)==2:expected.append(dict(key=[u,v],plaintext=texts))
  assert r['status']=='COMPLETE' and r['solutions']==expected;rows.append(dict(case=i,complete_key_text_sets_equal=True))
 # Every new context consumer is tested on reduced complete key sets and a
 # full-size independent literal plant before it can see the Eye packet.
 contexts=[];ns=dict(NEW);defs(M95/'scripts/m95_1137_literal.py',{'literal'},ns)
 for j,model in enumerate(NEW_MODELS):
  rng=random.Random(1140320000+j);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];pt=[[rng.randrange(27) for _ in range(l)] for l in L];ct=ns['literal'](model,key,pt);assert ct==NEW['encode'](model,key,pt);rr=census_context(model,ct);assert any(s['key']==key and s['plaintext']==pt for s in rr['solutions']);fault=census_context(model,[[7,7]]);assert not fault['solutions'];contexts.append(dict(model=model,seed=1140320000+j,true_key_retained=True,all_returned_keys_literal_reencrypt=True,keys=len(rr['solutions']),adjacent_double_fault_empty=True))
  write(G/f'answers/context_control_{model}.json',dict(seed=1140320000+j,model=model,key=key,plaintext=pt,ciphertext=ct,solutions=rr['solutions']))
 write(R/'BATCH_CONTROLS1140.json',dict(status='PASS',reduced=rows,context_full_size=contexts,independent_literal_reencryption=True,original_1135_consumer_base=pin(ROOT/'scripts/cy1135_native.cpp'),copied_base=pin(ROOT/'scripts/rc1140_batch_base.cpp')))

def main():
 clock('stage3_power_before');build();build_batch();prepare_detector();controls_batch();rows=inventories();dropped=[r for r in rows if r['status']=='SOURCE_SCREEN_REJECTED'];draws=[]
 for i in range(2):
  rng=random.Random(1140110000+i);m=dropped[rng.randrange(len(dropped))];key=[rng.randrange(1,83),rng.randrange(83)];draws.append(dict(case=i,seed=1140110000+i,id=m['id'],family=m['family'],mask=m['mask'],key_sha256=hashlib.sha256(json.dumps(key).encode()).hexdigest()))
 write(R/'POWER_PROTOCOL1140.json',dict(before_plants=True,members=draws,null_seeds=list(range(1140150000,1140150004)),books=[b['book'] for b in read(R/'SOURCES1140.json')['books'][2:]],consumer='Exact copy1135batch;6806names;30s/call;SELECTOR1076unchanged;two plant selections must be1027/1027andfour nulls empty.',owner_gate_credit=0));checkpoint('stage3 qualify copied batch and freeze two contract-failure power plants')
 books=read(R/'SOURCES1140.json')['books'][2:];inputs=[]
 for i,d in enumerate(draws):
  rng=random.Random(d['seed']);m=dropped[rng.randrange(len(dropped))];key=[rng.randrange(1,83),rng.randrange(83)];corpus=(ROOT/books[i]['normalized']['path']).read_text()[:25000];pt,prov=source(corpus,d['seed']);assert pt is not None,prov;ct=literal35(m['family'],m['mask'],key,pt);assert ct==GRAM['encode'](m['family'],m['mask'],key,pt);ap=G/f'answers/power_{i}.json';write(ap,dict(seed=d['seed'],member=d,key=key,plaintext=pt,provenance=prov));ip=G/f'inputs/power_plant_{i}.json';write(ip,dict(ciphertext=ct));inputs.append(dict(case=i,kind='plant',member=d,input=pin(ip),answer=pin(ap)))
 for i in range(4):
  parent=inputs[i%2];ct=read(ROOT/parent['input']['path'])['ciphertext'];child,cert=strict_null(ct,1140150000+i);ip=G/f'inputs/power_null_{i}.json';write(ip,dict(ciphertext=child));cp=R/f'POWER_NULL_{i}_CERT1140.json';write(cp,cert);inputs.append(dict(case=i,kind='null',member=parent['member'],input=pin(ip),certificate=pin(cp)))
 write(R/'POWER_INPUT_SEAL1140.json',dict(inputs=inputs,before_calls=True));outputs=[]
 for r in inputs:
  ct=read(ROOT/r['input']['path'])['ciphertext'];m=r['member'];out=batch(m['family'],m['mask'],ct);chosen=select(out['solutions']);op=G/f'outputs/power_{r["kind"]}_{r["case"]}.json';write(op,dict(census=out,chosen=chosen));outputs.append(dict(case=r['case'],kind=r['kind'],member=m,output=pin(op),tested=out['tested'],status=out['status'],keys=len(out['solutions'])))
 write(R/'POWER_OUTPUT_SEAL1140.json',dict(before_answer_reveal=True,outputs=outputs));checkpoint('stage3 seal two power plants and four strict null outputs before grading')
 grades=[]
 for r in outputs:
  obj=read(ROOT/r['output']['path']);assert r['status']=='COMPLETE'
  if r['kind']=='plant':
   ans=read(G/f'answers/power_{r["case"]}.json');chosen=obj['chosen'];correct=0 if chosen is None else sum(a==b for a,b in zip(sum(ans['plaintext'],[]),sum(chosen['plaintext'],[])));assert correct==1027;grades.append(dict(case=r['case'],id=r['member']['id'],selected_correct=correct,total=1027,true_key_retained=any(s['key']==ans['key'] for s in obj['census']['solutions']),keys=r['keys']))
  else:assert not obj['census']['solutions']
 write(R/'POWER1140.json',dict(status='POWERED',plants=grades,strict_nulls=4,complete_empty_nulls=4,owner_gate_credit=0,all_returned_keys_literal_reencrypt=True));clock('stage3_power_complete');checkpoint('stage3 power1027of1027 twice and four empty strict nulls')
if __name__=='__main__':main()
