"""Frozen synthetic puzzle cohorts, two-worker execution, seal then grade."""
from tc1245_model import *
def snapshot(name,options=None,description='',base=None):
 clock('freeze_'+name);folder=G/'frozen'/name;folder.mkdir(parents=True,exist_ok=True);files=[]
 for fn in ('tc1245_common.py','tc1245_model.py','tc1245_sat.py','tc1245_fold.py'):
  target=folder/fn;assert not target.exists();source=G/'frozen'/base/fn if base else ROOT/'scripts'/fn
  if not source.exists() and base and fn=='tc1245_fold.py':continue
  shutil.copyfile(source,target);files.append(pin(target))
 d=dict(utc=utc(),name=name,code=files,options=options or {},description=description,cap_seconds=600,budget_includes='Spawn, imports, JSON parse, model construction, solver search, candidate replay. No candidate after600s accepted.',source=pin(R/'SOURCES1245.json'),skeleton=pin(R/'DISCOVERY_ROOT1245.json'),owner='>=98% and all residuals certified by legal key exact re-encryption of identical full ciphertext.',strict='Exact named plaintext; equivalent keys count.',selection='First complete independently verified legal key; no language or answer routing.',null='Two paired24-swap isomorph/first49/histogram/no-double preserving controls. Conservatively, any legal null key fails the null criterion; zero outputs means zero readable outputs. No population false-positive claim.',blinding='Procedural input/answer directories in one executor, not OS-enforced isolation; all outputs sealed before any answer file is opened for grading.',max_workers=2)
 dump('FREEZE_'+name+'1245',d);return d
def prepare(name,kind='S3',rung='K',pilot=False,seed_base=None,engine='matrix',options=None,role='development',gate=False):
 clock('prepare_'+name);freeze=read(R/('FREEZE_'+name+'1245.json'));assert subprocess.check_output(['git','show','HEAD:'+str((R/('FREEZE_'+name+'1245.json')).relative_to(ROOT))])==(R/('FREEZE_'+name+'1245.json')).read_bytes(),'FREEZE_MUST_BE_COMMITTED_AND_PUSHED_BEFORE_PLANT'
 base=seed_base or 1245001000000;langs=('EN','FI') if pilot else ('EN','EN','FI','FI');cases=[];plants=[]
 for i,lang in enumerate(langs):
  seed=base+i;p,a=plant(lang,seed,role=role,kind=kind);p['crib']=crib(a['plaintext'],rung,kind)
  if rung=='K':p['fixed_q']=a['q']
  p.update(freeze['options']);p.update(options or {});p['engine']=engine;p['cap']=600;tag=name+'_plant'+str(i);ip=G/'inputs'/(tag+'.json');ap=G/'answers'/(tag+'.json');assert not ip.exists() and not ap.exists();write(ip,p);write(ap,a);cases.append(dict(tag=tag,type='plant',rung=rung,skeleton=kind,seed=seed,input=pin(ip),answer=pin(ap)));plants.append((p,a))
 if not pilot:
  for j,idx in enumerate((0,1,2,3) if gate else (0,2)):
   p,a=plants[idx];np,cert=matched_null(p,base+500+j,kind);tag=name+'_null'+str(j);ip=G/'inputs'/(tag+'.json');write(ip,np);dump('NULL_CERT_'+tag+'1245',cert);cases.append(dict(tag=tag,type='null',rung=rung,skeleton=kind,input=pin(ip),null_certificate=pin(R/('NULL_CERT_'+tag+'1245.json'))))
 dump('INPUTS_'+name+'1245',dict(utc=utc(),name=name,pilot=pilot,engine=engine,role=role,gate=gate,cases=cases,solver=freeze['code'],options=freeze['options']));return cases
def run(name):
 clock('run_'+name);cohort=read(R/('INPUTS_'+name+'1245.json'));fr=read(R/('FREEZE_'+name+'1245.json'));solver=G/'frozen'/name/'tc1245_sat.py';rows=[]
 for f in fr['code']:assert pin(ROOT/f['path'])==f
 for start in range(0,len(cohort['cases']),2):
  clock('wave_'+name+'_'+str(start));jobs=[]
  if (dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=630))>=DEADLINE-dt.timedelta(minutes=25):
   for case in cohort['cases'][start:]:
    op=G/'outputs'/(case['tag']+'.json');assert not op.exists();out=dict(utc=utc(),status='UNRUN',reason='FULL_600S_CASE_CANNOT_FIT_RESEARCH_RESERVE',complete=False,keys=[],seconds=0,progress=dict(rounds=0,seconds=0));write(op,out);row=dict(tag=case['tag'],type=case['type'],status='UNRUN',reason=out['reason'],keys=0,seconds=0,output=pin(op),progress=out['progress']);rows.append(row);dump('CALL_'+case['tag'],row)
   break
  for case in cohort['cases'][start:start+2]:
   ip=ROOT/case['input']['path'];assert pin(ip)==case['input'];op=G/'outputs'/(case['tag']+'.json');assert not op.exists();log=G/'outputs'/(case['tag']+'.log');fd=log.open('w');env=os.environ.copy();env['TC1245_ROOT']=str(ROOT);tick=time.monotonic();env['TC1245_CASE_STARTED_MONO']=str(tick);child=subprocess.Popen([PY,'-B',str(solver),str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env);event('CHILDREN1245',dict(tag=case['tag'],event='launch',pid=child.pid,cap=600));jobs.append((case,child,tick,fd,op,log))
  write(G/'active_children.json',[dict(tag=c['tag'],pid=p.pid) for c,p,t,fd,op,log in jobs])
  for case,child,tick,fd,op,log in jobs:
   killed=False
   try:
    while True:
     left=600-(time.monotonic()-tick)
     if left<=0:raise subprocess.TimeoutExpired(child.args,600)
     try:rc=child.wait(timeout=min(30,left));break
     except subprocess.TimeoutExpired:
      if left<=30:raise
      health=[]
      for c,ch,st,fh,oo,ll in jobs:
       pp=Path(str(oo)+'.progress.json')
       if pp.exists():
        d=read(pp);health.append(dict(tag=c['tag'],elapsed=round(time.monotonic()-st,1),rounds=d.get('rounds'),words=d.get('word_equations'),rows=d.get('function_rows'),rss=d.get('peak_rss_bytes')))
      print('HEALTH',json.dumps(health),flush=True)
   except subprocess.TimeoutExpired:
    child.terminate();rc=child.wait(timeout=10);killed=True
    # The wrapper may only discard late output; it never promotes an unsealed
    # key or projects a partial search state into text.
    if op.exists():shutil.move(op,G/'outputs'/(case['tag']+'.late_uncredited.json'))
    prog=Path(str(op)+'.progress.json');write(op,dict(status='CAPPED',reason='OWN_600S_WALL_LIMIT',complete=False,keys=[],seconds=time.monotonic()-tick,progress=read(prog) if prog.exists() else {}))
   finally:fd.close()
   event('CHILDREN1245',dict(tag=case['tag'],event='reap',pid=child.pid,returncode=rc,wall_killed=killed));assert (rc==0 or killed) and op.exists(),(case['tag'],rc,log.read_text()[-4000:]);out=read(op);row=dict(tag=case['tag'],type=case['type'],status=out['status'],reason=out['reason'],keys=len(out['keys']),seconds=out['seconds'],output=pin(op),progress=out['progress']);rows.append(row);dump('CALL_'+case['tag'],row);print(case['tag'],out['status'],round(out['seconds'],3),'rounds',out['progress'].get('rounds'),flush=True)
  write(G/'active_children.json',[]);dump('PROGRESS_'+name+'1245',dict(utc=utc(),rows=rows))
 # No answer read until every case's selected output is immutable by hash.
 seal=dict(utc=utc(),name=name,outputs=[r['output'] for r in rows],rows=rows,all_outputs_sealed_before_answer_reveal=True);dump('SEAL_'+name+'1245',seal);return rows
def grade(name):
 clock('grade_'+name);cohort=read(R/('INPUTS_'+name+'1245.json'));seal=read(R/('SEAL_'+name+'1245.json'));rows=[]
 assert len(cohort['cases'])==len(seal['rows'])
 for case,row in zip(cohort['cases'],seal['rows']):
  assert pin(ROOT/row['output']['path'])==row['output'];out=read(ROOT/row['output']['path']);p=read(ROOT/case['input']['path']);record=dict(tag=case['tag'],type=case['type'],status=out['status'],keys=len(out['keys']),owner=False,strict=False,exact=False,returned_readable_text=False)
  for k in out['keys']:verify(p,k)
  if out['status']=='UNRUN':record['unrun']=True;record['answer_not_opened']=True
  elif case['type']=='plant':
   assert pin(ROOT/case['answer']['path'])==case['answer'];a=read(ROOT/case['answer']['path'])
   if out['keys']:
    k=out['keys'][0];count=sum(x==y for row,z in zip(k['plaintext'],a['plaintext']) for x,y in zip(row,z));record.update(correct=count,total=1027,accuracy=count/1027,owner=count>=math.ceil(.98*1027),strict=count==1027,exact=count==1027,residual_equivalence_certified=True,certificate='Both legal keys re-encrypt their own plaintext to exactly the same nine-body ciphertext. Every residual is therefore in the stated ciphertext-equivalence class.')
  else:record['returned_readable_text']=bool(out['keys']);record['null_conservative_key_failure']=bool(out['keys'])
  rows.append(record)
 plants=[r for r in rows if r['type']=='plant'];nulls=[r for r in rows if r['type']=='null'];owner=sum(r['owner'] for r in plants);strict=sum(r['strict'] for r in plants);badnull=sum(r['returned_readable_text'] for r in nulls);unrun=sum(r.get('unrun',False) for r in rows);powered=len(plants)==4 and len(nulls)==(4 if cohort.get('gate') else 2) and owner>=3 and badnull==0 and not any(r.get('unrun') for r in nulls);d=dict(utc=utc(),name=name,pilot=cohort['pilot'],rung=cohort['cases'][0]['rung'],skeleton=cohort['cases'][0]['skeleton'],gate=cohort.get('gate',False),plants=len(plants),nulls=len(nulls),owner=owner,strict=strict,null_readable=badnull,unrun=unrun,POWERED=powered,rows=rows);dump('GRADE_'+name+'1245',d);print(json.dumps({k:v for k,v in d.items() if k!='rows'}),flush=True);return d
def pilot_freeze():
 clock('stage3_pilot_freeze');assert read(R/'CONTROLS1245.json')['status']=='PASS'
 for kind in ('S3','DISCOVERY'):
  name='pilot_'+kind;snapshot(name,description='Initial MATRIX_WORD_SAT K pilot, one freshEN andFI plant. Neither solving stops the ladder here. Both repaired source hypotheses get independent cohorts.')
 dump('STAGE3_PROTOCOL1245',dict(utc=utc(),pilot_names=['pilot_S3','pilot_DISCOVERY'],pilot_seeds=[1245001000000,1245001000001,1245001001000,1245001001001],per_case_seconds=600,rungs=['K','T','L100','L49','OT12'],earliest_stop='NeitherKpilot succeeds on a skeleton: lower rungs not run there, Stage5 targetsK.',both_skeletons_live='Original1231released16windows; discovery25windows with exact four-cell chart-relaxation repair. Neither is assumed actual plaintext.',gate_eligible_rungs=['L49','OT12','R'],null_rule='Conservative: any valid null key fails, hence no readability false-negative used for power.',source_qualification='Fresh exact Wikisource IDs/titles, but their PG collection aliases appear in an earlier entire-catalog reservation; no independent-author or disjoint-collection claim. The requested exact-token reservation convention is used; no additional permission condition is introduced.'))
 checkpoint('Stage3 freeze known-text pilots')
def pilots():
 clock('stage3_pilots_begin')
 for i,kind in enumerate(('S3','DISCOVERY')):
  name='pilot_'+kind;prepare(name,kind,'K',True,1245001000000+i*1000);run(name)
 # Seal both skeleton outputs before either pilot's answer file is opened.
 dump('PILOT_COMBINED_SEAL1245',dict(utc=utc(),seals=[pin(R/('SEAL_pilot_'+kind+'1245.json')) for kind in ('S3','DISCOVERY')]))
 grades=[grade('pilot_'+kind) for kind in ('S3','DISCOVERY')];dump('PILOTS1245',dict(utc=utc(),grades=grades,stop_ladder=all(g['owner']==0 for g in grades)));checkpoint('Stage3 sealed K pilots')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
