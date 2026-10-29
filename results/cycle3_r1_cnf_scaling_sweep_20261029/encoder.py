#!/usr/bin/env python3
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import itertools,random,json,hashlib,time,datetime,sys,multiprocessing
from pathlib import Path
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from pysat.solvers import Cadical195
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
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
 build=time.monotonic()-t0; loadstart=time.monotonic(); sol=Cadical195(bootstrap_with=clauses);t1=time.monotonic(); load=t1-loadstart
 if conn is not None:conn.send(('solving',{'build_s':build,'load_s':load,'variables':pool.top,'clauses':len(clauses)}))
 status=sol.solve()
 elapsed=time.monotonic()-t1;st=sol.accum_stats();out={'status':'SAT' if status is True else 'UNSAT_UNCERTIFIED' if status is False else 'UNKNOWN','build_s':build,'load_s':load,'solver_s':elapsed,'variables':pool.top,'clauses':len(clauses),'stats':st}
 extract_start=time.monotonic()
 if status:
  m=set(v for v in sol.get_model() if v>0);pos=[next(x for x in range(n) if initial[c][x] in m) for c in range(n)];out['key']={'deck':inverse(pos),'actions':[ls[a][next(j for j in range(len(rows)) if var('a',a,j) in m)] for a,rows in enumerate(ls)]}
 out['extract_s']=time.monotonic()-extract_start
 sol.delete();return out

def solve(p,seconds=120,key=None,total_limit=150):
 ctx=multiprocessing.get_context('fork'); parent,child=ctx.Pipe(False)
 def work():
  try: child.send(('result',_solve(p,seconds,key,child)))
  except BaseException as exc: child.send(('error',repr(exc)))
  finally: child.close()
 start=time.monotonic(); proc=ctx.Process(target=work);proc.start();child.close(); solving=None; info={}; result=None
 try:
  while True:
   now=time.monotonic(); remaining=total_limit-(now-start)
   if solving is not None: remaining=min(remaining,seconds-(now-solving))
   if remaining<=0:
    result={'status':'UNKNOWN_SEARCH' if solving is not None else 'BUILD_OR_LOAD_LIMIT',**info,'solver_s':None if solving is None else time.monotonic()-solving,'stats':None};break
   if parent.poll(min(remaining,0.5)):
    try: kind,data=parent.recv()
    except EOFError: break
    if kind=='solving': solving=time.monotonic();info=data
    elif kind=='result': result=data;break
    else: result={'status':'ERROR','error':data,**info,'stats':None};break
   elif not proc.is_alive(): break
 finally:
  if proc.is_alive():proc.terminate()
  proc.join();parent.close()
 if result is None: result={'status':'ERROR','exitcode':proc.exitcode,**info,'stats':None}
 result['process_s']=time.monotonic()-start
 return result

def finalize(p,path):
 try:
  o=json.loads(path.read_text());s=o['status']
  if s=='SAT':return 'VALID' if audit(p,o['key']) else 'BAD_WITNESS'
  return s if s in ('UNKNOWN_SEARCH','BUILD_OR_LOAD_LIMIT','UNSAT_UNCERTIFIED','ERROR') else 'BAD_STATUS'
 except (OSError,ValueError,KeyError,TypeError):return 'INVALID_FILE'
def aggregate(expected,rows):
 if len(rows)!=len(expected) or len({r['seed'] for r in rows})!=len(rows) or set(expected)!={r['seed'] for r in rows}:raise ValueError('missing or duplicate rows')
 return rows

