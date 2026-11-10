"""Frozen bilingual puzzle ladder; explicit input/answer separation and sealed grading."""
from tw1249_common import *
import unicodedata,functools
import tc1245_common as oldc
import tc1245_model as model
# Only new bookkeeping locations change. The historical puzzle law is unchanged.
oldc.G=G
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),PYTHONPYCACHEPREFIX=str(G/'cache'),XDG_CACHE_HOME=str(G/'cache'))
@functools.lru_cache(None)
def corpus(lang,role):
 out=[]
 for b in read(R/'SOURCES1249.json')['books']:
  if b['language']!=lang:continue
  assert pin(ROOT/b['body']['path'])==b['body'];ps=[]
  for para in re.split(r'\n\s*\n',(ROOT/b['body']['path']).read_text()):
   s=unicodedata.normalize('NFKD',para.lower()).encode('ascii','ignore').decode();s=re.sub('[^a-z]+',' ',s).strip()
   if len(s)>=140:ps.append(s)
  assert ps;out.append((b['book'],ps))
 assert len(out)==2;return out
model.corpus=corpus
def prepare(engine,k,phase):
 clock('prepare_'+engine+'_'+str(k)+'_'+phase);name=f'{engine}_k{k}_{phase}';cap=300 if phase=='pilot' else 600;offset=0 if engine=='old' else 1000000;base=1249001000000+offset+k*1000+(0 if phase=='pilot' else 100);cases=[];plants=[]
 order=read(R/'PROTOCOL1249.json')['unknown_order'];hidden=set(order[:k]);fr=read(R/('FREEZE_'+engine+'1249.json'))
 for i,lang in enumerate(('EN','FI') if phase=='pilot' else ('EN','EN','FI','FI')):
  seed=base+i;p,a=model.plant(lang,seed,kind='S3');p.update(crib=a['plaintext'],fixed_q=a['q'],fixed_actions={str(j):row for j,row in enumerate(a['T']) if j not in hidden},cap=cap,fold_words=True,engine='matrix');tag=name+'_plant'+str(i);ip=G/'inputs'/(tag+'.json');ap=G/'answers'/(tag+'.json');assert not ip.exists();write(ip,p);write(ap,a);cases.append(dict(tag=tag,type='plant',language=lang,seed=seed,input=pin(ip),answer=pin(ap)));plants.append(p)
 if phase=='full':
  for j,idx in enumerate((0,2)):
   p,cert=model.matched_null(plants[idx],base+500+j);tag=name+'_null'+str(j);ip=G/'inputs'/(tag+'.json');write(ip,p);dump('NULL_'+tag,cert);cases.append(dict(tag=tag,type='null',input=pin(ip),certificate=pin(R/('NULL_'+tag+'.json'))))
 dump('INPUTS_'+name,dict(utc=utc(),name=name,engine=engine,k=k,phase=phase,cap=cap,cases=cases,freeze=pin(R/('FREEZE_'+engine+'1249.json'))));return name
def run_case(case,engine,cap):
 ip=ROOT/case['input']['path'];assert pin(ip)==case['input'];op=G/'outputs'/(case['tag']+'.json');assert not op.exists();log=op.with_suffix('.log');fd=log.open('w');env=os.environ.copy();tick=time.monotonic();env['TC1245_CASE_STARTED_MONO']=str(tick);env['TC1245_ROOT']=str(ROOT)
 child=subprocess.Popen([PY,'-B','scripts/tw1249_worker.py',engine,str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env);event('CHILDREN1249',dict(event='launch',tag=case['tag'],pid=child.pid,cap=cap));return (case,child,tick,fd,op,log)
def run(name):
 cohort=read(R/('INPUTS_'+name+'.json'));engine=cohort['engine'];cap=cohort['cap'];rows=[]
 for st in range(0,len(cohort['cases']),2):
  clock('run_'+name+'_'+str(st));assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+900,'RESEARCH_RESERVE_15_MINUTES'
  jobs=[run_case(c,engine,cap) for c in cohort['cases'][st:st+2]];write(G/'active_children.json',[dict(pid=j[1].pid,tag=j[0]['tag']) for j in jobs])
  for case,child,tick,fd,op,log in jobs:
   killed=False
   try:
    while True:
     left=cap-(time.monotonic()-tick)
     if left<=0:raise subprocess.TimeoutExpired(child.args,cap)
     try:rc=child.wait(timeout=min(30,left));break
     except subprocess.TimeoutExpired:
      if left<=30:raise
      print('RUNNING',case['tag'],round(time.monotonic()-tick,1),flush=True)
   except subprocess.TimeoutExpired:
    child.terminate()
    try:rc=child.wait(timeout=5)
    except subprocess.TimeoutExpired:child.kill();rc=child.wait(timeout=5)
    killed=True
    if op.exists():shutil.move(op,op.with_suffix('.late_uncredited.json'))
    prog=Path(str(op)+'.progress.json');write(op,dict(status='CAPPED',reason='OWN_CASE_LIMIT',keys=[],complete=False,seconds=time.monotonic()-tick,progress=read(prog) if prog.exists() else {}))
   finally:fd.close()
   event('CHILDREN1249',dict(event='reap',tag=case['tag'],pid=child.pid,returncode=rc,killed=killed,wall=time.monotonic()-tick));assert (rc==0 or killed) and op.exists(),(case['tag'],rc,log.read_text()[-4000:]);out=read(op);rows.append(dict(tag=case['tag'],type=case['type'],status=out['status'],seconds=out['seconds'],keys=len(out['keys']),output=pin(op),progress=out.get('progress',{})));print(case['tag'],out['status'],round(out['seconds'],3),flush=True)
  write(G/'active_children.json',[])
 dump('SEAL_'+name,dict(utc=utc(),outputs_sealed_before_answer_reveal=True,rows=rows));return rows
def grade(name):
 clock('grade_'+name);c=read(R/('INPUTS_'+name+'.json'));s=read(R/('SEAL_'+name+'.json'));rows=[]
 for case,r in zip(c['cases'],s['rows']):
  assert pin(ROOT/r['output']['path'])==r['output'];out=read(ROOT/r['output']['path']);p=read(ROOT/case['input']['path']);good=[]
  for key in out['keys']:model.verify(p,key);good.append(key)
  x=dict(tag=case['tag'],type=case['type'],status=out['status'],seconds=out['seconds'],owner=False,strict=False,readable=False)
  if case['type']=='plant':
   a=read(ROOT/case['answer']['path']);assert pin(ROOT/case['answer']['path'])==case['answer']
   if good:
    key=good[0];correct=sum(x==y for rr,z in zip(key['plaintext'],a['plaintext']) for x,y in zip(rr,z));x.update(owner=correct>=math.ceil(.98*1027),strict=correct==1027,correct=correct,total=1027,certified_equivalence=True,exact_legal_reencryption=True,hidden_moves_equal=sum(key['T'][j]==a['T'][j] for j in read(R/'PROTOCOL1249.json')['unknown_order'][:c['k']]))
  else:x['readable']=bool(good)
  rows.append(x)
 plants=[x for x in rows if x['type']=='plant'];nulls=[x for x in rows if x['type']=='null'];score=sum(x['owner'] for x in plants);bad=sum(x['readable'] for x in nulls);d=dict(utc=utc(),name=name,k=c['k'],engine=c['engine'],phase=c['phase'],owner=score,strict=sum(x['strict'] for x in plants),plants=len(plants),nulls=len(nulls),null_readable=bad,pilot_pass=len(plants)==2 and score==2,POWERED=len(plants)==4 and score>=3 and len(nulls)==2 and bad==0,rows=rows);dump('GRADE_'+name,d);print('GRADE',name,score,'/',len(plants),'null',bad,'/',len(nulls),flush=True);return d
def trial(engine,k,phase):
 name=f'{engine}_k{k}_{phase}'
 if (R/('GRADE_'+name+'.json')).exists():return read(R/('GRADE_'+name+'.json'))
 if not (R/('INPUTS_'+name+'.json')).exists():prepare(engine,k,phase)
 if not (R/('SEAL_'+name+'.json')).exists():run(name)
 return grade(name)
def ladder(engine):
 clock('stage_'+engine+'_begin');seen={};k=4
 while True:
  d=trial(engine,k,'pilot');seen[k]=d
  if d['pilot_pass']:
   if k==16:break
   k*=2
  else:
   if k==1 or any(v['pilot_pass'] for v in seen.values()):break
   k//=2
 passing=[k for k,v in seen.items() if v['pilot_pass']];full=[]
 if passing:
  top=max(passing)
  # Record pilots below the frontier too, using the same nested rule.
  for kk in (1,2,4,8,16):
   if kk<=top and kk not in seen:seen[kk]=trial(engine,kk,'pilot')
  full.append(trial(engine,top,'full'))
  if top<16:
   up=top*2
   if up not in seen:seen[up]=trial(engine,up,'pilot')
   full.append(trial(engine,up,'full'))
 powered=[x['k'] for x in full if x['POWERED']];d=dict(utc=utc(),engine=engine,kstar=max(powered) if powered else 0,kstar_scope='Largest powered full4+2cohort among tested levels;0means none established, not zero-move failure.',pilot_grades={str(k):v['owner'] for k,v in seen.items()},full=[dict(k=x['k'],owner=x['owner'],plants=x['plants'],null_readable=x['null_readable'],nulls=x['nulls'],POWERED=x['POWERED']) for x in full]);dump('LADDER_'+engine+'1249',d);checkpoint('Stage '+engine+' ladder checkpoint');return d
def freeze_old():
 dump('FREEZE_old1249',dict(utc=utc(),protocol=pin(R/'PROTOCOL1249.json'),solver=[pin(G/'frozen'/f) for f in ('tc1245_common.py','tc1245_model.py','tc1245_sat.py','tc1245_fold.py')],options=dict(engine='matrix',fold_words=True),pilot_cap=300,cohort_cap=600,worker_adapter=pin(ROOT/'scripts/tw1249_worker.py'),campaign=pin(Path(__file__))))
 checkpoint('Freeze1245 ladder before plants')
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze_old()
 else:ladder(sys.argv[1])
