from fn1074_deferred_solver import *
from fn1074_nulls import make_null,independent_detect

def freeze():
 clock('deferred_freeze_before');controls=read(R/'DEFERRED_CONTROLS1074.json');assert controls['status']=='PASS';sources=read(R/'DEFERRED_SOURCES1074.json');prior=read(ROOT/'results/marathon84_1073_20261105/PROPOSALS1073.json');write(R/'DEFERRED_MODEL1074.json',dict(status='FROZEN_BEFORE_PLANTS',models=MODELS,recipes=[r for r in prior['proposals']if r['id']in MODELS],controls=pin(R/'DEFERRED_CONTROLS1074.json'),source=pin(R/'DEFERRED_SOURCES1074.json'),allocation=sources['allocation'],binary=pin(G/'deferred'),implementations=[pin(ROOT/'scripts'/s)for s in ['fn1074_deferred_model.py','fn1074_deferred.cpp','fn1074_deferred_solver.py']],source_ranks='Fixed a..z,SPACE26;numeric canonical glyph labels;no unknown naming.',protocol='Same1073 finite recipe, full domain percall120s; four fresh pilot then separatefourfreshgate,all outputs pushed before answer reveal. >=3/4 >=98%correct,all residuals certified by legal exactallnine re-encryption;unique plaintext requires exact;zero legal nulls (stronger than no readable nulls). Frozen facts83labels,Pearson<=180,max35,mask49,36forks,lengths,nodoubles,noncopied passage. A failed source construction stays failed, no redraw.',selector='Lexicographic u,v,q first;no language,pas sagesorbookidentity insearch.',null='1073 kernel perbodyhistogram,tree,mask,lengths,nodoubles,existingisomorphwindows;>1/4emittingEyeNulls=>NULL_LOOSE.',seeds='1074700000+10000*phase+100*rank+i source;key+100000;null+200000;phase0pilot,1gate;EyeNull1074950000+100*rank+i',eye='One complete production census per passing chart,all four Eye-parent null outputs pushed first;keyset pushed before independent allnine literaldecode,physical reencrypt,A27v3 report.',scorer=pin(R/'SCORER1074.json'),worker=1,cap=120));clock('deferred_frozen');checkpoint('freeze eight deferred recipe protocols before fresh plants')
def generate(phase):
 clock('deferred_'+phase+'_generate_before');pushed(R/'DEFERRED_MODEL1074.json');f=read(R/'DEFERRED_MODEL1074.json');models=MODELS
 if phase=='gate':models=[r['model']for r in read(R/'DEFERRED_PILOT1074.json')['models']if r['passed']]
 entries=[];assert not(R/f'DEFERRED_{phase.upper()}_INPUT1074.json').exists()
 for model in models:
  mi=MODELS.index(model)
  for i in range(4):
   seed=1074700000+(10000 if phase=='gate'else 0)+100*mi+i;rng=random.Random(seed+100000);K=sizes(model)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(83)];book=f['allocation'][model][phase][i];pt,ct,source,facts=makeplant(model,key,book,seed);name=f'deferred_{phase}_{model}_{i}';ip=G/f'inputs/{name}.json';ap=G/f'answers/{name}.json';ni=G/f'inputs/{name}_null.json';write(ip,dict(ciphertext=ct));write(ap,dict(key=key,plaintext=pt,source=source));child,cert=make_null(ct,seed+200000);write(ni,dict(ciphertext=child));cp=R/f'DEFERRED_{phase.upper()}_NULLCERT_{model}_{i}.json';write(cp,cert);entries.append(dict(model=model,case=i,book=book,seed=seed,input=pin(ip),answer=pin(ap),null=pin(ni),certificate=pin(cp),facts=facts,noncopy=source['deliberately_noncopied_passage']));print('GENERATED',name,facts['pass'],flush=True)
 write(R/f'DEFERRED_{phase.upper()}_INPUT1074.json',dict(entries=entries,before_solve=True,freeze=pin(R/'DEFERRED_MODEL1074.json')));clock('deferred_'+phase+'_input_sealed');checkpoint('deferred '+phase+' inputs sealed')
def run(phase):
 clock('deferred_'+phase+'_run_before');es=read(R/f'DEFERRED_{phase.upper()}_INPUT1074.json')['entries'];outs=[];assert not(R/f'DEFERRED_{phase.upper()}_OUTPUT1074.json').exists()
 for k in ['null','input']:
  for e in es:
   ct=read(ROOT/e[k]['path'])['ciphertext'];o,c=solve(e['model'],ct,f"deferred_{phase}_{e['model']}_{e['case']}_{k}");outs.append(dict(model=e['model'],case=e['case'],kind=k,call=c))
 write(R/f'DEFERRED_{phase.upper()}_OUTPUT1074.json',dict(outputs=outs,answers_read_for_grading=False));clock('deferred_'+phase+'_outputs_sealed');checkpoint('deferred '+phase+' all outputs pushed before answers')
def grade(phase):
 clock('deferred_'+phase+'_grade_before');pushed(R/f'DEFERRED_{phase.upper()}_OUTPUT1074.json');es=read(R/f'DEFERRED_{phase.upper()}_INPUT1074.json')['entries'];outs=read(R/f'DEFERRED_{phase.upper()}_OUTPUT1074.json')['outputs'];grades=[]
 for e in es:
  model=e['model'];answer=read(ROOT/e['answer']['path']);ct=read(ROOT/e['input']['path'])['ciphertext'];o=read(ROOT/next(x['call']['output']['path']for x in outs if(x['model'],x['case'],x['kind'])==(model,e['case'],'input')));neg=read(ROOT/next(x['call']['output']['path']for x in outs if(x['model'],x['case'],x['kind'])==(model,e['case'],'null')));assert physical(model,answer['key'],answer['plaintext'])==ct
  pt=o['plaintext']if o['keys']else None;correct=sum(x==y for r,s in zip(pt,answer['plaintext'])for x,y in zip(r,s))if pt else 0;valid=bool(pt)and physical(model,o['keys'][0],pt)==ct;classes=set()
  for kk in o['keys']:
   text=literal_decode(model,kk,ct);assert text is not None and physical(model,kk,text)==ct;classes.add(digest(text))
  if o['status']=='COMPLETE':assert answer['key']in o['keys']
  passed=e['facts']['pass']and valid and correct/sum(L)>=.98 and(len(classes)>1 or correct==sum(L))and not neg['keys']
  grades.append(dict(model=model,case=e['case'],owner_pass=passed,correct=correct,total=sum(L),exact=correct==sum(L),valid_reencryption=valid,residual_equivalence_certified=valid,plaintext_classes=len(classes),legal_keys=len(o['keys']),facts=e['facts'],null_emissions=len(neg['keys']),status=o['status']))
 summaries=[]
 for model in MODELS:
  gs=[g for g in grades if g['model']==model]
  if not gs:continue
  passed=sum(g['owner_pass']for g in gs)>=3 and all(g['null_emissions']==0 for g in gs);s=dict(model=model,passes=sum(g['owner_pass']for g in gs),exact=sum(g['exact']for g in gs),correct=[g['correct']for g in gs],passed=passed,status='PASS'if passed else'GATE_FAIL',null_emissions=sum(g['null_emissions']for g in gs));summaries.append(s);write(R/f'{"GATE"if phase=="gate"else"PILOT"}1074_deferred_{model}.json',dict(summary=s,grades=gs))
 write(R/f'DEFERRED_{phase.upper()}1074.json',dict(models=summaries,grades=grades,gate_credit=phase=='gate'));clock('deferred_'+phase+'_graded',results=summaries);checkpoint('deferred '+phase+' independent equivalence grades')
def eye_prepare():
 clock('deferred_eye_prepare_before');models=[r['model']for r in read(R/'DEFERRED_GATE1074.json')['models']if r['passed']];price=read(R/'DEFERRED_CONTROLS1074.json')['models'];assert clock('deferred_eye_price')+sum(5*next(r['price']['seconds']for r in price if r['model']==m)for m in models)*5+300<10200;write(R/'DEFERRED_EYE_FREEZE1074.json',dict(models=models,gate=pin(R/'DEFERRED_GATE1074.json'),model=pin(R/'DEFERRED_MODEL1074.json'),binary=pin(G/'deferred'),null_seeds='1074950000+100*rank+i',cap=120,runs=1,null_threshold='>1/4emitting=>NULL_LOOSE',packet_sha256=PACKET_SHA,prices=[dict(model=m,domain=domain(m),seconds=next(r['price']['seconds']for r in price if r['model']==m))for m in models]));clock('deferred_eye_frozen');checkpoint('freeze passing deferred single-use Eye censuses')
def eye_nulls():
 clock('deferred_eye_nulls_before');pushed(R/'DEFERRED_EYE_FREEZE1074.json');f=read(R/'DEFERRED_EYE_FREEZE1074.json');ct=read(G/'inputs/EYE_INPUT.json')['ciphertext'];assert sha(G/'inputs/EYE_INPUT.json')==PACKET_SHA;rows=[]
 for model in f['models']:
  for i in range(4):
   seed=1074950000+100*MODELS.index(model)+i;child,cert=make_null(ct,seed);assert cert['original_windows']==18 and cert['all_original_isomorphs_preserved'];ip=G/f'inputs/eye_deferred_{model}_null_{i}.json';write(ip,dict(ciphertext=child));cp=R/f'DEFERRED_EYE_NULLCERT_{model}_{i}.json';write(cp,cert);o,c=solve(model,child,f'eye_deferred_{model}_null_{i}');rows.append(dict(model=model,case=i,packet=pin(ip),certificate=pin(cp),call=c,keys=len(o['keys'])))
 write(R/'DEFERRED_NULLS1074.json',dict(rows=rows,all_outputs_sealed_before_parent=True,models=[dict(model=m,emitting_nulls=sum(r['keys']>0 for r in rows if r['model']==m),NULL_LOOSE=sum(r['keys']>0 for r in rows if r['model']==m)>1)for m in f['models']]));clock('deferred_eye_nulls_sealed');checkpoint('seal all deferred Eye-parent null outputs')
def eye_census():
 clock('deferred_eye_census_before');pushed(R/'DEFERRED_NULLS1074.json');f=read(R/'DEFERRED_EYE_FREEZE1074.json');assert sha(G/'deferred')==f['binary']['sha256'];ct=read(G/'inputs/EYE_INPUT.json')['ciphertext'];rows=[];assert not(R/'DEFERRED_EYE_KEY_SEAL1074.json').exists()
 for model in f['models']:
  o,c=solve(model,ct,f'eye_deferred_{model}_parent');rows.append(dict(model=model,domain=domain(model),keys=o['keys'],call=c))
 write(R/'DEFERRED_EYE_KEY_SEAL1074.json',dict(rows=rows,keys_sealed_before_explicit_decode=True));clock('deferred_eye_keys_sealed');checkpoint('seal exact deferred Eye key sets before text export')
def eye_decode():
 clock('deferred_eye_decode_before');pushed(R/'DEFERRED_EYE_KEY_SEAL1074.json');ct=read(G/'inputs/EYE_INPUT.json')['ciphertext'];rows=read(R/'DEFERRED_EYE_KEY_SEAL1074.json')['rows'];null=read(R/'DEFERRED_NULLS1074.json');results=[]
 from fn1074_readability import features,independent_features
 for r in rows:
  witnesses=[]
  for key in r['keys']:
   text=literal_decode(r['model'],key,ct);assert text is not None and physical(r['model'],key,text)==ct;a=features(text);b=independent_features(text);assert all(abs(a[k]-b[k])<1e-7 for k in a);witnesses.append(dict(key=key,plaintext=[''.join(ABC[x]for x in row)for row in text],card=a,reencrypted_characters=sum(L)))
  ns=next(x for x in null['models']if x['model']==r['model']);result=dict(model=r['model'],kind='deferred',status='NULL_LOOSE'if ns['NULL_LOOSE']else'LEGAL_KEY'if witnesses else'EYE_EMPTY',domain=r['domain'],legal_keys=len(witnesses),readable_admissions=sum(w['card']['accepted_v3']for w in witnesses),witnesses=witnesses,null=ns,call=r['call']);write(R/f'EYE1074_deferred_{r["model"]}.json',result);results.append(result)
 write(R/'DEFERRED_EYE1074.json',dict(models=results,legal_keys=sum(r['legal_keys']for r in results),readable_admissions=sum(r['readable_admissions']for r in results)));clock('deferred_eye_complete');checkpoint('independent deferred all-body replay and report-only scoring')
if __name__=='__main__':
 action=sys.argv[1]
 if len(sys.argv)>2:globals()[action](sys.argv[2])
 else:globals()[action]()
