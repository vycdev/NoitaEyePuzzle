"""Serial, checkpointed step976 synthetic puzzle censuses. Never opens Eye data."""
import hashlib,itertools,json,os,pathlib,random,resource,subprocess,sys,time,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
os.chdir(ROOT)
OUT=ROOT/'results/fn_redteam_976_20261103'; GEN=OUT/'generated'; GEN.mkdir(parents=True,exist_ok=True)
for sub in ['tmp','cache']:(GEN/sub).mkdir(exist_ok=True)
os.environ.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),CLANG_MODULE_CACHE_PATH=str(GEN/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
for variable in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[variable]='1'
OLD=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/free_naming_crib_972_20261103'); DATA=OLD/'generated'
RULES=['T1','H2','H3','B3','L1','B2']; LENS=[24,24,24,5,9,5,20,20,20]
START='2026-11-03T15:49:11+00:00'; START_EPOCH=datetime.datetime.fromisoformat(START).timestamp()
from engrt949_model import order

def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def save(p,o):pathlib.Path(p).write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
def log(p,o):
 with open(p,'a')as f:f.write(json.dumps(o,sort_keys=True)+'\n')
def boundary(stage):
 now=datetime.datetime.now(datetime.timezone.utc).isoformat();status=subprocess.run(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],capture_output=True,text=True).stdout.strip()
 row={'stage':stage,'utc':now,'awake_seconds':time.time()-START_EPOCH,'longjob':status};log(OUT/'CLOCK.jsonl',row);print(json.dumps(row),flush=True)
 return row

def init():
 files=[OLD/x for x in ['ENGINE_SPEC.md','CELL_TABLE.json','PILOT_FREEZE.json','REQUEST_DRAFT_972.json','LADDER_CONTROLS.json','LADDER_CONTROL_FREEZE.json']]
 files += list(OLD.glob('PILOT_*.json'))
 files += [ROOT/'scripts/engrt949_model.py',ROOT/'scripts/engrt949_enum.cpp',ROOT/'notes/ENGINE_REDTEAM_20261102.md']
 for d in ['inputs','answers','outputs','controls']:files+=list((DATA/d).glob('*.json'))
 files +=[DATA/'MENU.json',DATA/'GROUPS.json']
 save(OUT/'PINS.json',{'start_utc':START,'files':{str(p):{'sha256':sha(p),'bytes':p.stat().st_size}for p in sorted(set(files))},'forbidden_engine_sources_read':False})
 save(OUT/'RUN_FREEZE.json',{'start_utc':START,'seed_range':'976xxxxxx','workers':1,'machine_cap_seconds':10800,'awake_cap_seconds':12600,'no_new_census_after_seconds':9900,'stage2_caps':[60,600,1800],'stage2_wrong_per_plant':2,'engine':'complete word enumeration then joint MRV label initial-site frontier search','canonical_aliases':{'H2':[12]*6,'H3':[3]*3+[4]*3,'B3':[13]*6,'L1':[16]*6},'inputs':'972 synthetic plants only; independent reduced controls seeds976000000+case','eye_access':'forbidden until Stage4 pushed freeze'})
 boundary('0 pins complete')

def domains(A,R):
 n=([A]*6 if R in ['T1','B2']else [12]*6 if R=='H2'else [3]*3+[4]*3 if R=='H3'else [13]*6 if R=='B3'else [16]*6)
 return [list(range(v))for v in n]

def physical(N,A,R,w,q,packet,decode=False):
 read=[N*a//A for a in range(A)];bank={p:a for a,p in enumerate(read)}
 supports=[read[:14],[p for p in range(N)if p not in bank][:13]];maps=[]
 for a in range(A):
  perm=list(range(N))
  for s in supports:
   if len(s)<2:continue
   x=order(R,len(s),a,w)
   for j in range(0,min(6,len(s))-1,2):i,k=s[x[j]],s[x[j+1]];perm[i],perm[k]=perm[k],perm[i]
  maps.append([(p+1)%N for p in perm])
 initial=[-1]*N
 for l,p in enumerate(q):initial[p]=l
 result=[]
 for body in packet:
  d=initial[:];text=[];out=[]
  for t,v in enumerate(body):
   z=sum(a+1 for a in text[-3:])
   if decode:
    p=d.index(v)
    if p not in bank:return None
    a=(bank[p]-z)%A;out.append(a)
   else:a=v;out.append(d[read[(a+z)%A]])
   pull=[(p+1)%N for p in range(N)]if t<3 else maps[text[t-3]]
   d=[d[p]for p in pull];text.append(a)
  result.append(out)
 return result

def call(name,ct,crib,A,R,cap=60,N=83,dom=None,fixed=None,mode=0,mutant=0,limit=10000000):
 elapsed_from_start=time.time()-START_EPOCH
 if elapsed_from_start>=9900:raise RuntimeError('TIME_LIMIT: no new census after165 awake minutes')
 if elapsed_from_start+cap+120>10800:raise RuntimeError('MACHINE_LIMIT: conservatively charging all prior awake time plus this cap and120s reserve would exceed180 machine minutes')
 if dom is None:dom=domains(A,R)
 if fixed is None:fixed=[-1]*N
 args=[N,A,RULES.index(R),len(ct),cap,limit,mode,mutant]
 for d in dom:args += [len(d)]+d
 args+=fixed
 for b,c in zip(ct,crib):args +=[len(b),len(c)]+b+c
 inp=GEN/(name+'.in');out=GEN/(name+'.jsonl');inp.write_text(' '.join(map(str,args))+'\n')
 t=time.monotonic();cpu0=resource.getrusage(resource.RUSAGE_CHILDREN);rc=0
 with open(inp)as fi,open(out,'w')as fo:
  p=subprocess.run([str(GEN/'engine')],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=cap+25);rc=p.returncode
 elapsed=time.monotonic()-t;cpu1=resource.getrusage(resource.RUSAGE_CHILDREN)
 log(OUT/'MACHINE.jsonl',{'name':name,'wall_seconds':elapsed,'cpu_seconds':cpu1.ru_utime+cpu1.ru_stime-cpu0.ru_utime-cpu0.ru_stime,'rc':rc})
 if rc:raise RuntimeError(name+': '+p.stderr)
 rows=[json.loads(s)for s in out.read_text().splitlines()];summary=rows[-1];hits=rows[:-1]
 if not summary.get('summary'):raise RuntimeError('Missing native summary')
 for h in hits:
  if physical(N,A,R,h['w'],h['q'],h['text'])!=ct:raise RuntimeError('FAILED_CONTROL external replay '+name)
 summary.update({'name':name,'output_sha256':sha(out),'input_sha256':sha(inp),'wall_seconds':elapsed,'external_reencrypt':len(hits),'cap':cap,'A':A,'rule':R,'engine_sha256':sha(ROOT/'scripts/fnrt976_engine.cpp')})
 if 'covered_words'in summary and summary['exhaustive']:assert summary['covered_words']==summary['totalwords'],('coverage accounting',name)
 log(OUT/'CALLS.jsonl',summary)
 print(name,summary['status'],summary['hits'],round(elapsed,3),'words',summary['words'],'nodes',summary['nodes'],flush=True)
 return summary,hits

def keyset(hits):return {(tuple(h['w']),tuple(h['q']),tuple(map(tuple,h['text'])))for h in hits}
def brute(N,A,R,ct,crib,dom,fixed):
 labels=[l for l in range(N)if fixed[l]<0];sites=sorted(set(range(N))-set(fixed));answer=set()
 for w in itertools.product(*dom):
  for ss in itertools.permutations(sites):
   q=fixed[:]
   for l,p in zip(labels,ss):q[l]=p
   text=physical(N,A,R,w,q,ct,True)
   if text is not None and all(x[:len(c)]==c for x,c in zip(text,crib)):answer.add((tuple(w),tuple(q),tuple(map(tuple,text))))
 return answer

def controls():
 boundary('1 independent controls begin');receipts=[]
 for i in range(36):
  rng=random.Random(976000000+i);N=7;A=3+i%2;R=RULES[(i//2)%6];dom=[list(range(2))for _ in range(6)];q=list(range(N));rng.shuffle(q);w=[rng.randrange(2)for _ in range(6)]
  text=[[rng.randrange(A)for _ in range(9+b)]for b in range(3)];ct=physical(N,A,R,w,q,text);crib=[x[:2+i%5]for x in text]
  fixed=q[:]
  for l in rng.sample(range(N),4):fixed[l]=-1
  truth=brute(N,A,R,ct,crib,dom,fixed);s,h=call('small'+str(i),ct,crib,A,R,30,N,dom,fixed,1)
  assert s['exhaustive']and keyset(h)==truth,('DISAGREES reduced',i,len(truth),len(h))
  receipts.append({'case':i,'N':N,'A':A,'rule':R,'keys':len(truth),'set_sha256':hashlib.sha256(repr(sorted(truth)).encode()).hexdigest()})
 # Both full-size alphabets with reduced free naming and action-word domains.
 for i in range(36):
  rng=random.Random(976001000+i);N=33;A=27+i%2;R=RULES[(i//2)%6];dom=[[0,1]for _ in range(6)];q=list(range(N));rng.shuffle(q);w=[rng.randrange(2)for _ in range(6)]
  text=[[rng.randrange(A)for _ in range(12)]for _ in range(3)];ct=physical(N,A,R,w,q,text);crib=[x[:5]for x in text];fixed=q[:]
  for l in rng.sample(range(N),3):fixed[l]=-1
  truth=brute(N,A,R,ct,crib,dom,fixed);s,h=call('fullalpha'+str(i),ct,crib,A,R,30,N,dom,fixed,1);assert s['exhaustive']and keyset(h)==truth
  receipts.append({'case':'fullalpha'+str(i),'N':N,'A':A,'rule':R,'keys':len(truth)})
 # Satisfiable fixed-key fixtures; compare independently, including exact leaves.
 faults=[]
 rng=random.Random(976002000);N=83;A=27;R='H3';q=list(range(N));rng.shuffle(q);w=[1,2,0,3,1,2];text=[[rng.randrange(A)for _ in range(20)]for _ in range(3)];ct=physical(N,A,R,w,q,text)
 s,h=call('fault_baseline',ct,text,A,R,10,N,[[v]for v in w],q);assert len(h)==1
 for m in [1,2,3]:
  try:
   s,h=call('fault'+str(m),ct,text,A,R,10,N,[[v]for v in w],q,mutant=m)
   caught=keyset(h)!=keyset([{'w':w,'q':q,'text':text}])
  except RuntimeError as e:caught='FAILED_CONTROL'in str(e);s={'external_replay_caught':str(e)}
  faults.append({'fault':['','naming inverse','action direction','body reset'][m],'caught':caught,'summary':s})
  assert caught,('FAILED_CONTROL uncaught mutant',m)
 save(OUT/'CONTROLS.json',{'reduced':receipts,'faults':faults,'status':'PASS'});boundary('1 independent controls checkpoint')

def plant(name):
 p=json.load(open(DATA/'inputs'/f'{name}.json'));a=json.load(open(DATA/'answers'/f'{name}.json'));return p,a

def known(text,mul):return [b[:min(len(b),int(l*mul))]for b,l in zip(text,LENS)]
def wrong(name,index,mul=1):
 R,a,i=name.split('_');A=int(a[1:]);p=json.load(open(OLD/f'PILOT_{R}_A{A}.json'))['plants'][int(i)];entry=p['wrong'][index]['menu_entry'];m=json.load(open(DATA/'MENU.json'))['alphabets'][str(A)];record=next(x for x in m if x['id']==entry);alphabet='abcdefghijklmnopqrstuvwxyz'+('äöå'if A==30 else '')+' '
 prefixes=[[]if s is None else[alphabet.index(c)for c in s]for s in record['prefixes']]
 if mul!=1:
  _,ans=plant(name);base=known(ans['source']['plaintext'],mul)
  for b,prefix in zip(base,prefixes):b[:min(len(b),len(prefix))]=prefix[:len(b)]
  return base
 return prefixes

def replay():
 boundary('1 replay exhaustive 972 2x begin');rows=[]
 table=json.load(open(OLD/'CELL_TABLE.json'))['rows']
 for cell in table:
  R,A=cell['rule'],cell['A']
  for i,st in enumerate(cell['rungs']['2x']['statuses']):
   if st!='LEGAL':continue
   name=f'{R}_A{A}_{i}';p,a=plant(name);ct=p['ciphertext'];crib=known(a['source']['plaintext'],2)
   old=json.load(open(DATA/'outputs'/f'{name}_2x.json'))
   s,h=call(name+'_replay2x',ct,crib,A,R,180)
   expect=[{'w':x['word'],'q':x['q'],'text':x['plaintext']}for x in old['hits']]
   result='REPLICATES'if s['exhaustive']and keyset(h)==keyset(expect)else 'INCOMPLETE'if not s['exhaustive']else 'DISAGREES'
   rows.append({'name':name,'kind':'truth','result':result,'summary':s,'expected_keys':len(expect),'set_equal':keyset(h)==keyset(expect)})
   save(OUT/'REPLAY.json',{'rows':rows})
   if result=='DISAGREES':raise RuntimeError('DISAGREES '+name)
   # All originally empty wrong-crib and structural companions, at their
   # declared longer rung. Also replay all 20 original 1x wrong cribs.
   for j in range(20):
    for mul,suffix in [(1,f'decoy{j}'),(2,f'2x_longwrong{j}')]:
     f=DATA/'outputs'/f'{name}_{suffix}.json'
     if not f.exists():continue
     orig=json.load(open(f))
     if not(orig['exhaustive']and not orig['hits']):continue
     ss,hh=call(name+'_replay_'+suffix,ct,wrong(name,j,mul),A,R,10)
     rows.append({'name':name,'kind':suffix,'result':'REPLICATES'if ss['exhaustive']and not hh else 'DISAGREES'if hh else 'INCOMPLETE','summary':ss})
     if hh:raise RuntimeError('DISAGREES empty '+name+suffix)
   for j in range(2):
    for mul in [1,2]:
     f=DATA/'outputs'/f'{name}_{"2x_longnull"if mul==2 else "null"}{j}.json'
     if not f.exists():continue
     orig=json.load(open(f))
     if not(orig['exhaustive']and not orig['hits']):continue
     nc=json.load(open(DATA/'inputs'/f'{name}_null{j}.json'))['ciphertext']
     ss,hh=call(name+f'_replay_null{j}_{mul}',nc,known(a['source']['plaintext'],mul),A,R,20)
     rows.append({'name':name,'kind':f'null{j}_{mul}','result':'REPLICATES'if ss['exhaustive']and not hh else 'DISAGREES'if hh else 'INCOMPLETE','summary':ss})
     if hh:raise RuntimeError('DISAGREES empty null '+name)
   save(OUT/'REPLAY.json',{'rows':rows})
 boundary('1 replay checkpoint')

def power():
 boundary('2 power check begin');rows=[]
 for R in RULES:
  for A in [27,30]:
   for i in range(2):
    name=f'{R}_A{A}_{i}';p,a=plant(name);s,h=call(name+'_power',p['ciphertext'],known(a['source']['plaintext'],1),A,R,10,dom=[[x]for x in a['word']],fixed=a['q'])
    assert s['exhaustive']and len(h)==1 and h[0]['text']==a['source']['plaintext'];rows.append(s)
 save(OUT/'POWER.json',{'rows':rows,'pass':True});boundary('2 power checkpoint')

def replay_extra():
 boundary('1 additional1x null600 begin');report=json.load(open(OUT/'REPLAY.json'));rows=report['rows'];targets=[r for r in rows if r['result']=='INCOMPLETE'and r['kind'].endswith('_1')]
 for r in targets:
  name=r['name'];j=int(r['kind'][4]);p,a=plant(name);nc=json.load(open(DATA/'inputs'/f'{name}_null{j}.json'))['ciphertext']
  s,h=call(name+f'_replay_null{j}_1_supp600',nc,known(a['source']['plaintext'],1),p['A'],p['rule'],600)
  result='REPLICATES'if s['exhaustive']and not h else'DISAGREES'if h else'INCOMPLETE'
  rows.append({'name':name,'kind':r['kind']+'_supp600','result':result,'summary':s});r['resolved_by']=s['name']if result=='REPLICATES'else None
  save(OUT/'REPLAY.json',{'rows':rows})
  if h:raise RuntimeError('DISAGREES additional1x null '+name)
 boundary('1 additional1x null600 checkpoint')

def ladder():
 power();boundary('2 60-second ladder begin');rows=[]
 for R in RULES:
  for A in [27,30]:
   for i in range(2):
    name=f'{R}_A{A}_{i}';p,a=plant(name)
    for kind,crib in [('truth',known(a['source']['plaintext'],1))]+[(f'wrong{j}',wrong(name,j))for j in range(2)]:
     s,h=call(name+'_60_'+kind,p['ciphertext'],crib,A,R,60)
     if kind=='truth'and s['status']=='EMPTY':raise RuntimeError('FAILED_CONTROL true empty '+name)
     s.update({'plant':name,'kind':kind,'correct':[sum(x==y for b,c in zip(hh['text'],a['source']['plaintext'])for x,y in zip(b,c))for hh in h]})
     rows.append(s);save(OUT/'LADDER.json',{'rows':rows})
 boundary('2 60-second ladder checkpoint')
 for R in ['H2','H3']:
  for i in range(2):
   name=f'{R}_A27_{i}';old=next(r for r in rows if r['plant']==name and r['kind']=='truth')
   if old['exhaustive']:continue
   if time.time()-START_EPOCH>=9900:continue
   p,a=plant(name);s,h=call(name+'_600_truth',p['ciphertext'],known(a['source']['plaintext'],1),27,R,600)
   s.update({'plant':name,'kind':'truth','correct':[sum(x==y for b,c in zip(hh['text'],a['source']['plaintext'])for x,y in zip(b,c))for hh in h]});rows.append(s);save(OUT/'LADDER.json',{'rows':rows})
 boundary('2 600-second checkpoint')
 candidates=[]
 for r in rows:
  if r['cap']!=600 or r['exhaustive']:continue
  prefix,pi=r['plant'].rsplit('_',1);mate=prefix+'_'+str(1-int(pi));other=[x for x in rows if x['plant']==mate and x['kind']=='truth']
  if max(other,key=lambda x:x['cap'])['exhaustive']:candidates.append(r)
 save(OUT/'ESCALATION976.json',{'1800_eligible':[r['plant']for r in candidates],'selection':'Maximum joint frontier depth, then complete-word leaves, among still-capped plants whose cell mate is exhaustive.','skip_reason':None if candidates else 'No single1800-second plant run can change a cell label: every still-capped600-second plant has a capped mate. Both truths must exhaust for either1X_FINISHES or1X_LOOSE.'})
 # Progress is deepest joint body frontier, then words completely visited.
 if candidates and time.time()-START_EPOCH<9900:
  best=max(candidates,key=lambda r:(r['depth'],r['words']));name=best['plant'];p,a=plant(name);s,h=call(name+'_1800_truth',p['ciphertext'],known(a['source']['plaintext'],1),27,p['rule'],1800)
  s.update({'plant':name,'kind':'truth','selection':'maximum joint frontier depth, then visited words','correct':[sum(x==y for b,c in zip(hh['text'],a['source']['plaintext'])for x,y in zip(b,c))for hh in h]});rows.append(s);save(OUT/'LADDER.json',{'rows':rows})
 boundary('2 final ladder checkpoint')

if __name__=='__main__':
 try:globals()[sys.argv[1]]()
 except Exception as e:
  log(OUT/'FAILURES.jsonl',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stage':sys.argv[1],'error':repr(e)});raise
