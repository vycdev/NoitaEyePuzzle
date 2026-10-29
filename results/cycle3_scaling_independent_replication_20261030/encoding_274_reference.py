#!/usr/bin/env python3
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import itertools,random,json,hashlib,time,datetime,sys,multiprocessing,traceback
from pathlib import Path
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from pysat.solvers import Cadical195
ROOT=Path(__file__).resolve().parent; G=ROOT/'generated'; G.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-29T19:39:58+00:00')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds();
 with (ROOT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed':elapsed})+'\n')
 if elapsed>=10800: raise RuntimeError('deadline')
 return elapsed
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def digest(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def actions(n,reads,a):
 out=[]
 for cyc in [()] + [v for x,y,z in itertools.combinations(range(n),3) for v in ((x,y,z),(x,z,y))]:
  t=list(range(n))
  for i,x in enumerate(cyc):t[x]=cyc[(i+1)%3]
  if all((t[r]+1)%n!=reads[a] for r in reads):out.append(t)
 return out
def inverse(t):
 q=[0]*len(t)
 for i,x in enumerate(t):q[x]=i
 return q
def physical(p,key):
 n=p['n']; out=[]
 for word in p['words']:
  positions=inverse(key['deck']); row=[]
  for a in word:
   row.append(positions.index(p['reads'][a])); inv=inverse(key['actions'][a]); positions=[inv[(v-1)%n] for v in positions]
  out.append(row)
 return out
def audit(p,k):
 try:
  n=p['n'];rs=p['reads'];deck=k['deck'];ts=k['actions']
  if sorted(deck)!=list(range(n)) or len(ts)!=len(rs) or p['shuffle']!=[(i+1)%n for i in range(n)]: return False
  for a,t in enumerate(ts):
   if len(t)!=n or sorted(t)!=list(range(n)): return False
   moved=[i for i in range(n) if t[i]!=i]
   if len(moved) not in (0,3) or (moved and (t[t[t[moved[0]]]]!=moved[0] or t[moved[0]]==moved[0])):return False
   if not all((t[r]+1)%n!=rs[a] for r in rs):return False
  return physical(p,k)==p['cipher'] and decode(p,k)==p['words']
 except (IndexError,KeyError,TypeError,ValueError):return False
def decode(p,k):
 result=[];n=p['n']
 for cs in p['cipher']:
  d=k['deck'][:]; w=[]
  for c in cs:
   choices=[a for a,r in enumerate(p['reads']) if d[r]==c]
   if len(choices)!=1:return None
   a=choices[0];w.append(a);t=k['actions'][a]; d=[d[(t[x]+1)%n] for x in range(n)]
  result.append(w)
 return result
def plant(n,a,seed):
 rng=random.Random(seed);r=[2*i for i in range(a)];deck=rng.sample(range(n),n);ts=[rng.choice(actions(n,r,i)) for i in range(a)]
 prefix=[i%a for i in range(8)];shared=[rng.randrange(a) for _ in range(8)];words=[]
 for length,k in zip((40,48,56),(16,16,8)):
  base=(prefix+shared)[:k];words.append(base+[rng.randrange(a) for _ in range(length-k)])
 p={'n':n,'reads':r,'shuffle':[(i+1)%n for i in range(n)],'words':words};key={'deck':deck,'actions':ts};p['cipher']=physical(p,key);return p,key

def _solve(p,seconds,key=None,conn=None):
 if p.get('_test_worker_exit'):os._exit(23)
 t0=time.monotonic();n=p['n'];rs=p['reads'];pool=IDPool();clauses=[]
 def var(*x):return pool.id(x)
 def exactly(xs):
  clauses.extend(CardEnc.equals(xs, bound=1, vpool=pool, encoding=EncType.seqcounter).clauses)
 ls=[actions(n,rs,a) for a in range(len(rs))]
 for a,rows in enumerate(ls):
  choices=[var('a',a,j) for j in range(len(rows))];exactly(choices)
  for pos in range(n):
   maps=[var('m',a,pos,q) for q in range(n)];exactly(maps)
   for j,row in enumerate(rows):
    target=inverse(row)[(pos-1)%n];clauses.append([-choices[j],maps[target]])
 initial=[[var('i',c,x) for x in range(n)] for c in range(n)]
 for row in initial:exactly(row)
 for x in range(n):exactly([initial[c][x] for c in range(n)])
 if key is not None:
  for c,pos in enumerate(inverse(key['deck'])):clauses.append([initial[c][pos]])
  for a,t in enumerate(key['actions']):clauses.append([var('a',a,ls[a].index(t))])
 for b,(word,ct) in enumerate(zip(p['words'],p['cipher'])):
  for c in set(ct):
   last=max(i for i,v in enumerate(ct) if v==c); prev=initial[c]
   for tick in range(last+1):
    a=word[tick]
    if ct[tick]==c:clauses.append([prev[rs[a]]])
    if tick==last:break
    nxt=[var('p',b,c,tick+1,x) for x in range(n)];exactly(nxt)
    for x in range(n):
     for y in range(n):clauses.append([-prev[x],-var('m',a,x,y),nxt[y]])
    prev=nxt
 build=time.monotonic()-t0;sol=Cadical195(bootstrap_with=clauses);t1=time.monotonic()
 if conn is not None:conn.send(('solving',{'build_s':build,'variables':pool.top,'clauses':len(clauses)}))
 status=sol.solve()
 elapsed=time.monotonic()-t1;st=sol.accum_stats();out={'status':'SAT' if status is True else 'UNSAT_UNCERTIFIED' if status is False else 'UNKNOWN','build_s':build,'solver_s':elapsed,'variables':pool.top,'clauses':len(clauses),'stats':st}
 if status:
  m=set(v for v in sol.get_model() if v>0);pos=[next(x for x in range(n) if initial[c][x] in m) for c in range(n)];out['key']={'deck':inverse(pos),'actions':[ls[a][next(j for j in range(len(rows)) if var('a',a,j) in m)] for a,rows in enumerate(ls)]}
 sol.delete();return out

def solve(p,seconds,key=None):
 # Parent only supervises; the child is the sole computational worker.
 ctx=multiprocessing.get_context('fork');parent,child=ctx.Pipe(False)
 def work():
  try: child.send(('result',_solve(p,seconds,key,child)))
  except BaseException as exc: child.send(('error',repr(exc)))
  finally: child.close()
 proc=ctx.Process(target=work);proc.start();child.close();started=None;info={};result=None; supervisor_start=time.monotonic()
 try:
  while True:
   limit=60 if started is None else min(60,max(0,seconds-(time.monotonic()-started)))
   if parent.poll(limit):
    try: kind,data=parent.recv()
    except EOFError:break
    if kind=='solving':started=time.monotonic();info=data
    elif kind=='result':result=data;break
    else:raise RuntimeError(data)
   elif started is not None and time.monotonic()-started>=seconds:
    result={'status':'UNKNOWN','solver_s':seconds,**info,'stats':{}};break
   elif started is None and time.monotonic()-supervisor_start>=300:
    result={'status':'INTERRUPTED','build_s':time.monotonic()-supervisor_start,'solver_s':0,'variables':0,'clauses':0,'stats':{}};break
   elif not proc.is_alive():break
 finally:
  if proc.is_alive():proc.terminate()
  proc.join();parent.close()
 if result is None:return {'status':'INTERRUPTED','build_s':info.get('build_s',0),'solver_s':0,'variables':info.get('variables',0),'clauses':info.get('clauses',0),'stats':{}}
 return result

def finalize(p,path):
 try:
  o=json.loads(path.read_text());s=o['status']
  if s=='SAT':return 'VALID' if audit(p,o['key']) else 'BAD_WITNESS'
  return s if s in ('UNKNOWN','UNSAT_UNCERTIFIED','INTERRUPTED') else 'BAD_STATUS'
 except (OSError,ValueError,KeyError,TypeError):return 'INVALID_FILE'
def aggregate(expected,rows):
 if len(rows)!=len(expected) or len({r['seed'] for r in rows})!=len(rows) or set(expected)!={r['seed'] for r in rows}:raise ValueError('missing or duplicate rows')
 return rows

def barrier():
 clock('before barrier');n=4;reads=[0,2];words=[[0,1],[1,0]]; ls=[actions(n,reads,a) for a in range(2)];fibers={}
 p={'n':n,'reads':reads,'shuffle':[1,2,3,0],'words':words}
 for d in itertools.permutations(range(n)):
  for aa in itertools.product(*ls):
   k={'deck':list(d),'actions':list(aa)};c=physical(p,k);fibers.setdefault(tuple(sum(c,[])),[]).append(k)
 assert sum(map(len,fibers.values()))==600
 sat=unsat=0
 for c in itertools.product(range(n),repeat=4):
  p['cipher']=[list(c[:2]),list(c[2:])];r=solve(p,5)
  if c in fibers:
   assert r['status']=='SAT' and audit(p,r['key']) and r['key'] in fibers[c];sat+=1
  else:assert r['status']=='UNSAT_UNCERTIFIED';unsat+=1
 assert (sat,unsat)==(108,148)
 assert any(len(v)>1 for v in fibers.values())
 # Cross-check noncommuting physical scatter against gather decoder.
 for n in (5,6):
  rs=[0,2];ls=[actions(n,rs,a) for a in range(2)];aa=next((x,y) for x in ls[0] for y in ls[1] if [x[y[i]] for i in range(n)]!=[y[x[i]] for i in range(n)])
  p={'n':n,'reads':rs,'shuffle':[(i+1)%n for i in range(n)],'words':[[0,1,0,1,1,0],[1,0,1,0]]};k={'deck':list(range(n)),'actions':list(aa)};p['cipher']=physical(p,k);assert audit(p,k)
 p,k=plant(8,3,274000008);r=solve(p,60,k);assert r['status']=='SAT' and audit(p,r['key']);path=G/'route.json'; tests={}
 for name,obj in [('valid',r),('unknown',{'status':'UNKNOWN'}),('unsat',{'status':'UNSAT_UNCERTIFIED'}),('interrupted',{'status':'INTERRUPTED'}),('bad_deck',{'status':'SAT','key':{'deck':[0]*8,'actions':k['actions']}}),('bad_action',{'status':'SAT','key':{'deck':k['deck'],'actions':[[0]*8]*3}}),('corrupt',{'status':'SAT','key':{'deck':list(reversed(k['deck'])),'actions':k['actions']}})]:
  dump(path,obj);digest(path);tests[name]=finalize(p,path)
 path.write_text('{');tests['truncated']=finalize(p,path);path.unlink();tests['missing']=finalize(p,path)
 assert tests=={'valid':'VALID','unknown':'UNKNOWN','unsat':'UNSAT_UNCERTIFIED','interrupted':'INTERRUPTED','bad_deck':'BAD_WITNESS','bad_action':'BAD_WITNESS','corrupt':'BAD_WITNESS','truncated':'INVALID_FILE','missing':'INVALID_FILE'}
 for rows in ([],[{'seed':1},{'seed':1}]):
  try:aggregate([1,2],rows);raise AssertionError('accepted incomplete')
  except ValueError:pass
 out={'keys':600,'packets':256,'sat':sat,'unsat_exhaustive':unsat,'noncommuting':[5,6],'alternative_key':True,'route':tests,'missing_duplicate_aggregate_rejected':True}
 dump(ROOT/'BARRIER.json',out);clock('barrier checkpoint');return out

def pilot():
 clock('before pilot');rows=[]
 for seed in (274000000,274000001):
  p,k=plant(8,3,seed);dump(G/f'pilot_packet_{seed}.json',p);p=json.loads((G/f'pilot_packet_{seed}.json').read_text())
  r=solve(p,60);dump(G/f'pilot_output_{seed}.json',r);rows.append({'seed':seed,'mode':'unknown','verification':finalize(p,G/f'pilot_output_{seed}.json'),**{k:v for k,v in r.items() if k!='key'}})
 for n,a in ((12,4),(20,6)):
  p,k=plant(n,a,274000010+n);r=solve(p,60,k);dump(G/f'pilot_scale_{n}.json',r);rows.append({'n':n,'mode':'supplied','verification':finalize(p,G/f'pilot_scale_{n}.json'),**{k:v for k,v in r.items() if k!='key'}})
  bad=dict(p);bad['words']=[p['words'][0],p['words'][0]];bad['cipher']=[p['cipher'][0],p['cipher'][0][:]];bad['cipher'][1][0]=(bad['cipher'][1][0]+1)%n
  r=solve(bad,60);rows.append({'n':n,'mode':'contradictory','verification':r['status'],**r})
 ok=all(r['verification']==('UNSAT_UNCERTIFIED' if r['mode']=='contradictory' else 'VALID') for r in rows)
 dump(ROOT/'PILOT.json',{'rows':rows,'pass':ok});clock('pilot checkpoint');return ok

def final_rows(expected,rows,packet_paths):
 aggregate(expected,rows);out=[]
 for row in rows:
  path=Path(row['path']);p=json.loads(Path(packet_paths[row['seed']]).read_text())
  if digest(path)!=row['hash']: raise ValueError('output hash mismatch')
  verification=finalize(p,path)
  if verification in ('INVALID_FILE','BAD_WITNESS','BAD_STATUS'):raise ValueError(verification)
  out.append({'seed':row['seed'],'verification':verification})
 return out

def compare_one(p,output,truth):
 if output['status']!='SAT':return {'status':output['status']}
 if not audit(p,output['key']):raise ValueError('scientifically invalid witness')
 return {'status':'SAT','exact_key':output['key']==truth,'exact_actions':sum(a==b for a,b in zip(output['key']['actions'],truth['actions']))}

def extra():
 clock('before preparation extensions');p,k=plant(8,3,274000008);n=p['n'];rs=p['reads'];correct=p['cipher'];mut={}
 for mode in ('emission','shuffle','update','reset'):
  allout=[];d=k['deck'][:]
  for word in p['words']:
   if mode!='reset':d=k['deck'][:]
   row=[]
   for a in word:
    t=k['actions'][a]
    if mode=='emission':d=[d[(t[i]+1)%n] for i in range(n)]
    row.append(d[rs[a]])
    if mode=='shuffle':d=[d[(t[i]+2)%n] for i in range(n)]
    elif mode=='update':d=[d[(i+1)%n] for i in range(n)]
    elif mode!='emission':d=[d[(t[i]+1)%n] for i in range(n)]
   allout.append(row)
  mut[mode]=allout!=correct
 # Pick a structurally valid action forbidden specifically by the universal bank inequality.
 badact=next(t for t in actions(n,[],0) if any((t[r]+1)%n==rs[0] for r in rs));bad={'deck':k['deck'],'actions':[badact]+k['actions'][1:]};mut['ejection_rejected']=not audit(p,bad)
 assert all(mut.values())
 # Test the actual writer/adapter/auditor/finalizer route on the exhaustive verified empty fiber.
 q={'n':4,'reads':[0,2],'shuffle':[1,2,3,0],'words':[[0,1],[1,0]],'cipher':[[0,0],[0,0]]};dump(G/'route_packet.json',q);q=json.loads((G/'route_packet.json').read_text());u=solve(q,5);dump(G/'route_unsat.json',u);assert finalize(q,G/'route_unsat.json')=='UNSAT_UNCERTIFIED'
 # Verify unsatisfiability separately by enumerating every legal key, not by a proof claim.
 count=0
 for d in itertools.permutations(range(4)):
  for aa in itertools.product(*(actions(4,q['reads'],a) for a in range(2))):
   count+=physical(q,{'deck':list(d),'actions':list(aa)})==q['cipher']
 assert count==0
 # Exercise real worker exit and watchdog cancellation.
 exit_test=solve({'_test_worker_exit':True},1);assert exit_test['status']=='INTERRUPTED'
 timeout_test=solve(p,0.000001);assert timeout_test['status']=='UNKNOWN'
 # Run the production aggregate and comparator on serialized cases, including self-consistent bad hashes.
 packetpath=G/'route_packet_valid.json';dump(packetpath,p);rr=solve(p,60,k);validpath=G/'route_valid.json';dump(validpath,rr)
 entries=[{'seed':1,'path':str(validpath),'hash':digest(validpath)}];paths={1:str(packetpath)}
 assert final_rows([1],entries,paths)[0]['verification']=='VALID';assert compare_one(p,rr,k)['status']=='SAT'
 for badrows in ([],entries+entries):
  try:final_rows([1],badrows,paths);raise AssertionError('bad aggregate accepted')
  except ValueError:pass
 for st in ('UNKNOWN','INTERRUPTED','UNSAT_UNCERTIFIED'):
  dump(validpath,{'status':st});entries[0]['hash']=digest(validpath);assert final_rows([1],entries,paths)[0]['verification']==st;assert compare_one(p,{'status':st},k)['status']==st
 for payload in ('{',json.dumps({'status':'SAT','key':{'deck':[0]*8,'actions':k['actions']}})):
  validpath.write_text(payload);entries[0]['hash']=digest(validpath)
  try:final_rows([1],entries,paths);raise AssertionError('corruption accepted')
  except ValueError:pass
 dump(ROOT/'PREPARATION.json',{'mutants':mut,'verified_unsat_by_full_enumeration':True,'rup_certificates_claimed':False,'worker_exit':'INTERRUPTED','worker_timeout':'UNKNOWN','aggregate_comparator_routes':'PASS; missing, duplicate, truncated and valid-hash invalid witness rejected','route_tests':json.loads((ROOT/'BARRIER.json').read_text())['route'],'checklist':'PASS'});clock('preparation checkpoint')

def export():
 clock('before input authentication');base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/cycle3_small_r1_cpsat_screen_20261029');manifest=json.loads((base/'GENERATED_MANIFEST.json').read_text()); index={Path(x['path']).name:x for x in manifest['files']}; auth=[]
 for seed in range(259100000,259100004):
  name=f'packet_{seed}.json';src=base/'generated'/name;ref=index[name];assert digest(src)=={k:ref[k] for k in ('sha256','bytes')};p=json.loads(src.read_text());assert set(p)=={'n','reads','shuffle','words','cipher'};assert [len(x) for x in p['words']]==[40,48,56];assert len(p['reads'])==([4,4,6,6][seed-259100000]);assert p['n']==([12,12,20,20][seed-259100000]);dump(G/name,p);auth.append({'seed':seed,'source':digest(src),'export':digest(G/name)})
 dump(ROOT/'INPUT_AUTH.json',{'source_protocol':digest(base/'PROTOCOL.json'),'source_manifest':digest(base/'GENERATED_MANIFEST.json'),'packets':auth});clock('input authentication checkpoint')

def mainrun():
 assert json.loads((ROOT/'PREPARATION.json').read_text())['checklist']=='PASS' and json.loads((ROOT/'PILOT.json').read_text())['pass'];export();elapsed=clock('before freeze');assert elapsed+4*600+1200+120<10800
 import pysat
 protocol={'frozen_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'script':digest(Path(__file__)),'inputs':digest(ROOT/'INPUT_AUTH.json'),'preparation':digest(ROOT/'PREPARATION.json'),'barrier':digest(ROOT/'BARRIER.json'),'pilot':digest(ROOT/'PILOT.json'),'pysat_version':pysat.__version__,'solver':'PySAT Cadical195; one thread; first witness; 600 seconds solver time per case','order':list(range(259100000,259100004)),'status_rule':'SAT requires independent legal complete witness and exact replay; UNSAT is uncertified; UNKNOWN is no exclusion','scope':'synthetic known-text only; no Eye input; historical prose exposed','projection_s':4*600+1200+120}
 dump(ROOT/'PROTOCOL.json',protocol);clock('freeze checkpoint');rows=[]
 for seed in protocol['order']:
  assert clock(f'before main {seed}')<9600
  p=json.loads((G/f'packet_{seed}.json').read_text());r=solve(p,600);path=G/f'output_{seed}.json';dump(path,r);rows.append({'seed':seed,'hash':digest(path),'status':r['status'],'build_s':r['build_s'],'solver_s':r['solver_s'],'variables':r['variables'],'clauses':r['clauses'],'stats':r['stats']});clock(f'main {seed} checkpoint')
 dump(ROOT/'OUTPUT_SEAL.json',{'sealed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':rows});clock('outputs sealed');evaluate()

def evaluate():
 clock('before evaluation');base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/cycle3_small_r1_cpsat_screen_20261029');index={Path(x['path']).name:x for x in json.loads((base/'GENERATED_MANIFEST.json').read_text())['files']};sealed=json.loads((ROOT/'OUTPUT_SEAL.json').read_text())['rows'];expected=list(range(259100000,259100004));entries=[{'seed':r['seed'],'path':str(G/f"output_{r['seed']}.json"),'hash':r['hash']} for r in sealed];final_rows(expected,entries,{i:str(G/f'packet_{i}.json') for i in expected});rows=[]
 for row in sealed:
  seed=row['seed'];p=json.loads((G/f'packet_{seed}.json').read_text());out=G/f'output_{seed}.json';assert digest(out)==row['hash'];v=finalize(p,out);new=json.loads(out.read_text());replay,truth=plant(p['n'],len(p['reads']),seed);assert replay==p
  for prefix in ('answer','output'):
   name=f'{prefix}_{seed}.json';src=base/'generated'/name;ref=index[name];assert digest(src)=={k:ref[k] for k in ('bytes','sha256')}
  original=json.loads((base/'generated'/f'answer_{seed}.json').read_text());old=json.loads((base/'generated'/f'output_{seed}.json').read_text());assert original==truth and audit(p,original) and audit(p,old['key'])
  x={'seed':seed,'verification':v,'seed_replay':True,'old_status':old['status'],'old_build_s':old['build_s'],'old_solver_s':old['solver_wall_s'],'old_branches':old['branches'],'old_conflicts':old['conflicts'],'old_variables':old['variables'],'old_constraints':old['constraints']}
  if v=='VALID':
   key=new['key'];comparison=compare_one(p,new,truth);assert comparison['status']=='SAT';x.update(residuals=sum(a!=b for x,y in zip(physical(p,key),p['cipher']) for a,b in zip(x,y)),decode_exact=decode(p,key)==p['words'],exact_key=key==truth,exact_actions=sum(a==b for a,b in zip(key['actions'],truth['actions'])),agreement_old_key=key==old['key'],ticks=sum(map(len,p['words'])))
  rows.append(x)
 dest=G/'independent_aggregate';dest.mkdir(exist_ok=True);dump(dest/'aggregate.json',{'rows':rows});dump(ROOT/'AUDIT.json',{'rows':rows,'aggregate':digest(dest/'aggregate.json')});clock('evaluation checkpoint')

def generated_manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append({'path':str(p.relative_to(ROOT)),**digest(p)})
 dump(ROOT/'GENERATED_MANIFEST.json',{'files':files});clock('manifest checkpoint')
if __name__=='__main__':
 mode=sys.argv[1] if len(sys.argv)>1 else 'prepare'
 if mode=='prepare':clock('start');barrier();extra();pilot()
 elif mode=='main':mainrun()
 elif mode=='manifest':generated_manifest()
 else:raise ValueError(mode)
