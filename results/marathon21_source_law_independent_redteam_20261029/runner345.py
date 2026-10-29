#!/usr/bin/env python3
import os,sys,json,time,subprocess,datetime,hashlib
from pathlib import Path
from itertools import combinations
P=Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated';sys.path.insert(0,str(P));sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import measure345 as M,detect345 as D
ARMS=[f'{l}_{r}' for l in ['AS2','ROT4','WORD','MOVE8','DIST12','BLOCK8'] for r in ['LF4','K0']]
def clock(stage):
 n=datetime.datetime.now(datetime.timezone.utc);elapsed=(n-datetime.datetime.fromisoformat('2026-10-29T22:37:54+00:00')).total_seconds();entry={'stage':stage,'utc':n.isoformat(),'elapsed':elapsed,'remaining':10800-elapsed};print(json.dumps(entry),flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(entry)+'\n')
 if elapsed>9600:raise RuntimeError('delivery reserve reached')
def dump(p,x):p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def jobs(ids,stage):return [dict(id=a,trial=t,stage=stage,control=False,make_null=True) for t in ids for a in ARMS]
def export(name,ids,stage):
 j=G/(name+'_jobs.json');p=G/(name+'_packets.jsonl');dump(j,jobs(ids,stage));env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='271000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G))
 with (G/(name+'_export.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'export345.cjs'),str(j),str(p)],cwd=ROOT,env=env,stdout=f,stderr=f,check=True,timeout=1800)
 return p
def load(p,ids):
 rows=[json.loads(line) for line in p.read_text().splitlines()];expected={(a+suffix,t) for t in ids for a in ARMS for suffix in ('','_NULL')};got=[(r['id'],r['trial']) for r in rows]
 if len(got)!=len(expected) or set(got)!=expected:raise ValueError('missing or duplicate packet')
 for r in rows:
  if tuple(map(len,r['S']))!=M.SIZES:raise ValueError('wrong lengths')
 return rows
def process(p,ids,name):
 rows=load(p,ids);by={(r['id'],r['trial']):r for r in rows};scores=[];witness=[];chars=0
 for r in rows:
  H=D.scan(r['S']);assert H==r['H'],f"detector discrepancy {r['id']} {r['trial']}";r['H']=H
  if r.get('control'):M.verify_null(r,by[r['parent_id'],r['trial']])
  else:tr,ng,u=M.physical(r);chars+=sum(map(len,r['S']))
  s=M.score(r);hist,spans=D.runs(r['S']);assert hist==s['run_histogram'] and spans==s['runs'];off=D.offsets(H);assert max(map(len,off.values()))==s['max_offsets'];s['offsets']=off
  if not r.get('control') and spans:witness.extend(dict(id=r['id'],trial=r['trial'],**v) for v in M.run_states(r,tr,spans))
  scores.append({'id':r['id'],'trial':r['trial'],'language':r['language'],**s})
 for t in ids:
  for law in ['AS2','ROT4','WORD','MOVE8','DIST12','BLOCK8']:
   a,b=(by[f'{law}_{r}',t] for r in ('LF4','K0'));assert a['pt']==b['pt'] and a['base_key_hash']==b['base_key_hash']
  assert len({by[a,t]['base_key_hash'] for a in ARMS})==1
 cells={a:M.summarize([s for s in scores if s['id']==a]) for a in [v for a in ARMS for v in (a,a+'_NULL')]}
 langs={lang:{a:M.summarize([s for s in scores if s['id']==a and s['language']==lang]) for a in cells} for lang in ('en','fi')}
 # Infinity is allowed by statistical convention, encoded explicitly as a string.
 def safe(x):
  if isinstance(x,float) and not __import__('math').isfinite(x):return str(x)
  if isinstance(x,dict):return {str(k):safe(v) for k,v in x.items()}
  if isinstance(x,list):return [safe(v) for v in x]
  return x
 result=safe({'packets':len(rows),'physical_chars':chars,'cells':cells,'language':langs,'runs':witness});dump(G/(name+'_scores.json'),safe(scores));dump(G/(name+'_report.json'),result);return result
if __name__=='__main__':
 mode=sys.argv[1];ids=[345010000,345010005] if mode=='pilot' else json.loads((P/'FREEZE.json').read_text())['group_ids'];clock(mode+' export');start=time.monotonic();p=export(mode,ids,mode);clock(mode+' process');r=process(p,ids,mode);clock(mode+' complete');print('seconds',time.monotonic()-start,'packets',r['packets'],flush=True)
