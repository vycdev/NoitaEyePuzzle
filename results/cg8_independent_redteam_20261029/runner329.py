#!/usr/bin/env python3
import os,sys,json,hashlib,subprocess,time,datetime,statistics,math
from pathlib import Path
from collections import Counter
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
P=Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated';sys.path.insert(0,str(P));import measure329 as M
START=datetime.datetime.fromisoformat('2026-10-29T21:54:41+00:00')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); rec={'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed,'remaining_seconds':10800-elapsed};print(json.dumps(rec),flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
 if elapsed>9600:raise RuntimeError('delivery reserve reached')
 return time.monotonic()
def digest(path):
 b=path.read_bytes();return {'path':str(path.relative_to(ROOT)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def write(path,obj):path.write_text(json.dumps(obj,indent=2,allow_nan=False)+'\n')
def jobs(ids,stage):return [dict(id=a,trial=t,stage=stage,control=False,make_null=True) for t in ids for a in ['LF4','K0','CG8']]
def export(name,ids,stage='screen'):
 jp=G/(name+'_jobs.json');out=G/(name+'_packets.jsonl');write(jp,jobs(ids,stage));
 env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='271000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 with (G/(name+'_export.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'export329.cjs'),str(jp),str(out)],cwd=ROOT,env=env,stdout=f,stderr=f,check=True,timeout=1800)
 return out
def load(path,ids):
 expected={(a,t) for t in ids for a in ['LF4','K0','CG8','LF4_NULL','K0_NULL','CG8_NULL']};rows=[]
 for line in path.read_text().splitlines():
  row=json.loads(line);rows.append(row)
 actual=[(r['id'],r['trial']) for r in rows]
 if len(actual)!=len(expected) or set(actual)!=expected:raise ValueError('missing or duplicate rows')
 for r in rows:
  if tuple(map(len,r['S']))!=M.SIZES:raise ValueError('truncated packet')
 return rows
def process(path,ids,name):
 rows=load(path,ids); by={(r['id'],r['trial']):r for r in rows};scores=[];states=[];guards={};univ={};chars=0
 for r in rows:
  if r.get('control'):M.verify_null(r,by[(r['parent_id'],r['trial'])])
  else:
   tr,ng,u=M.physical(r);chars+=sum(map(len,r['S']));guards[r['id'],r['trial']]=ng
   if u is not None:univ[r['trial']]=u
  s=M.score(r);scores.append({'id':r['id'],'trial':r['trial'],'language':r['language'],**s})
  if not r.get('control') and s['runs']:
   states.extend(dict(id=r['id'],trial=r['trial'],**v) for v in M.run_states(r,tr,s['runs']))
 for t in ids:
  same=[by[(a,t)] for a in ['LF4','K0','CG8']];assert len({r['source_hash'] for r in same})==1 and len({r['base_key_hash'] for r in same})==1
 cells={a:M.summarize([s for s in scores if s['id']==a]) for a in ['LF4','LF4_NULL','K0','K0_NULL','CG8','CG8_NULL']}
 result={'packets':len(rows),'physical_chars':chars,'guard_counts':{f'{a}:{t}':v for (a,t),v in guards.items()},'CG8_universal_guard_inactive':univ,'cells':cells,'runs':states}
 sp=G/(name+'_scores.jsonl');sp.write_text(''.join(json.dumps(s,separators=(',',':'),allow_nan=False)+'\n' for s in scores));write(G/(name+'_report.json'),result)
 return result
if __name__=='__main__':
 mode=sys.argv[1];ids=[329000001,329000003] if mode=='pilot' else json.loads((P/'FREEZE.json').read_text())['group_ids'];clock(mode+' exporter start');p=export(mode,ids,'pilot329' if mode=='pilot' else 'screen');clock(mode+' physical/reducer start');result=process(p,ids,mode);clock(mode+' checkpoint');print(json.dumps({'packets':result['packets'],'chars':result['physical_chars'],'guard':result['CG8_universal_guard_inactive']}))
