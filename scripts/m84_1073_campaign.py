"""Procedurally separated source generation, sealed solve and answer grading."""
from m84_1073_solver import *
from m84_1073_sources import makeplant
from m84_1073_nulls import make_null
def amend():
 clock('stage2_prose_source_correction_before');f=read(R/'PILOT_FREEZE1073.json');allocation=read(R/'SOURCES1073.json')['allocation'];models=[m for m in MODELS if m in allocation]
 f.update(models=models,allocation={m:allocation[m]['pilot']for m in models},sources=pin(R/'SOURCES1073.json'),generator=pin(ROOT/'scripts/m84_1073_sources.py'),null=pin(ROOT/'scripts/m84_1073_nulls.py'),model=pin(ROOT/'scripts/m84_1073_model.py'))
 write(R/'SOURCE_CORRECTION1073.json',dict(before_any_pilot=True,original_sources=pin(R/'SOURCES_INITIAL1073.json'),original_freeze=pin(R/'PILOT_FREEZE_INITIAL1073.json'),reason='User requires public-book prose. Title-only preflight removes nonsense verse,fables,plays,dictionary,songs before any pilot generation. Reallocate all exposed control books to pilot side; gate books never used by engineering controls. Numerical model,domains,seed formula,budget,selector and grading unchanged. Controls were all built before pilots; their dictionary iteration order is not the research ranking. All scientific cohorts now follow RANK7,ROTATE7,FOLD11,WEAVE3.',final_sources=pin(R/'SOURCES1073.json')))
 write(R/'PILOT_FREEZE1073.json',f);clock('stage2_prose_source_correction_complete');checkpoint('prospective prose-only source correction before pilot generation')
def freeze_gate():
 clock('stage2_gate_freeze_before');p=read(R/'PILOT1073.json');models=[m for m in MODELS if any(r['model']==m and r['passed']for r in p['models'])]
 f=read(R/'PILOT_FREEZE1073.json');a=read(R/'SOURCES1073.json')['allocation']
 f.update(models=models,allocation={m:a[m]['gate']for m in models},pilot=pin(R/'PILOT1073.json'),seeds='1073300000+100*m+i source;1073310000+100*m+i key;1073320000+100*m+i null',source='Separate unused public prose books, no controls/pilot books. Same framing,model,encrypter,solver,120s/call,selector,null law and success rule frozen before plants.')
 write(R/'GATE_FREEZE1073.json',f);clock('stage2_gate_freeze_complete',models=models);checkpoint('freeze fresh owner gates before generating cases')
def generate(phase):
 clock(f'stage2_{phase}_generation_before');tag=phase.upper();f=read(R/f'{tag}_FREEZE1073.json');pushed(R/f'{tag}_FREEZE1073.json');assert not(R/f'{tag}_INPUT_SEAL1073.json').exists()
 assert sha(G/'engine')==f['primary']['sha256']and sha(G/'independent')==f['independent']['sha256']
 entries=[];sourcebase=1073200000 if phase=='pilot'else 1073300000
 for model in f['models']:
  m=MODELS.index(model)
  for i in range(4):
   u,v=sizes(model);rng=random.Random(sourcebase+10000+100*m+i);key=[rng.randrange(u),rng.randrange(v),rng.randrange(83)]
   book=f['allocation'][model][i];pt,ct,source,facts=makeplant(model,key,book,sourcebase+100*m+i)
   name=f'{phase}_{model}_{i}';ip=G/f'inputs/{name}.json';ap=G/f'answers/{name}.json';np_=G/f'inputs/{name}_null.json'
   write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=pt,key=key,source=source));child,cert=make_null(ct,sourcebase+20000+100*m+i);write(np_,dict(ciphertext=child));cp=R/f'{tag}_NULL_CERT_{model}_{i}_1073.json';write(cp,cert)
   entries.append(dict(model=model,case=i,book=book,input=pin(ip),answer=pin(ap),null=pin(np_),facts=facts,source_pass=source['mask_source_status']=='PASS',noncopy=source['deliberately_noncopied_passage'],null_certificate=pin(cp)))
   print('GENERATED',phase,model,i,'facts',facts['pass'],flush=True)
 write(R/f'{tag}_INPUT_SEAL1073.json',dict(entries=entries,before_solver_calls=True,answers_excluded=True,freeze=pin(R/f'{tag}_FREEZE1073.json')));clock(f'stage2_{phase}_generation_complete',cases=len(entries));checkpoint(f'{phase} inputs sealed with separate answer packets')
def run(phase):
 clock(f'stage2_{phase}_solve_before');tag=phase.upper();entries=read(R/f'{tag}_INPUT_SEAL1073.json')['entries'];outputs=[]
 assert not(R/f'{tag}_OUTPUT_SEAL1073.json').exists()
 for kind in ['null','input']:
  for e in entries:
   model=e['model'];ct=read(ROOT/e[kind]['path'])['ciphertext'];label=f"{phase}_{model}_{e['case']}_{kind}"
   out,c=solve(model,ct,label);ind,ic=solve(model,ct,label+'_ind',independent=True);assert out['keys']==ind['keys']
   outputs.append(dict(model=model,case=e['case'],kind=kind,primary=c,independent=ic));print('SOLVED',label,'keys',len(out['keys']),flush=True)
 write(R/f'{tag}_OUTPUT_SEAL1073.json',dict(outputs=outputs,answers_read_for_grading=False,all_sealed_before_reveal=True));clock(f'stage2_{phase}_outputs_sealed',calls=len(outputs));checkpoint(f'{phase} all outputs pushed before planted answer reveal')
def grade(phase):
 clock(f'stage2_{phase}_grade_before');tag=phase.upper();pushed(R/f'{tag}_OUTPUT_SEAL1073.json');es=read(R/f'{tag}_INPUT_SEAL1073.json')['entries'];outs=read(R/f'{tag}_OUTPUT_SEAL1073.json')['outputs'];grades=[]
 for e in es:
  model=e['model'];p=next(o for o in outs if(o['model'],o['case'],o['kind'])==(model,e['case'],'input'));n=next(o for o in outs if(o['model'],o['case'],o['kind'])==(model,e['case'],'null'))
  answer=read(ROOT/e['answer']['path']);ct=read(ROOT/e['input']['path'])['ciphertext'];out=read(ROOT/p['primary']['output']['path']);negative=read(ROOT/n['primary']['output']['path']);assert answer['key']in out['keys']and physical(model,answer['key'],answer['plaintext'])==ct
  classes=set();witnesses=[]
  for key in out['keys']:
   pt=literal_decode(model,key,ct);assert pt is not None and physical(model,key,pt)==ct;classes.add(canon(pt));witnesses.append(dict(key=key,plaintext_sha256=digest(pt)))
  pt=out['plaintext'];correct=sum(a==b for x,y in zip(pt,answer['plaintext'])for a,b in zip(x,y));total=sum(L)
  valid=bool(out['keys'])and physical(model,out['keys'][0],pt)==ct;exact=correct==total
  residuals=[dict(body=i,position=j)for i,(x,y)in enumerate(zip(pt,answer['plaintext']))for j,(a,b)in enumerate(zip(x,y))if a!=b]
  certified=valid and physical(model,answer['key'],answer['plaintext'])==physical(model,out['keys'][0],pt)
  # Stronger than silent readable nulls: demand zero legal null outputs.
  passed=e['facts']['pass']and correct/total>=.98 and certified and(len(classes)>1 or exact)and not negative['keys']
  grades.append(dict(model=model,case=e['case'],correct=correct,total=total,exact=exact,legal_keys=len(out['keys']),plaintext_classes=len(classes),selected_key=out['keys'][0]if out['keys']else None,planted_key=answer['key'],valid_reencryption=valid,residuals=residuals,residual_equivalence_certified=certified,all_alternative_witness_hashes=witnesses,facts_pass=e['facts']['pass'],null_emissions=len(negative['keys']),owner_pass=passed,certificate='Both complete legal keys reencrypt all nine full bodies to identical ciphertext. Every complete-census output independently forward-decoded/replayed. Unique plaintext classes require exact match.'))
 results=[]
 for model in MODELS:
  gs=[g for g in grades if g['model']==model]
  if not gs:continue
  result=dict(model=model,passes=sum(g['owner_pass']for g in gs),exact=sum(g['exact']for g in gs),null_emissions=sum(g['null_emissions']for g in gs),facts_pass=sum(g['facts_pass']for g in gs),passed=sum(g['owner_pass']for g in gs)>=3 and all(g['null_emissions']==0 for g in gs),correct=[g['correct']for g in gs])
  results.append(result);write(R/f'{tag}1073_{model}.json',dict(summary=result,grades=gs,freeze=pin(R/f'{tag}_FREEZE1073.json'),outputs=pin(R/f'{tag}_OUTPUT_SEAL1073.json')))
 write(R/f'{tag}1073.json',dict(models=results,grades=grades,owner_gate_credit=phase=='gate',answers_revealed_only_after_pushed_seal=True))
 clock(f'stage2_{phase}_grade_complete',results=results);checkpoint(f'{phase} independent equivalence grading complete')
if __name__=='__main__':
 action=sys.argv[1]
 if action=='amend':amend()
 elif action=='freeze_gate':freeze_gate()
 else:globals()[action](sys.argv[2])
