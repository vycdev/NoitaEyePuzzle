from common745 import *
import subprocess,itertools
from study743 import score as score743,sourcecheck,Old,physical

def run(stage,jobs,cap_seconds):
 clock(stage+'_before');out=G/stage;out.mkdir(exist_ok=False);save('jobs.json',jobs,out);start=time.monotonic()
 with (out/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker745.cjs'),'run',str(out/'jobs.json'),str(out/'packets.jsonl'),str(min(time.time()+cap_seconds,START.timestamp()+12900))],check=True,env=env(),stdout=f,stderr=f,timeout=min(cap_seconds,clock(stage+'_worker_before')))
 worker=time.monotonic()-start;seconds=collections.Counter();rows=[];parents={};trial=None;chars=0;nulls=0
 with (out/'rows.jsonl').open('w') as f:
  for p in stream(out/'packets.jsonl'):
   if p['trial']!=trial:parents={};trial=p['trial']
   t=time.monotonic()
   if p['control']:Old.nullcheck(p,parents[p['parent_id']]);nulls+=1;seconds['null_checks']+=time.monotonic()-t
   else:parents[p['id']]=p;sourcecheck(p);chars+=physical(p);seconds['physical_source']+=time.monotonic()-t
   t=time.monotonic();r=derive(score743(p));seconds['scoring']+=time.monotonic()-t;rows.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n')
 meta=dict(stage=stage,blocks=len(jobs),rows=len(rows),worker_seconds=worker,components=dict(seconds),node_components=load(out/'packets.jsonl.TIMING.json'),physical_characters=chars,every_null_checked=nulls,packets=pin(out/'packets.jsonl'),rows_pin=pin(out/'rows.jsonl'),seconds=time.monotonic()-start);save(stage.upper()+'_RUN.json',meta);clock(stage+'_checkpoint');assert time.monotonic()-start<cap_seconds;return rows,meta

def jobs(stage,n,cells,null_n=0,base=745100000,frontier_mode=False):
 return [dict(trial=t,stage=stage,cells=list(BASES[:1] if frontier_mode else BASES)+list(cells),null=i<null_n) for i,t in enumerate(balanced(base,n))]
def allocation(js):return dict(trials=[q['trial'] for q in js],null_trials=[q['trial'] for q in js if q['null']])
def independent_sizes(S,H):
 adj=collections.defaultdict(set);offs=[sum(map(len,S[:i])) for i in range(9)]
 for h in H:
  for k in range(h['length']):
   a=offs[h['i']]+h['start']+k;b=offs[h['j']]+h['other_start']+k;adj[a].add(b);adj[b].add(a)
 seen=set();sizes=[]
 for a in adj:
  if a in seen:continue
  stack=[a];seen.add(a);n=0
  while stack:
   v=stack.pop();n+=1
   for w in adj[v]:
    if w not in seen:seen.add(w);stack.append(w)
  if n>1:sizes.append(n)
 return sorted(sizes)
def audit(stage,ids):
 clock(stage+'_slow_before');by={(r['trial'],r['id']):r for r in stream(G/stage/'rows.jsonl')};records=[];saved=[]
 for p in stream(G/stage/'packets.jsonl'):
  if p['trial'] not in ids:continue
  r=by[p['trial'],p['id']];H=Old.Slow.slow_detect(p['S']);assert H==p['H'];z=Old.Slow.slow_floors(p['S'],H)
  for f in (*C.FLOORS,'closure_status','triangle_failures'):assert z[f]==r[f],(f,z[f],r[f])
  hit,opp=Old.Slow.slow_lags(p['S']);assert hit==r['lag'] and opp==r['opportunities'];sizes=independent_sizes(p['S'],H);assert sizes==r['component_sizes'];assert (sum(sizes),len(sizes),sum(sizes)-len(sizes))==(r['R'],r['J'],r['M']);assert C.positions(p['S'])==r['raw']
  if not p['control']:sourcecheck(p)
  records.append(dict(trial=p['trial'],id=p['id'],H=len(H),J=r['J']))
  if p['trial'] in ids[:8]:saved.append(p)
 js=[q for q in load(G/stage/'jobs.json') if q['trial'] in ids[:8]];dest=G/(stage+'_regenerated');dest.mkdir(exist_ok=False);save('jobs.json',js,dest)
 with (dest/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker745.cjs'),'run',str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(START.timestamp()+12900)],env=env(),check=True,stdout=f,stderr=f)
 assert list(stream(dest/'packets.jsonl'))==saved
 for p in saved:
  if not p['control']:sourcecheck(p)
 clock(stage+'_validation_checkpoint');return dict(status='PASS',slow_distinct_balanced_blocks=ids,slow_packets=len(records),records=records,seed_regenerated_blocks=ids[:8],seed_packets=len(saved),all_sources_rechecked=True,full_packet_objects_equal=True)
def resamples(rows,cells,base=P,frontier_mode=False):
 import numpy as np
 idx=collections.defaultdict(dict)
 for r in rows:idx[r['trial']][r['id']]=r
 strata=collections.defaultdict(list)
 for t,v in idx.items():r=v[BASES[0]];strata[(r['language'],str(r['book']),tuple(sorted(v)))].append(t)
 fields=('S2','E8','J','R','M','joint','C5','E','banded_C5','banded_E');keys=[a+'/'+f for a in order(cells,frontier_mode) if any(a in v for v in idx.values()) for f in fields];ts=sorted(idx);at={t:i for i,t in enumerate(ts)};mat=np.full((len(ts),len(keys)),np.nan)
 for i,t in enumerate(ts):
  for j,key in enumerate(keys):
   a,f=key.split('/');v=idx[t].get(a);value=v[f] if v else None
   if value is not None:mat[i,j]=value
 rng=np.random.default_rng(745090000);plan=np.empty((2000,len(ts)),np.int32);draws=[]
 for b in range(2000):
  chosen=[]
  for key,pool in sorted(strata.items()):chosen.extend(rng.choice(pool,len(pool),replace=True).tolist())
  plan[b]=[at[t] for t in chosen];v=mat[plan[b]];row=[]
  for j,key in enumerate(keys):
   f=key.split('/')[1];valid=v[:,j][np.isfinite(v[:,j])];row.append(float(np.median(valid)) if len(valid) and f in fields[:5] else float(np.mean(valid)) if len(valid) else np.nan)
  draws.append(row)
 arr=np.array(draws);z=dict(seed=745090000,draws=2000,unit='whole paired block, stratified by language/book/exact allocation including common null availability',columns={k:dict(lower95=float(np.nanquantile(arr[:,j],.025)) if np.isfinite(arr[:,j]).any() else None,upper95=float(np.nanquantile(arr[:,j],.975)) if np.isfinite(arr[:,j]).any() else None) for j,k in enumerate(keys)})
 save('BOOTSTRAP.json',z,base);dest=G if base==P else base;np.save(dest/'resamples.npy',arr);np.save(dest/'resample_plan.npy',plan);return z

def rebuild(rows,cells,alloc,empty,frontier_mode=False,name='TABLES'):
 import numpy as np
 empty.mkdir(exist_ok=False);z=report(json.loads(json.dumps(rows)),cells,empty,name,alloc,frontier_mode);b=resamples(json.loads(json.dumps(rows)),cells,empty,frontier_mode)
 assert json.loads(json.dumps(z))==load(P/(name+'.json')) and b==load(P/'BOOTSTRAP.json') and (empty/(name+'.md')).read_bytes()==(P/(name+'.md')).read_bytes()
 assert np.array_equal(np.load(G/'resamples.npy'),np.load(empty/'resamples.npy'),equal_nan=True) and np.array_equal(np.load(G/'resample_plan.npy'),np.load(empty/'resample_plan.npy'))
 return dict(status='PASS',every_summary_table_canonical_JSON=True,Markdown_bytes_identical=True,all2000_draws_identical=True,whole_block_draw_plan_identical=True,empty_directory=str(empty.relative_to(ROOT)))
