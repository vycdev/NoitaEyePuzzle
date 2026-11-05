from fs1076_selector import *
from fs1076_sources import makeplant
from fs1076_nulls import make_null
def model_freeze():
 clock('model_freeze_before');sel=read(R/'SELECTOR1076.json');pushed(R/'SELECTOR1076.json')
 write(R/'MODEL1076.json',dict(status='FROZEN_BEFORE_FRESH_PLANTS',inherited_model=pin(ROOT/'results/free_naming_1074_20261105/MODEL1074.json'),scope='The four free-naming charts only; fixed alphabetical A27 source ranks, independent body resets, every clock and q unknown, arbitrary bijection of all83 labels. No plaintext-copy constraint.',enumerator=pin(R/'ENUM_FREEZE1076.json'),selector=pin(R/'SELECTOR1076.json'),sources=pin(R/'SOURCES1076.json'),source_allocation=read(R/'SOURCES1076.json')['allocation'],generator=pin(ROOT/'scripts/fs1076_sources.py'),campaign=pin(Path(__file__)),seeds=dict(pilot=1076200000,gate=1076300000,key_offset=100000,naming_offset=200000,null_offset=300000,eye_null=1076400000),cap_seconds=CAP,class_cap=LIMIT,owner_rule='4fresh cases per chart; >=3recover>=98%, all residuals certified by both legal selected/planted keys reencrypting all9 bodies identically; unique exact plaintext requires exact; all4 matched nulls complete and no readable selected top choice. Every timeout/class cap unresolved, never a pass. Source facts same1074; failed facts retained, no redraw.',source_conditioning='Public prose windows; artificial fork joins; two model-conditioned four-character windows for49mask. Deliberately noncopied shifted34-character passage in each plant. No language score during generation.',null='1073 parent kernel preserving lengths/forks/49mask/no doubles/per-body histogram/all detected isomorph patterns. Empty legal set is a silent null; a complete legal set is ranked and top tested by frozen A27v3. Eye null>1of4 emitting any class=>NULL_LOOSE and Eye report-only.',eye='One exhaustive free-naming call/chart only after a fresh4owner gate, same300s/200000classes. Null outputs pushed first; every Eye class output hash sealed and pushed before any plaintext read. Acceptance is not a solve.',class_equivalence='Identical suffix plaintext across names/clocks grouped; every q-derived first-letter vector retained with legal canonical witness. Owner differences require selected and planted physical re-encryption, not presumed correctness.',framing=dict(lengths=L,forks=TREE,mask=MASK),scorer='A27v3 report-only; frozen selector ranks complete legal sets and never prunes.',workers=1,threads=1))
 clock('model_freeze_complete');checkpoint('freeze fresh planted pilot and owner gate protocol')
def generate(phase,models=None):
 clock(phase+'_generate_before');pushed(R/'MODEL1076.json');f=read(R/'MODEL1076.json');models=models or MODELS;entries=[]
 for m in models:
  for i,b in enumerate(f['source_allocation'][phase][m]):
   seed=(1076200000 if phase=='pilot'else 1076300000)+1000*MODELS.index(m)+i;rng=random.Random(seed+100000);K=sizes(m)[0];key=[rng.randrange(K),rng.randrange(K),rng.randrange(83)];naming=list(range(83));random.Random(seed+200000).shuffle(naming)
   pt,rank,source,facts=makeplant(m,key,b,seed);ct=[[naming[x]for x in row]for row in rank];name=f'{phase}_{m}_{i}';ip=G/f'inputs/{name}.json';ap=G/f'answers/{name}.json';np_=G/f'inputs/{name}_null.json'
   write(ip,dict(ciphertext=ct));write(ap,dict(key=key,naming=naming,plaintext=pt,source=source));child,cert=make_null(ct,seed+300000);write(np_,dict(ciphertext=child));cp=R/f'{phase.upper()}_NULLCERT1076_{m}_{i}.json';write(cp,cert)
   entries.append(dict(model=m,case=i,book=b,seed=seed,input=pin(ip),answer=pin(ap),null=pin(np_),certificate=pin(cp),facts=facts,noncopy=source['deliberately_noncopied_passage']))
 write(R/f'{phase.upper()}_INPUT1076.json',dict(entries=entries,model=pin(R/'MODEL1076.json'),answers_read_for_grading=False))
 res=read(R/'RESERVATIONS1076.json');res['used_ids']=sorted(set(res['used_ids'])|{e['book']for e in entries});write(R/'RESERVATIONS1076.json',res)
 clock(phase+'_inputs_sealed',cases=len(entries));checkpoint(phase+' fresh input seals before solving')
def run(phase):
 clock(phase+'_run_before');es=read(R/f'{phase.upper()}_INPUT1076.json')['entries'];outputs=[]
 for k in ['null','input']:
  for e in sorted(es,key=lambda x:(['WEAVE3','RANK7','FOLD11','ROTATE7'].index(x['model']),x['case'])):
   label=f"{phase}_{e['model']}_{e['case']}_{k}";ct=read(ROOT/e[k]['path'])['ciphertext'];o,c=solve(e['model'],ct,label);selection=select(o);sp=G/f'outputs/{label}.selection.json';write(sp,selection)
   outputs.append(dict(model=e['model'],case=e['case'],kind=k,call=c,selection=pin(sp),selection_status=selection['status'],selected=selection['selected']))
   write(R/f'{phase.upper()}_OUTPUT1076.json',dict(outputs=outputs,answers_read_for_grading=False,complete_cohort=False));print('SOLVED',label,c['status'],c['classes'],selection['status'],flush=True)
 write(R/f'{phase.upper()}_OUTPUT1076.json',dict(outputs=outputs,answers_read_for_grading=False,complete_cohort=True));clock(phase+'_outputs_sealed');checkpoint(phase+' complete legal sets and language selections before answer reveal')
def grade(phase):
 clock(phase+'_grade_before');pushed(R/f'{phase.upper()}_OUTPUT1076.json');es=read(R/f'{phase.upper()}_INPUT1076.json')['entries'];outputs=read(R/f'{phase.upper()}_OUTPUT1076.json');assert outputs['complete_cohort'];grades=[]
 from fs1076_readability import features
 for e in es:
  m=e['model'];a=read(ROOT/e['answer']['path']);ct=read(ROOT/e['input']['path'])['ciphertext'];planted_rank=physical(m,a['key'],a['plaintext']);assert [[a['naming'][x]for x in row]for row in planted_rank]==ct
  own=next(z for z in outputs['outputs']if(z['model'],z['case'],z['kind'])==(m,e['case'],'input'));neg=next(z for z in outputs['outputs']if(z['model'],z['case'],z['kind'])==(m,e['case'],'null'));chosen=own['selected'];pt=decode_solution(m,ct,chosen['solution'])if chosen else None
  correct=sum(x==y for r,s in zip(pt,a['plaintext'])for x,y in zip(r,s))if pt else 0;sel=read(ROOT/own['selection']['path']);rank=None
  if 'ranks'in sel:
   h=digest(coreof(a['plaintext']))
   with(ROOT/sel['ranks']['path']).open()as f:
    for line in f:
     z=json.loads(line)
     if z['core_sha256']==h:rank=z['rank'];break
   assert rank is not None,'TRUE_CLASS_MISSING_FROM_COMPLETE_SET'
  nullpt=decode_solution(m,read(ROOT/e['null']['path'])['ciphertext'],neg['selected']['solution'])if neg['selected']else None;nullscore=features(nullpt)if nullpt else None;nullread=bool(nullscore and nullscore['accepted_v3'])
  complete=own['call']['status']in ['COMPLETE','STRUCTURE_REJECTED'];nullcomplete=neg['call']['status']in ['COMPLETE','STRUCTURE_REJECTED'];unique=own['call']['exact_texts']==1 and complete
  passed=complete and e['facts']['pass']and correct>=math.ceil(.98*sum(L))and pt is not None and(not unique or correct==sum(L))and nullcomplete and not nullread
  grades.append(dict(model=m,case=e['case'],book=e['book'],classes=own['call']['classes'],exact_text_variants=own['call']['exact_texts'],status=own['call']['status'],true_class_rank=rank,correct=correct,total=sum(L),exact=correct==sum(L),unique_plaintext=unique,owner_pass=passed,facts=e['facts'],selected_A27_v3=features(pt)if pt else None,legal_all_nine_reencryption=pt is not None,residuals_certified_by_two_physical_keys=pt is not None,null_classes=neg['call']['classes'],null_status=neg['call']['status'],null_readable=nullread,null_A27_v3=nullscore))
 summaries=[]
 for m in MODELS:
  gs=[z for z in grades if z['model']==m]
  if not gs:continue
  ok=sum(z['owner_pass']for z in gs)>=3 and all(z['null_status']in ['COMPLETE','STRUCTURE_REJECTED']and not z['null_readable']for z in gs)
  status='PASS'if ok else'ENUM_CAPPED'if any(z['status']not in ['COMPLETE','STRUCTURE_REJECTED']for z in gs)else'SEL_WEAK'if any(z['correct']<math.ceil(.98*sum(L))for z in gs)else'GATE_FAIL'
  summary=dict(model=m,passes=sum(z['owner_pass']for z in gs),passed=ok,status=status,correct=[z['correct']for z in gs],true_class_ranks=[z['true_class_rank']for z in gs],class_counts=[z['classes']for z in gs],null_emitting=sum(z['null_classes']>0 for z in gs),null_readable=sum(z['null_readable']for z in gs));summaries.append(summary);write(R/f'{"PILOT"if phase=="pilot"else"GATE"}1076_{m}.json',dict(summary=summary,grades=gs))
 write(R/f'{"PILOT"if phase=="pilot"else"GATE"}1076.json',dict(models=summaries,grades=grades,answers_revealed_after_pushed_outputs=True));clock(phase+'_graded',summaries=summaries);checkpoint(phase+' independent recovery and equivalence grades')
if __name__=='__main__':
 action=sys.argv[1]
 if action=='freeze':model_freeze()
 elif action=='generate':generate(sys.argv[2],sys.argv[3:]or None)
 else:globals()[action](sys.argv[2])
