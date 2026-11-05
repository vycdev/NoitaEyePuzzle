"""Prospectively sealed recovery cohorts; no Eye import at module load."""
from pd1086_first_solver import *
from pd1086_source import sources,source_join,measures,facts,make_null

def freeze():
 clock('stage3_freeze_before');ready=read(R/'POWER_FIRST1086.json')['kept'];assert ready
 if 'H27'in ready:
  from pd1086_knowntext import qualify
  qualify()
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/fs1076_score.cpp'),'-o',str(G/'score')],check=True)
 write(R/'RECOVERY_FREEZE1086.json',dict(before_any_recovery_plant=True,recipes=ready,menu_order=[m['name']for m in MENU],implementation=pin(R/'IMPLEMENTATION_CP1086.json'),engine_source=pin(ROOT/'scripts/pd1086_first_solver.py'),first_mode_freeze=pin(R/'FIRST_FREEZE1086.json'),selector_source=pin(ROOT/'scripts/fs1076_score.cpp'),selector_binary=pin(G/'score'),selector=pin(OLD/'SELECTOR1076.json'),cap_seconds=120,class_cap=65536,source='Same1085joined-prose source law as development,18copies,36forks,two5characterclass-preservingbridges;onebook/keydraw;100000bridgeattempts,nooutcomeredraw. Disjoint4Englishprosebooksperpilotandgatefromreserved40candidates.',source_facts=read(R/'MENU_FREEZE1086.json')['admission'],files=[pin(ROOT/'scripts'/z)for z in ['pd1086_models.py','pd1086_source.py','pd1086_first_solver.py','pd1086_cp_solver.py','pd1086_census_solver.py','pd1086_campaign.py','pd1086_eye.py','pd1086_knowntext.py','pd1086_knowntext.cpp']],pilot_seed=1086100000,gate_seed=1086200000,naming_seed_offset=3000,null_seed_offset=1000,null='Unchanged1084strictblocklaw; all detected spans and borders locked, histograms,forks,mask,nodoubles,lengths retained,>=30changesandnonrename. Every recovery null must finish EMPTY. For H27joint-map parent exclusion must be independently certified before free recovery.',owner=read(R/'PINS1086.json')['owner_rule'],selection='FirstexactlegalwitnessfromfrozenCPfeasibilitysolve;Englishorder5sequentialbinary64scoreonthatsinglecandidateisreportonly.Positiveclasstotalsanduniquenessarenotclaimed. Finnishorder4pinned; A27v3reportonly. UNKNOWN,time-limitormissingwitnessandanynonemptynullfail.SATfinishesexactfeasibilitybutdoesnotcountallpositiveclasses.',sealing='Push input hashes before solving, then all cohort outputs and selected witness hashes before separate grading process opens answers. Sameexecutorproceduralseparation; not independenthumanorOSblindness.',eye='Freshpilot>=3/4thenfreshgate>=3/4; foursealedEyeparentnulls before exactlyoneparentcensus; same120scapbelow30min. Publicfactsalreadyexposed, no copy equality or language threshold in legality.'))
 checkpoint('freeze fresh recovery source solver selector nulls and owner rule')

def score_set(obj,ct,label):
 if obj['status']not in ['COMPLETE','SAT']or not obj['witnesses']:return None,None
 table=ROOT/read(OLD/'SELECTOR1076.json')['table']['path'];lengths=list(map(len,ct));lines=[str(len(ct))+'\n'+' '.join(map(str,lengths))]
 for w in obj['witnesses']:lines.append(''.join(chr(97+a)for row in w['text']for a in row)+' '+''.join(chr(97+row[0])for row in w['text']))
 scores=list(map(float,subprocess.check_output([str(G/'score'),str(table),'27','5'],input='\n'.join(lines)+'\n',text=True).splitlines()));assert len(scores)==len(obj['witnesses']);ranked=sorted(zip(obj['witnesses'],scores),key=lambda z:(-z[1],z[0]['text'],z[0]['naming'],z[0]['classmap']));return ranked[0]

def prepare(name,phase):
 clock('stage3_prepare_before',recipe=name,phase=phase);f=read(R/'RECOVERY_FREEZE1086.json');assert name in f['recipes'];idx=[m['name']for m in MENU].index(name);m=recipe(name)
 if phase=='gate':assert read(R/f'{name}_pilot_GRADE1086.json')['passed']
 books=sources(1+2*idx+(phase=='gate'),f'{name}_{phase}');cases=[]
 for i,b in enumerate(books):
  seed=f[phase+'_seed']+10000*idx+i;h=classes(m,seed);sigma=list(range(83));random.Random(seed+3000).shuffle(sigma)
  try:
   pt,prov,copies=source_join(m,seed,(ROOT/b['normalized']['path']).read_text(),h);ct=encode(m,pt,sigma,h);child,cert=make_null(m,ct,seed+1000,truth=None if m['rule']=='unknown'else pt)
   if m['rule']=='unknown':
    # A separate exact known-text H27 control is required for this nested arm.
    from pd1086_knowntext import exclude
    cert['joint_H27_parent_exclusion']=exclude(m,pt,child,f'{name}_{phase}{i}');assert cert['joint_H27_parent_exclusion']['status']=='EMPTY','H27 parent exclusion unresolved'
   ip=G/f'inputs/{name}_{phase}_plant{i}.json';ap=G/f'answers/{name}_{phase}{i}.json';np_=G/f'inputs/{name}_{phase}_null{i}.json';cp=R/f'{name}_{phase}_NULLCERT{i}_1086.json';write(ip,dict(ciphertext=ct));write(np_,dict(ciphertext=child));write(ap,dict(plaintext=pt,naming=sigma,classmap=h,source=prov,seed=seed,book=b['book']));write(cp,cert);ms,_=measures(ct,copies);checks=facts(ms);cases.append(dict(i=i,seed=seed,book=b['book'],plant=pin(ip),answer=pin(ap),null=pin(np_),certificate=pin(cp),facts=ms,fact_checks=checks,source_pass=all(checks.values())))
  except RuntimeError as e:cases.append(dict(i=i,seed=seed,book=b['book'],source_pass=False,error=str(e)))
 write(R/f'{name}_{phase}_INPUT_SEAL1086.json',dict(recipe=name,phase=phase,cases=cases,before_solving=True));checkpoint(f'{name} {phase} seal four fixed source draws and nulls')

def run(name,phase):
 clock('stage3_solve_before',recipe=name,phase=phase);inp=R/f'{name}_{phase}_INPUT_SEAL1086.json';m=recipe(name);calls=[]
 for row in read(inp)['cases']:
  if 'plant'not in row:continue
  for kind in ['plant','null']:
   ct=read(ROOT/row[kind]['path'])['ciphertext'];o,c=solve(m,ct,f'{name}_{phase}_{kind}{row["i"]}');w,score=score_set(o,ct,c['label']);sp=G/f'outputs/{c["label"]}_selection.json';write(sp,dict(selected=w,score=score));calls.append(dict(i=row['i'],kind=kind,call=c,selection=pin(sp)))
 write(R/f'{name}_{phase}_OUTPUT_SEAL1086.json',dict(calls=calls,all_outputs_and_selections_sealed_before_answers=True));checkpoint(f'{name} {phase} seal complete outputs before grading')

def grade(name,phase):
 clock('stage3_grade_before',recipe=name,phase=phase);m=recipe(name);inp=read(R/f'{name}_{phase}_INPUT_SEAL1086.json');outs=read(R/f'{name}_{phase}_OUTPUT_SEAL1086.json')['calls'];rows=[]
 for row in inp['cases']:
  if 'plant'not in row:rows.append(dict(i=row['i'],success=False,null_empty=False,source_error=row['error']));continue
  pc=next(x for x in outs if x['i']==row['i']and x['kind']=='plant');nc=next(x for x in outs if x['i']==row['i']and x['kind']=='null');o=read(ROOT/pc['call']['output']['path']);no=read(ROOT/nc['call']['output']['path']);ans=read(ROOT/row['answer']['path']);ct=read(ROOT/row['plant']['path'])['ciphertext'];w=read(ROOT/pc['selection']['path'])['selected'];truth=ans['plaintext'];correct=sum(a==b for r,s in zip(truth,w['text'])for a,b in zip(r,s))if w else 0;tr=encode(m,truth,ans['naming'],ans['classmap'])==ct;sr=bool(w)and encode(m,w['text'],w['naming'],w['classmap'])==ct;complete=o['status']=='COMPLETE';texts={tuple(map(tuple,v['text']))for v in o['witnesses']};present=tuple(map(tuple,truth))in texts;certified=bool(w)and sr and tr;res=[dict(body=b,offset=t,planted=a,selected=c)for b,(r,s)in enumerate(zip(truth,w['text']))for t,(a,c)in enumerate(zip(r,s))if a!=c]if w else[];success=certified and correct>=1007 and row['source_pass'];null_empty=no['status']=='COMPLETE'and not no['witnesses'];rows.append(dict(i=row['i'],book=row['book'],success=success,correct=correct,total=1027,classes=len(texts),status=o['status'],true_class_present=present,positive_total_classes=len(texts)if complete else None,selected_reencrypts=sr,planted_reencrypts=tr,equivalence_certified=certified,residuals=res if certified else[],null_empty=null_empty,null_status=no['status'],null_classes=len(no['witnesses']),source_pass=row['source_pass']))
 successes=sum(r['success']for r in rows);passed=successes>=3 and all(r['null_empty']for r in rows);write(R/f'{name}_{phase}_GRADE1086.json',dict(recipe=name,phase=phase,passed=passed,successes=successes,rows=rows,eye_authorized=passed and phase=='gate'));clock('stage3_cohort_checkpoint',recipe=name,phase=phase,successes=successes,passed=passed);checkpoint(f'{name} {phase} owner recoveries {successes} of4')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:globals()[sys.argv[1]](*sys.argv[2:])
