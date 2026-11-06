"""Fresh projected-source pilot, sealed selections before answer evaluation."""
from em1133_natural import *
from em1133_language import language_prepare,select_complete
import em1133_language as language
from em1133_consumer import census

def main():
 clock('stage3_before');assert read(R/'CONSUMER_CONTROLS1133.json')['status']=='PASS';assert read(R/'NATURAL1133.json')['exists'];assert {k[0] for k in read(G/'EDGE_ROTORS_core_keys.json')}=={3}
 write(R/'PILOT_PROTOCOL1133.json',dict(before_new_books_or_plants=True,model='EDGE_ROTORS',mechanical_prior='k=3, the only mechanical setting with any core-screen survivors; all four settings still exhaustively enumerated by consumer. The other settings are certified impossible for the committed facts.',naming_prior='Uniform multiplier1..82, offset0..82; no naming restriction to the7Eye-core survivors in synthetic recovery.',plants=[1133200000,1133200001],nulls=list(range(1133250000,1133250004)),books='First2eligible fresh sources from reserved slots80:140, title/language/size/format/hash preflight before mask search.',source='First25000normalized characters. For each fixed plant seed, deterministic projected base_source(seed+10000*j), j=0..31, choose first natural mask/fork witness; this is declared structural source conditioning before solver outcomes, not a key/source redraw based on recovery, doubles, or scores. All failed bases are retained.',constructor_cap_per_base=30,solver_cap=30,workers=1,threads=1,selection='Unchanged SELECTOR1076 on complete key/plaintext set; frozen A27v3 only readability.',null_law='Unchanged1084strict blocks, parent alternates0/1, all detected spans/borders, first49/fork, body histograms/no doubles locked;>=30changes;10000attempt cap. No fallback null law.',powered='Both plants retained true key and selected plaintext >=98% correct with every difference certified by literal re-encryption; four null sets must be complete and empty. No-double/full mask/forks required; source flatness reported without redraw.',sealing='Inputs/answer commitments pushed before calls; all6outputs and selections sealed/pushed before first answer read for grading. Consumer accepts ciphertext/public rule only.',owner_gate_credit=0))
 checkpoint('stage3 freeze fresh projected pilot before sources and plants');language_prepare()
 subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')],check=True)
 defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},language.__dict__)
 books=prepare_sources('PILOT',80);inputs=[];build=[]
 for case,book in enumerate(books):
  seed=1133200000+case;rng=random.Random(seed);key=[3,rng.randrange(1,83),rng.randrange(83)];corpus=(ROOT/book['normalized']['path']).read_text()[:25000];attempts=[];pt=None;prov=None
  for j in range(32):
   text,pr=projected_construct(3,seed+10000*j,corpus,cap=30);attempts.append(dict(base=j,**pr))
   if text is not None:pt,prov=text,pr;break
  if pt is None:build.append(dict(case=case,seed=seed,book=book['book'],status='DECLARED_PROJECTED_SOURCE_DOMAIN_FAILED',attempts=attempts));continue
  ct=encode('EDGE_ROTORS',key,pt);assert ct==literal2('EDGE_ROTORS',key,pt);p=G/f'inputs/pilot_{case}.json';a=G/f'answers/pilot_{case}.json';write(p,dict(ciphertext=ct));write(a,dict(seed=seed,book=book['book'],key=key,plaintext=pt,provenance=prov))
  doubles=sum(x==y for row in ct for x,y in zip(row,row[1:]));counts=collections.Counter(sum(ct,[]));metrics=dict(doubles=doubles,pearson=sum((counts[i]-1027/83)**2/(1027/83) for i in range(83)),max_count=max(counts.values()),labels=len(counts))
  inputs.append(dict(case=case,kind='plant',seed=seed,input=pin(p),answer_commitment=pin(a)));build.append(dict(case=case,seed=seed,book=book['book'],status='BUILT',attempts=attempts,input=pin(p),answer_commitment=pin(a),metrics=metrics))
 for i in range(4):
  case=i%2;p=G/f'inputs/pilot_{case}.json';seed=1133250000+i
  if not p.exists():build.append(dict(kind='null',index=i,status='NO_PARENT',seed=seed));continue
  try:
   parent=read(p)['ciphertext'];null,cert=language.strict_null(parent,seed);np_=G/f'inputs/pilot_null_{i}.json';write(np_,dict(ciphertext=null));cp_=R/f'PILOT_NULL_{i}_CERT1133.json';write(cp_,cert);inputs.append(dict(case=i,kind='null',parent=case,seed=seed,input=pin(np_),certificate=pin(cp_)))
  except Exception as e:build.append(dict(kind='null',index=i,status='STRICT_NULL_FAILED',seed=seed,error=repr(e)))
 write(R/'PILOT_INPUTS1133.json',dict(before_calls=True,inputs=inputs,build=build,protocol=pin(R/'PILOT_PROTOCOL1133.json')));checkpoint('stage3 fresh inputs answer commitments and strict null construction')
 outputs=[]
 for row in inputs:
  ct=read(ROOT/row['input']['path'])['ciphertext'];label=f'pilot_{row["kind"]}_{row["case"]}';rec,sol=census('EDGE_ROTORS',ct,label,cap=30);selection,chosen=select_complete(rec,sol);sp=G/f'outputs/{label}.selected.json';write(sp,dict(selection=selection,candidate=chosen));outputs.append(dict(case=row['case'],kind=row['kind'],call=rec,selection=selection,selected=pin(sp)))
 write(R/'PILOT_OUTPUT_SEAL1133.json',dict(before_answer_read=True,outputs=outputs,inputs=pin(R/'PILOT_INPUTS1133.json')));checkpoint('stage3 seal all pilot outputs and selections before answer read')
 grades=[];allreturned=[]
 for row in outputs:
  packet=read(G/f'inputs/pilot_{row["case"]}.json' if row['kind']=='plant' else G/f'inputs/pilot_null_{row["case"]}.json')['ciphertext'];sols=read(ROOT/row['call']['output']['path'])['solutions'];assert all(literal2('EDGE_ROTORS',w['key'],w['plaintext'])==packet for w in sols);allreturned.extend(dict(kind=row['kind'],case=row['case'],key=w['key'],characters=sum(map(len,w['plaintext']))) for w in sols)
 for case in range(2):
  row=next((x for x in outputs if x['kind']=='plant' and x['case']==case),None)
  if row is None:grades.append(dict(case=case,passed=False,reason='Frozen structural source constructor failed; no recovery call possible.'));continue
  answer=read(G/f'answers/pilot_{case}.json');chosen=read(ROOT/row['selected']['path'])['candidate'];raw=read(ROOT/row['call']['output']['path']);kept=any(w['key']==answer['key'] and w['plaintext']==answer['plaintext'] for w in raw['solutions']);correct=0 if chosen is None else sum(x==y for x,y in zip(sum(chosen['plaintext'],[]),sum(answer['plaintext'],[])));packet=read(G/f'inputs/pilot_{case}.json')['ciphertext'];valid=chosen is not None and literal2('EDGE_ROTORS',chosen['key'],chosen['plaintext'])==packet
  facts=next(x for x in build if x.get('case')==case and x.get('status')=='BUILT');framing=facts['metrics']['doubles']==0 and all(lcp(packet[i],packet[j])==f for i,j,f in TREE) and [a==b for a,b in zip(packet[0][:49],packet[1][:49])]==MASK
  grades.append(dict(case=case,true_key_kept=kept,correct=correct,total=1027,exact=correct==1027,residual_cipher_equivalence=valid,framing=framing,passed=kept and correct>=1007 and valid and framing and row['call']['status']=='COMPLETE'))
 nulls=[x for x in outputs if x['kind']=='null'];empty=len(nulls)==4 and all(x['call']['status']=='COMPLETE' and x['call']['keys']==0 for x in nulls);powered=all(x['passed'] for x in grades) and empty
 write(R/'POWER1133.json',dict(model='EDGE_ROTORS',status='POWERED' if powered else 'UNPOWERED',plants=grades,nulls_built=len(nulls),complete_empty_nulls=sum(x['call']['status']=='COMPLETE' and x['call']['keys']==0 for x in nulls),all_returned_keys_reencrypt=allreturned,owner_gate_credit=0,sealed_before_reveal=True,stop_reason=None if powered else 'Frozen pilot source/framing/recovery or strict-null requirements failed; see per-case grades and build receipts.'))
 clock('stage3_complete',powered=powered);checkpoint('stage3 sealed pilot grading and disposition')
if __name__=='__main__':main()
