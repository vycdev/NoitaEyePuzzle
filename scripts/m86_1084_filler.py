"""Fact-conditioned source law; unchanged1080certified puzzle search and cap."""
from m86_1084_common import *
from m86_1084_sources import sources
FR=R/'filler';FG=G/'filler'
def context():
 import numpy as np
 for p in [FR,FG,*[FG/s for s in ['tmp','cache','books','inputs','answers','outputs']]]:p.mkdir(parents=True,exist_ok=True)
 ns=dict(globals(),R=FR,G=FG,MODELS=['RANK7','ROTATE7','FOLD11','WEAVE3'],CAP=120,TOP=5,np=np,ctypes=C,COPIES=[])
 defs(ROOT/'scripts/fs1076_model.py',{'sizes','domain','emit','encode','physical','literal_decode'},ns)
 defs(ROOT/'scripts/fs1076_solver.py',{'coreof','firstof','class_plain','fast_decode'},ns)
 defs(ROOT/'scripts/bf1080_solver.py',{'framed','solve','decode','plaintext','verify'},ns)
 defs(ROOT/'scripts/bf1080_campaign.py',{'builder'},ns)
 defs(ROOT/'scripts/m81_1054_nulls.py',{'Hit','arr','null'},ns);ns['_null']=ns['null']
 defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},ns)
 defs(ROOT/'scripts/bf1080_nulls.py',{'make_null'},ns)
 imp=read(ROOT/'results/best_first_1080_20261105/IMPLEMENTATION1080.json');src=ROOT/imp['binary']['path'];assert sha(src)==imp['binary']['sha256']
 if not(FG/'search').exists():shutil.copy2(src,FG/'search')
 assert sha(FG/'search')==imp['binary']['sha256']
 if not(FR/'IMPLEMENTATION1080.json').exists():write(FR/'IMPLEMENTATION1080.json',imp)
 return ns
def freeze():
 clock('stage3_before');assert clock('stage3_admission')<=10500,'Fewer than35minutes remain: filler not admitted'
 ns=context();p=ROOT/'results/best_first_1080_20261105/EYE1080_EN_ROTATE7.json';old=read(p);c=old['call'];ip=ROOT/c['input']['path'];assert sha(ip)==c['input']['sha256'];lines=ip.read_text().splitlines();B=int(lines[0]);ct=[list(map(int,z.split()[1:]))for z in lines[1:B+1]];o,replay=ns['solve']('ROTATE7',ct,'historical1080_EMPTY_replay');assert o['status']=='EMPTY'
 write(R/'FILLER_FREEZE1084.json',dict(before_any_filler_plant=True,models=['RANK7','FOLD11'],source_law='Draw key and book once from fixed streams. Repeatedly call unchanged1080/1076verbatim-prose constructor with new prospective passage seeds until ALL unchanged1074/1076facts pass. First admissible draw retained. Cap2000passage draws perbook; failure remains a source-law cap, no key/book redraw. No recovery score, class rank or solver output enters acceptance.',input_facts=['lengths98/102/117/101/136/123/118/119/113','36forks','24=/4!=/4=/4!=/13=mask','zero doubles','all83labels','Pearson<=180unchanged','maximumcount<=35','mask source construction PASS'],source_builder=pin(ROOT/'scripts/bf1080_campaign.py'),fact_checker=pin(ROOT/'scripts/fs1076_sources.py'),selector=pin(ROOT/'generated/fs1076/selector27.bin'),source='1076natural windows with disclosed fork/bridge joins and deliberately noncopied34sourceinterval; no18literalcopyassumption.',search=pin(ROOT/'results/best_first_1080_20261105/IMPLEMENTATION1080.json'),budget=pin(ROOT/'results/best_first_1080_20261105/SEARCH_BUDGET1080.json'),unchanged_binary=pin(FG/'search'),K=5,cap_seconds=120,wrapper=pin(Path(__file__)),historical_empty_replay=dict(result=pin(p),call=replay,new_coverage=False),null='Unchanged1076histogram/fork/mask/no-double/original-isomorph kernel and exact1080parent-plaintext feasibility test; all recovery nulls EMPTY. No null redraw.',seeds=dict(passage='1084400000+100000*modelindex+20000*(gate)+2000*case+draw',key='1084700000+10000*modelindex+1000*(gate)+case',naming='1084800000+10000*modelindex+1000*(gate)+case',null='1084900000+10000*modelindex+1000*(gate)+case',eye='1084990000+100*modelindex+i'),owner_rule=read(R/'PINS1084.json')['owner_rule'],historical_failed1080cases='Preserved verbatim and never regraded; this is a separately frozen prospective conditional source law.',sealing='Input pins pushed before solve, selected outputs pushed before separate grading; one executor procedural separation only.'))
 checkpoint('freeze RANK7 FOLD11 fact-conditioned source law unchanged search cap')
def generate(m,phase):
 clock('stage3_generate_before',model=m,phase=phase);pushed(R/'FILLER_FREEZE1084.json');ns=context();books=sources(m,phase);mi=['RANK7','FOLD11'].index(m);gate=phase=='gate';entries=[]
 if gate:assert read(R/f'FILLER_{m}_pilot_GRADE1084.json')['passed']
 for i,b in enumerate(books):
  shutil.copyfile(ROOT/b['normalized']['path'],FG/f'books/A27_{b["book"]}.txt');ks=1084700000+10000*mi+1000*gate+i;rng=random.Random(ks);key=[rng.randrange(82),rng.randrange(82),rng.randrange(83)];draws=[]
  for draw in range(2000):
   seed=1084400000+100000*mi+20000*gate+2000*i+draw;pt,rank,prov,facts=ns['builder'](m,key,b['book'],seed);draws.append(dict(draw=draw,seed=seed,facts=facts))
   if facts['pass']:break
  else:raise RuntimeError('TASK_TIME_LIMIT_OR_FROZEN2000FACT_DRAWS_EXHAUSTED: keep key/book and report unresolved source generation')
  sig=list(range(83));random.Random(1084800000+10000*mi+1000*gate+i).shuffle(sig);ct=[[sig[x]for x in row]for row in rank];child,cert=ns['make_null'](ct,1084900000+10000*mi+1000*gate+i);name=f'{m}_{phase}_{i}';ip=FG/f'inputs/{name}.json';ap=FG/f'answers/{name}.json';np_=FG/f'inputs/{name}_null.json';write(ip,dict(ciphertext=ct));write(ap,dict(key=key,naming=sig,plaintext=pt,source=prov));write(np_,dict(ciphertext=child));o,call=ns['solve'](m,child,name+'_parent_absence',given=pt);cert['parent_plaintext_absent']=o['status']=='EMPTY';cert['parent_call']=call;cp=R/f'FILLER_{m}_{phase}_NULLCERT{i}_1084.json';write(cp,cert);entries.append(dict(i=i,book=b['book'],key_seed=ks,passage_seed=seed,draws=draws,input=pin(ip),answer=pin(ap),null=pin(np_),certificate=pin(cp),facts=facts,parent_absent=cert['parent_plaintext_absent']))
 write(R/f'FILLER_{m}_{phase}_INPUT_SEAL1084.json',dict(model=m,phase=phase,entries=entries));checkpoint(f'fact-conditioned {m} {phase} inputs before solver')
def run(m,phase):
 clock('stage3_solve_before',model=m,phase=phase);p=R/f'FILLER_{m}_{phase}_INPUT_SEAL1084.json';pushed(p);ns=context();outs=[]
 for e in read(p)['entries']:
  for kind in ['input','null']:
   ct=read(ROOT/e[kind]['path'])['ciphertext'];o,c=ns['solve'](m,ct,f'{m}_{phase}_{e["i"]}_{kind}');ns['verify'](m,ct,o);outs.append(dict(i=e['i'],kind=kind,call=c))
 write(R/f'FILLER_{m}_{phase}_OUTPUT_SEAL1084.json',dict(model=m,phase=phase,outputs=outs,all_before_answers=True));checkpoint(f'fact-conditioned {m} {phase} selected outputs before answers')
def grade(m,phase):
 clock('stage3_grade_before',model=m,phase=phase);p=R/f'FILLER_{m}_{phase}_OUTPUT_SEAL1084.json';pushed(p);outs=read(p)['outputs'];ns=context();rows=[]
 for e in read(R/f'FILLER_{m}_{phase}_INPUT_SEAL1084.json')['entries']:
  ans=read(ROOT/e['answer']['path']);ct=read(ROOT/e['input']['path'])['ciphertext'];assert [[ans['naming'][x]for x in row]for row in ns['physical'](m,ans['key'],ans['plaintext'])]==ct;pc=next(z['call']for z in outs if z['i']==e['i']and z['kind']=='input');nc=next(z['call']for z in outs if z['i']==e['i']and z['kind']=='null');o=read(ROOT/pc['output']['path']);good=o['status']=='CERTIFIED_TOPK';pt=ns['decode'](m,ct,o['classes'][0]['solution'])if good else None;cor=sum(a==b for r,s in zip(ans['plaintext'],pt)for a,b in zip(r,s))if pt else 0;residuals=[dict(body=i,offset=j,truth=a,selected=b)for i,(r,s)in enumerate(zip(ans['plaintext'],pt))for j,(a,b)in enumerate(zip(r,s))if a!=b]if pt else[];passed=good and cor>=1007 and e['facts']['pass']and nc['status']=='EMPTY'and e['parent_absent'];eq=FG/f'outputs/{m}_{phase}_{e["i"]}_equivalence.json';write(eq,dict(planted=ans,selected=o['classes'][0]if good else None,selected_plaintext=pt,residuals=residuals,all_reencrypted=good));rows.append(dict(i=e['i'],book=e['book'],correct=cor,total=1027,exact=cor==1027,success=passed,status=o['status'],null_empty=nc['status']=='EMPTY',parent_absent=e['parent_absent'],facts=e['facts'],fact_draws=len(e['draws']),equivalence=pin(eq)))
 good=sum(z['success']for z in rows);passed=good>=3 and all(z['null_empty']and z['parent_absent']for z in rows);write(R/f'FILLER_{m}_{phase}_GRADE1084.json',dict(model=m,phase=phase,passed=passed,successes=good,rows=rows,diagnosis='No stall'if passed else'UNRESOLVED search counts as gate failure; fact-conditioned sources never redrawn from recovery outcomes.'));clock('stage3_cohort_checkpoint',model=m,phase=phase,successes=good,passed=passed);checkpoint(f'fact-conditioned {m} {phase} owner grades {good} of4')
def eye(m):
 clock('stage3_eye_before',model=m);gp=R/f'FILLER_{m}_gate_GRADE1084.json';pushed(gp);assert read(gp)['passed'];access=R/f'FILLER_{m}_EYE_ACCESS1084.json';assert not access.exists();ns=context();write(R/f'FILLER_{m}_EYE_FREEZE1084.json',dict(model=m,gate=pin(gp),settings=pin(R/'FILLER_FREEZE1084.json'),parent_calls=1,cap=120,naming='All83!naming classes',prior='All933framing facts known; failed1080cohorts preserved. Prediction: one legal class under new gated chart; no copied-source premise.'));checkpoint(f'fact-conditioned {m} freeze one Eye run')
 from m86_1084_eye import load_eye
 ct,p=load_eye();write(access,dict(parent_calls=0,status='NULLS',packet=p));rows=[];mi=['RANK7','FOLD11'].index(m)
 for i in range(4):
  child,cert=ns['make_null'](ct,1084990000+100*mi+i);ip=FG/f'inputs/eye_{m}_null{i}.json';cp=R/f'FILLER_{m}_EYE_NULLCERT{i}_1084.json';write(ip,dict(ciphertext=child));write(cp,cert);rows.append(dict(i=i,input=pin(ip),certificate=pin(cp)))
 write(R/f'FILLER_{m}_EYE_NULL_INPUT_SEAL1084.json',dict(rows=rows));checkpoint(f'fact-conditioned {m} four Eye null inputs sealed')
 for row in rows:o,c=ns['solve'](m,read(ROOT/row['input']['path'])['ciphertext'],f'eye_{m}_null{row["i"]}');row['call']=c
 write(R/f'FILLER_{m}_EYE_NULL_OUTPUT_SEAL1084.json',dict(rows=rows));checkpoint(f'fact-conditioned {m} four Eye null outputs sealed')
 if not all(z['call']['status']=='EMPTY'for z in rows):write(R/f'FILLER_{m}_EYE1084.json',dict(verdict='NULL_NONEMPTY_OR_UNRESOLVED',parent_calls=0));return
 o,c=ns['solve'](m,ct,f'eye_{m}_parent');write(R/f'FILLER_{m}_EYE_CLASS_SEAL1084.json',dict(call=c,before_readout=True));write(access,dict(parent_calls=1,status='SEALED',packet=p));checkpoint(f'fact-conditioned {m} sole Eye classes sealed before readout')
 review=[]
 for z in o['classes']:
  pt=ns['decode'](m,ct,z['solution']);text=[''.join(ABC[a]for a in r)for r in pt];review.append(text);print('SEALED LEGAL EYE FILLER',m,canon(text),flush=True)
 rp=FG/f'outputs/eye_{m}_readout.json';write(rp,dict(texts=review));write(R/f'FILLER_{m}_EYE1084.json',dict(verdict='EYE_EMPTY'if o['status']=='EMPTY'else'UNRESOLVED_EYE'if o['status']=='UNRESOLVED'else'LEGAL_CLASSES',classes=len(review),call=c,parent_calls=1,review=pin(rp)));clock('stage3_eye_complete',model=m,status=o['status'],classes=len(review));checkpoint(f'fact-conditioned {m} Eye result {o["status"]}')
 if review:raise SystemExit('LEGAL_CLASS_REVIEW_REQUIRED: stop other stages and inspect sealed text')
def driver():
 clock('stage3_driver_before');freeze();rows=[]
 for m in ['RANK7','FOLD11']:
  row=dict(model=m)
  for phase in ['pilot','gate']:
   for action in ['generate','run','grade']:subprocess.run([PY,str(Path(__file__)),action,m,phase],check=True)
   g=read(R/f'FILLER_{m}_{phase}_GRADE1084.json');row[phase]=g['successes'];row[phase+'_passed']=g['passed']
   if not g['passed']:break
  if row.get('gate_passed'):eye(m);row['eye']=read(R/f'FILLER_{m}_EYE1084.json')['verdict']
  rows.append(row);write(R/'FILLER_STATUS1084.json',dict(rows=rows));checkpoint(f'fact-conditioned {m} checkpoint')
 clock('stage3_complete');checkpoint('RANK7 FOLD11 fact-conditioned source campaign complete')
if __name__=='__main__':
 if sys.argv[1]in ['driver','freeze']:globals()[sys.argv[1]]()
 elif sys.argv[1]=='eye':eye(sys.argv[2])
 else:globals()[sys.argv[1]](sys.argv[2],sys.argv[3])
