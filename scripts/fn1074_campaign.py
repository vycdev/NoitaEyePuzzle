from fn1074_solver import *
from fn1074_sources import makeplant
from fn1074_nulls import make_null
BASE={'free_pilot':1074200000,'free_gate':1074250000,'affine_pilot':1074300000,'affine_gate':1074400000,'affine_weavegate':1074400000}
def generate(phase):
 clock(phase+'_generate_before');pushed(R/'MODEL1074.json');kind,part=phase.split('_');model=read(R/'MODEL1074.json');allocation=model['source_allocation'].get('affine_gate'if phase=='affine_weavegate'else phase)
 if allocation is None:allocation={m:model['source_allocation']['remaining'][4*j:4*j+4]for j,m in enumerate(MODELS)}
 selected=MODELS
 if part=='weavegate':selected=['WEAVE3']
 if part=='gate':
  pilot=read(R/f'PILOT1074_{kind}.json');selected=[r['model']for r in pilot['models']if r['passed']]
 assert not(R/f'{phase.upper()}_INPUT1074.json').exists();entries=[]
 for m in selected:
  mi=MODELS.index(m)
  for i in range(4):
   seed=BASE[phase]+1000*mi+i;rng=random.Random(seed+100000);K=sizes(m)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(83)];nr=random.Random(seed+200000)
   if kind=='free':naming=list(range(83));nr.shuffle(naming);affine=None
   else:
    aa=nr.randrange(1,83);bb=nr.randrange(83);naming=[(aa*j+bb)%83 for j in range(83)];affine=[aa,bb]
   book=allocation[m][i];pt,rank,source,facts=makeplant(m,key,book,seed);ct=[[naming[x]for x in row]for row in rank];name=f'{phase}_{m}_{i}'
   ip=G/f'inputs/{name}.json';ap=G/f'answers/{name}.json';np_=G/f'inputs/{name}_null.json';write(ip,dict(ciphertext=ct));write(ap,dict(key=key,naming=naming,affine=affine,plaintext=pt,source=source));child,cert=make_null(ct,seed+300000);write(np_,dict(ciphertext=child));cp=R/f'{phase.upper()}_NULLCERT_{m}_{i}.json';write(cp,cert)
   entries.append(dict(model=m,case=i,book=book,seed=seed,input=pin(ip),answer=pin(ap),null=pin(np_),certificate=pin(cp),facts=facts,noncopy=source['deliberately_noncopied_passage']))
 write(R/f'{phase.upper()}_INPUT1074.json',dict(entries=entries,model=pin(R/'MODEL1074.json'),answers_read_for_grading=False));clock(phase+'_inputs_sealed');checkpoint(phase+' input seals before solving')
def run(phase):
 clock(phase+'_run_before');kind,part=phase.split('_');es=read(R/f'{phase.upper()}_INPUT1074.json')['entries'];outs=[]
 assert not(R/f'{phase.upper()}_OUTPUT1074.json').exists()
 for k in ['null','input']:
  for e in es:
   ct=read(ROOT/e[k]['path'])['ciphertext'];o,c=solve(e['model'],ct,f"{phase}_{e['model']}_{e['case']}_{k}",kind=kind);outs.append(dict(model=e['model'],case=e['case'],kind=k,call=c));print('SOLVED',c['label'],c['status'],c['solutions'],flush=True)
 write(R/f'{phase.upper()}_OUTPUT1074.json',dict(outputs=outs,answers_read_for_grading=False));clock(phase+'_outputs_sealed');checkpoint(phase+' all outputs pushed before answer reveal')
def grade(phase):
 clock(phase+'_grade_before');kind,part=phase.split('_');pushed(R/f'{phase.upper()}_OUTPUT1074.json');es=read(R/f'{phase.upper()}_INPUT1074.json')['entries'];outs=read(R/f'{phase.upper()}_OUTPUT1074.json')['outputs'];grades=[]
 for e in es:
  model=e['model'];a=read(ROOT/e['answer']['path']);ct=read(ROOT/e['input']['path'])['ciphertext'];o=read(ROOT/next(x['call']['output']['path']for x in outs if(x['model'],x['case'],x['kind'])==(model,e['case'],'input')));neg=read(ROOT/next(x['call']['output']['path']for x in outs if(x['model'],x['case'],x['kind'])==(model,e['case'],'null')));sol=o.get('solutions',o.get('keys',[]));ns=neg.get('solutions',neg.get('keys',[]));assert named_encode(model,a['key'],a['plaintext'],a['naming'])==ct
  pt=decode_solution(model,ct,sol[0],kind=kind)if sol else None;correct=sum(x==y for r,s in zip(pt,a['plaintext'])for x,y in zip(r,s))if pt else 0;valid=pt is not None;complete=o['status']=='COMPLETE';unique=None
  if kind=='affine'and complete:
   classes={digest(decode_solution(model,ct,s,kind=kind))for s in sol};unique=len(classes)==1
   assert a['affine']+a['key']in sol
  nullreadable=0
  if ns:
   from m84_1073_readability import features
   nullreadable=sum(features(decode_solution(model,read(ROOT/e['null']['path'])['ciphertext'],s,kind=kind))['accepted_v3']for s in ns[:64])
  passed=complete and e['facts']['pass']and correct/sum(L)>=.98 and valid and(unique is not True or correct==sum(L))and not ns and neg['status']=='COMPLETE'
  grades.append(dict(model=model,case=e['case'],status=o['status'],legal_solutions=len(sol),complete=complete,correct=correct,total=sum(L),owner_pass=passed,exact=correct==sum(L),valid_all_nine_reencryption=valid,residuals_certified=valid,unique_plaintext=unique,facts=e['facts'],null_emissions=len(ns),null_status=neg['status'],null_readable_sample=nullreadable,selected=sol[0]if sol else None,planted_key=a['key'],ciphertext_equivalence='Selected independent literal inverse re-encrypts every character through the legal selected naming; planted source independently re-encrypts identically. Capped collections are not exhaustive and receive no gate credit.'))
 summaries=[]
 for m in MODELS:
  gs=[g for g in grades if g['model']==m]
  if not gs:continue
  passed=sum(g['owner_pass']for g in gs)>=3 and all(g['null_emissions']==0 and g['null_status']in ['COMPLETE','STRUCTURE_REJECTED']for g in gs)
  summary=dict(model=m,kind=kind,passes=sum(g['owner_pass']for g in gs),exact=sum(g['exact']for g in gs),correct=[g['correct']for g in gs],passed=passed,status='PASS'if passed else'FN_WALL'if kind=='free'and any(not g['complete']for g in gs)else'GATE_FAIL',null_emissions=sum(g['null_emissions']for g in gs));summaries.append(summary);write(R/f'{"GATE"if part in ["gate","weavegate"]else"PILOT"}1074_{kind}_{m}.json',dict(summary=summary,grades=gs))
 write(R/f'{"GATE_EXTRA"if part=="weavegate"else"GATE"if part=="gate"else"PILOT"}1074_{kind}.json',dict(models=summaries,grades=grades,owner_gate_credit=part in ['gate','weavegate'],answers_revealed_after_pushed_outputs=True));clock(phase+'_graded',results=summaries);checkpoint(phase+' complete recovery and equivalence grading')
if __name__=='__main__':globals()[sys.argv[1]](sys.argv[2])
