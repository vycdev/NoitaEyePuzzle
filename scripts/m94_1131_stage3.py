"""Inputs pushed before sealed power/price calls, no Eye packet import."""
from m94_1131_language import *
def main():
 clock('stage3_before');assert read(R/'CONTROLS1131.json')['status']=='PASS';admitted=read(R/'PROPOSALS1131.json')['admitted'];model=admitted[0];d=next(r['index'] for r in read(R/'PROPOSALS1131.json')['rows'] if r['id']==model)
 write(R/'PILOT_PROTOCOL1131.json',dict(before_fresh_books_or_plants=True,models=admitted,design_index=d,plants=[1131200000+100*d+c for c in range(2)],nulls=[1131250000+100*d+c for c in range(2)],cap_per_call=30,workers=1,threads=1,selector='Unchanged SELECTOR1076, all complete legal candidates, frozen tie rule',source='Two fresh pre-reserved eligible English prose books, up to250000normalized characters each; MASK1131same exact finite natural five-gram constructor, joins disclosed. Key from Random(seed), uniform k,u,v, no redraw.',null_law='Unchanged1084strict blocks: every detected isomorph span and border literal; first49E1/W1and opening forks literal; histograms/no doubles, nonrename and>=30changes.10000deterministic attempts; infeasible/cap is unpowered, no redraw.',powered='Both original keys retained by complete census; both selected texts >=98% correct with any residual certified by independent re-encryption under the recovered legal key; unique plaintext requires exact; both strict nulls empty or no readable A27v3 selected candidate. Plant framing/mask/no-double facts must hold; flatness reported without source redraw.',priced='All powered Eye runs plus4Eye-parent nulls fit30minutes at2workers, conservative 5*full30secondcaps plus table/build overhead <1800seconds.',sealing='C++solver sees stdin ciphertext/public site tables only, never answer paths. All four outputs and selected candidates sealed/pushed before evaluator reads generated answers. This is interface separation, not claimed OS secrecy.',owner_gate_credit=0))
 checkpoint('stage3 freeze sealed power and price protocol before fresh books')
 language_prepare();books=sources('pilot');inputs=[];build=[]
 for case,book in enumerate(books):
  clock('stage3_plant_build_before',case=case);seed=1131200000+100*d+case;rng=random.Random(seed);key=[rng.randrange(4),rng.randrange(1,83),rng.randrange(83)];corpus=(ROOT/book['normalized']['path']).read_text()[:250000]
  pt,prov,_=mask_construct(model,key[0],seed,corpus)
  if pt is None:
   build.append(dict(case=case,status='MASK_FINITE_SOURCE_EMPTY',source=book['book'],constructor=prov));continue
  ct=encode(model,key,pt);assert literal2(model,key,pt)==ct;ms,hits=measures(ct,COPIES)
  inp=G/f'inputs/pilot_{case}.json';ans=G/f'answers/pilot_{case}.json';write(inp,dict(ciphertext=ct));write(ans,dict(plaintext=pt,key=key,provenance=prov,book=book['book']))
  inputs.append(dict(case=case,kind='plant',input=pin(inp),answer_commitment=pin(ans),seed=seed));build.append(dict(case=case,status='BUILT',source=book['book'],metrics=ms,joins=prov['windows'],bridges=prov['bridges'],input=pin(inp),answer=pin(ans)))
  try:
   ns=1131250000+100*d+case;null,cert=strict_null(ct,ns);np_=G/f'inputs/pilot_{case}_null.json';write(np_,dict(ciphertext=null));write(R/f'PILOT_NULL_{case}_CERT1131.json',cert);inputs.append(dict(case=case,kind='null',input=pin(np_),seed=ns,certificate=pin(R/f'PILOT_NULL_{case}_CERT1131.json')))
  except Exception as e:build[-1]['null_failure']=repr(e)
 write(R/'PILOT_INPUTS1131.json',dict(before_calls=True,model=model,inputs=inputs,build=build,protocol=pin(R/'PILOT_PROTOCOL1131.json')))
 checkpoint('stage3 push fresh pilot inputs commitments and strict null certificates before calls')
 outputs=[]
 for row in inputs:
  clock('stage3_call_before',case=row['case'],kind=row['kind']);ct=read(ROOT/row['input']['path'])['ciphertext'];label=f'pilot_{row["case"]}_{row["kind"]}';rec,sol=static_call(model,ct,label,cap=30);selection,selected=select_complete(rec,sol);selectedp=G/f'outputs/{label}.selected.json';write(selectedp,dict(selection=selection,candidate=selected));outputs.append(dict(case=row['case'],kind=row['kind'],call=rec,selection=selection,selected=pin(selectedp)))
 write(R/'PILOT_OUTPUT_SEAL1131.json',dict(before_answer_reveal=True,outputs=outputs,input_seal=pin(R/'PILOT_INPUTS1131.json')))
 checkpoint('stage3 seal all pilot outputs and language selections before answer reveal')
 grades=[]
 for case in range(2):
  plant=next((x for x in outputs if x['case']==case and x['kind']=='plant'),None);null=next((x for x in outputs if x['case']==case and x['kind']=='null'),None)
  if plant is None or null is None:grades.append(dict(case=case,powered=False,reason='Exact source or strict null construction failed; see committed build receipt.'));continue
  answer=read(G/f'answers/pilot_{case}.json');ct=read(G/f'inputs/pilot_{case}.json')['ciphertext'];raw=read(ROOT/plant['call']['output']['path']);selected=read(ROOT/plant['selected']['path'])['candidate'];kept=any(w['key']==answer['key'] and w['plaintext']==answer['plaintext'] for w in raw['solutions']);correct=0;valid=False
  if selected is not None:correct=sum(a==b for a,b in zip(sum(selected['plaintext'],[]),sum(answer['plaintext'],[])));valid=literal2(model,selected['key'],selected['plaintext'])==ct
  allvalid=all(literal2(model,w['key'],w['plaintext'])==ct for w in raw['solutions']);assert allvalid
  null_good=null['call']['status']=='COMPLETE' and not null['selection'].get('readable',False)
  facts=next(z for z in build if z['case']==case)['metrics'];framing=facts['lengths'] and facts['forks']==36 and facts['mask49'] and facts['doubles']==0
  powered=plant['call']['status']=='COMPLETE' and kept and correct>=math.ceil(.98*1027) and valid and null_good and framing
  grades.append(dict(case=case,correct=correct,total=1027,exact=correct==1027,true_key_kept=kept,residuals_cipher_equivalent=valid,all_recovered_keys_literal_reencrypt=allvalid,null_good=null_good,framing=framing,powered=powered))
 powered=all(g['powered'] for g in grades);priced=powered and 5*30+30<1800
 write(R/'POWER1131.json',dict(model=model,status='POWERED' if powered else 'UNPOWERED',grades=grades,sealed_before_reveal=True,owner_gate_credit=0));write(R/'PRICE1131.json',dict(status='PRICED' if priced else 'NOT_POWERED',maximum_scheduled_seconds=180,workers=1,Eye_plus4nulls_caps_seconds=150,table_build_allowance_seconds=30,observed=[dict(kind=x['kind'],case=x['case'],seconds=x['call']['seconds']) for x in outputs],cap_not_an_extrapolation=True))
 clock('stage3_complete',POWERED=int(powered),PRICED=int(priced));checkpoint('stage3 sealed pilot grades and conservative Eye price')
if __name__=='__main__':main()
