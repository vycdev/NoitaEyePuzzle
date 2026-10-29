import os,sys,json,copy,time,subprocess,itertools,hashlib,math,collections
from pathlib import Path
from stage254 import O,G,B,dump,pin,rows,recount,clock
from engine254 import law,rank,probs,distribution
import numpy as np
from scipy.stats import binom
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,5,5,5,9,9,5,5,20,20,20) # replaced from known provider below
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane8/results/canonical_saved_card_census_20261029')
import counters as C

def js_hash(obj):return hashlib.sha256(json.dumps(obj,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  k=0 if base%9<3 else 1
  if len(a[k])<n//2:a[k].append(base)
  base+=1
 return [x for pair in zip(*a) for x in pair]
def jobs(stage,base,n):
 out=[]
 for i,t in enumerate(balanced(base,n)):
  start=254400000 if stage=='pilot' else 254500000
  source=start-start%9+9*i+t%9
  out.append(dict(id='TB3',trial=t,source_trial=source,key_trial=(254700000 if stage=='pilot' else 254800000)+i,m=16,level=3,c=.015673386,stage=stage))
 return out

def produce(job,name,deadline):
 jp=G/(name+'_jobs.json');pp=G/(name+'_packets.jsonl');dump(jp,job)
 env=os.environ.copy();env.update(EDIT_NAMESPACE='254000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1')
 for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:env[k]='1'
 with (G/(name+'.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker_254.cjs'),'batch',str(jp),str(pp),str(deadline)],env=env,stdout=f,stderr=f,check=True,timeout=max(1,deadline-time.time()))
 return rows(pp)
def physical(q):
 k=q['key']; assert len(k['deck'])==83 and sorted(k['deck'])==list(range(83));assert len(set(k['read']))==len(k['read'])
 assert js_hash(k)==q['key_hash'] and js_hash(q['pt'])==q['source_hash'] and js_hash(q['baseline_pt'])==q['baseline_source_hash']
 assert len(k['actions'])==len(k['read']); assert all(sorted(a)==list(range(83)) for a in k['actions']);assert all(k['actions'][a][s]!=k['read'][a] for a in range(len(k['read'])) for s in k['read'])
 for pt,ct in zip(q['pt'],q['S']):
  deck=k['deck'][:];dec=[];out=[];last=None
  for a,c in zip(pt,ct):
   if last is not None:assert deck.index(last) not in k['read']
   dc=next(i for i,site in enumerate(k['read']) if deck[site]==c);dec.append(dc);out.append(deck[k['read'][a]]);deck=[deck[x] for x in k['actions'][a]];last=c
  assert dec==pt and out==ct and all(a!=b for a,b in zip(ct,ct[1:]))
 assert sum(map(len,q['S']))==1027 and tuple(C.lcp(a,b) for a,b in itertools.combinations(q['S'],2))==C.PREFIX
 assert recount(q['S'])[0]==q['values']['S2'] and q['language']==q['book']['language'] and q['source_trial']%9==q['trial']%9
 assert len(q['rejected_plans'])==q['rejections']['opening_tree']==q['structural_attempts']-1
 for plan in q['rejected_plans']+[{'edits':q['edits']}]:
  p=copy.deepcopy(q['baseline_pt'])
  for e in plan['edits']:
   assert e['L']==3 and e['at']==e['fork']+1
   for body in e['members']:p[body][e['at']:e['at']+e['L']]=e['tokens']
  tree=tuple(C.lcp(a,b) for a,b in itertools.combinations(p,2))
  if 'reason' in plan:assert plan['reason']=='opening_tree' and tree!=C.PREFIX
  else:assert p==q['pt'] and tree==C.PREFIX
 return True

def finalizer(jobs,packets,output):
 try:
  if len(packets)!=len(jobs):raise FileNotFoundError('missing rows')
  if len({q['trial'] for q in packets})!=len(packets):raise ValueError('duplicate identity')
  if any(any(q[k]!=v for k,v in j.items()) for q,j in zip(packets,jobs)):raise ValueError('identity mismatch')
  result=[]
  for q in packets:
   physical(q);s,op=recount(q['S']);result.append(dict(trial=q['trial'],language=q['language'],book=q['book']['id'],S2=s,opportunities=op))
  dump(output,dict(status='PASS',rows=result));return 'PASS'
 except FileNotFoundError as e:dump(output,dict(status='INCOMPLETE',reason=str(e)));return 'INCOMPLETE'
 except Exception as e:dump(output,dict(status='DISCREPANCY',reason=str(e)));return 'DISCREPANCY'

def prediction(groups):
 result={}
 for name in ['pooled','en','fi']:
  langs=['en','fi'] if name=='pooled' else [name];m=32; counts=collections.defaultdict(list);parts=[]
  for lang in langs:
   data=[x['S2'] for x in groups[('234','TB3',lang)]];p=probs(data);parts.append((m,p[0],p[1]))
   for i,x in enumerate(p):counts[i].append((m,x))
  pred=[]
  for i in range(3):
   dist=distribution(counts[i]);cdf=np.cumsum(dist);pred.append([int(np.searchsorted(cdf,.025)),int(np.searchsorted(cdf,.975))])
  result[name]=dict(n=m*len(langs),probabilities=law(parts),category_intervals=pred,category_order=['less','equal','greater'])
 return result
