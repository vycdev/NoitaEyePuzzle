#!/usr/bin/env python3
"""Step 340 serial export, independent physical checks, measurement and report."""
import os,sys,json,hashlib,subprocess,time,datetime,statistics,math
from pathlib import Path
from collections import Counter
sys.dont_write_bytecode=True
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[name]='1'
P=Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated';sys.path.insert(0,str(P))
import measure340 as M, physical340 as PH, returns340 as RET
ARMS=('CG8','R25','R50','R625','K0','LF4');START=datetime.datetime.fromisoformat('2026-10-29T22:22:32+00:00')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();q={'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed,'remaining_seconds':10800-elapsed}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 print(json.dumps(q),flush=True)
 if elapsed>=9600:raise RuntimeError('20 minute delivery reserve reached')
def clean(x):
 if isinstance(x,float) and not math.isfinite(x):return 'Infinity' if x>0 else '-Infinity' if x<0 else None
 if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
 if isinstance(x,(list,tuple)):return [clean(v) for v in x]
 return x
def write(p,x):p.write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def digest(p):
 b=p.read_bytes();return {'path':str(p.relative_to(ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def balanced(start,n):
 out=[];e=f=0;i=0
 while e<n//2 or f<n//2:
  t=start+i;i+=1
  if t%9<3:
   if e>=n//2:continue
   e+=1
  else:
   if f>=n//2:continue
   f+=1
  out.append(t)
 return out

def export(dst,ids,stage):
 dst.mkdir(parents=True,exist_ok=True);job=dst/'jobs.json';stream=dst/'packets.jsonl'
 write(job,[{'id':a,'trial':t,'stage':stage,'control':False,'make_null':True} for t in ids for a in ARMS])
 env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='271000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
 with (dst/'export.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'export340.cjs'),str(job),str(stream)],cwd=ROOT,env=env,stdout=f,stderr=f,check=True,timeout=3600)
 return stream

def load(p,ids):
 rows=[json.loads(s) for s in p.read_text().splitlines()];expect={(a+suffix,t) for t in ids for a in ARMS for suffix in ('','_NULL')};keys=[(q['id'],q['trial']) for q in rows]
 if len(keys)!=len(expect) or set(keys)!=expect:raise ValueError('missing or duplicate records')
 for q in rows:
  if tuple(map(len,q['S']))!=M.SIZES:raise ValueError('body lengths')
 return rows

def carrier(q):
 trace=[PH.verify(q['key'],pt,ct) for pt,ct in zip(q['pt'],q['S'])]
 s=M.score(q);ind=RET.count(q['S'])
 if s['lag_counts']!=ind['lag_counts'] or s['opportunities']!=ind['opportunities'] or s['run_histogram']!=ind['runs']:raise ValueError('independent return counter')
 return trace,s,ind

def process(p,ids,dst):
 rows=load(p,ids);by={(r['id'],r['trial']):r for r in rows};scores=[];states=[];guard=Counter()
 for q in rows:
  for h in q['H']:
   a=q['S'][h['i']][h['start']:h['end']];b=q['S'][h['j']][h['other_start']:h['other_end']];ar=dict(h['arrows'])
   if len(a)!=h['length'] or len(b)!=len(a) or len(set(ar.values()))!=len(ar) or any(ar.get(x)!=y for x,y in zip(a,b)):raise ValueError('corrupt block map')
  if q['control']:M.verify_null(q,by[(q['parent_id'],q['trial'])]);trace=None
  else:
   k=q['key'];trial=q['trial'];name=q['id']
   pt_bytes=json.dumps(q['pt'],separators=(',',':'),ensure_ascii=False).encode()
   if hashlib.sha256(pt_bytes).hexdigest()!=q['source_hash']:raise ValueError('source hash')
   if name in ARMS[:4]:
    gates=json.loads((ROOT/'results/class_gated_dose_20261029/GATES.json').read_text())['books'][trial%9]['gates'][name]
    if k.get('gate')!=gates:raise ValueError('gate membership')
    for a,act in enumerate(k['actions']):
     tape=list(range(len(k['deck'])))
     for u,v in k['core_pairs'][a]:tape[u],tape[v]=tape[v],tape[u]
     want=[k['S'][p] for p in tape] if a in gates else k['S']
     if act!=want:raise ValueError('dose action')
   trace,_,_=carrier(q)
   for row in trace:
    for state in row:
     for name2 in ('nominal_hit','guard_swap','changed_emission'):guard[q['id']+':'+name2]+=state[name2]
  s=M.score(q);ind=RET.count(q['S'])
  if s['lag_counts']!=ind['lag_counts'] or s['opportunities']!=ind['opportunities'] or s['run_histogram']!=ind['runs']:raise ValueError('independent return counter')
  scores.append({'id':q['id'],'trial':q['trial'],'language':q['language'],**s})
  if trace is not None:
   for w in ind['long_spans']:
    i,j=w['i'],w['j'];ticks=[]
    for t in range(w['end']):
     x,y=trace[i][t],trace[j][t];support=sum(a!=b for a,b in zip(x['deck'],y['deck']))
     if True:
      ticks.append({'t':t,'support':support,'left_a':x['a'],'right_a':y['a'],'left_c':x['c'],'right_c':y['c'],'left_reader':x['reader'],'right_reader':y['reader'],'left_last':x['last'],'right_last':y['last'],'left_guard':x['guard_swap'],'right_guard':y['guard_swap'],'left_nominal_hit':x['nominal_hit'],'right_nominal_hit':y['nominal_hit'],'left_changed_emission':x['changed_emission'],'right_changed_emission':y['changed_emission']})
    states.append({'id':q['id'],'trial':q['trial'],**w,'ticks':ticks})
 for t in ids:
  group=[by[(a,t)] for a in ARMS]
  if len({q['source_hash'] for q in group})!=1 or len({q['base_key_hash'] for q in group})!=1:raise ValueError('unmatched group')
 cells={a:M.summarize([s for s in scores if s['id']==a]) for a in [x+y for x in ARMS for y in ('','_NULL')]}
 for a in ARMS[:4]:
  x=cells[a];n=cells[a+'_NULL'];x['passes']=all(v>=2 for v in x['six_floors'].values()) and x['coverage_count']>=8 and x['S2']['median']<=132 and x['run13']>=2 and n['run13']<=1 and x['doubles']==0
 dst.mkdir(parents=True,exist_ok=True)
 (dst/'scores.jsonl').write_text(''.join(json.dumps(clean(s),separators=(',',':'),allow_nan=False)+'\n' for s in scores));write(dst/'states.json',states);write(dst/'report.json',{'groups':len(ids),'records':len(rows),'cells':cells,'guard':dict(guard)})
 return cells
if __name__=='__main__':
 clock('start '+sys.argv[1]);mode=sys.argv[1];ids=balanced(int(sys.argv[2]),int(sys.argv[3]));dest=G/mode;p=export(dest,ids,mode);clock('export complete '+mode);process(p,ids,dest);clock('complete '+mode)
