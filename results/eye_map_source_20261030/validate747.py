from study747 import *
from analysis747 import finalizer,report,markdown
import slow747 as Slow
def bfs_sizes(H):
 adj=collections.defaultdict(set)
 for h in H:
  for k in range(h['length']):
   a=OFF[h['i']]+h['start']+k;b=OFF[h['j']]+h['other_start']+k;adj[a].add(b);adj[b].add(a)
 seen=set();sizes=[]
 for x in adj:
  if x in seen:continue
  todo=[x];seen.add(x);n=0
  while todo:
   a=todo.pop();n+=1
   for b in adj[a]:
    if b not in seen:seen.add(b);todo.append(b)
  if n>1:sizes.append(n)
 return sorted(sizes)
def audit(stage,trials,seed_trials=None,selector=None):
 clock(stage+'_audit_before');by={(r['trial'],r['id']):r for r in stream(G/stage/'rows.jsonl')};records=[];saved=[]
 seed_trials=seed_trials or trials[:8]
 for p in stream(G/stage/'packets.jsonl'):
  if p['trial'] not in trials:continue
  if selector is None or selector(p):
   r=by[p['trial'],p['id']];H=Slow.slow_detect(p['S']);assert H==p['H'];f=Slow.slow_floors(p['S'],H)
   for k in (*FLOORS,'closure_status','triangle_failures'):assert f[k]==r[k],(k,f[k],r[k])
   h,o=Slow.slow_lags(p['S']);assert h==r['lag'] and o==r['opportunities'];sizes=bfs_sizes(H);assert sizes==r['component_sizes']
   assert (sum(sizes),len(sizes),sum(sizes)-len(sizes))==(r['R'],r['J'],r['M'])
   records.append(dict(trial=p['trial'],id=p['id'],passages=len(H),R=r['R'],J=r['J'],M=r['M']))
  if p['trial'] in seed_trials:saved.append(p)
 # Full source/key/null packet regeneration from the saved seed specs in an
 # empty owned directory, with canonical object hashes (not only score rows).
 dest=G/(stage+'_regenerated');dest.mkdir(exist_ok=False);jobs=[q for q in load(G/stage/'jobs.json') if q['trial'] in seed_trials]
 with (dest/'sources.jsonl').open('w') as f:
  for q in jobs:
   b=public_windows(q['trial']) if q.get('kind')=='PUBLIC' else generate(q['trial'],q.get('s',0),q.get('placement','PROPORTIONAL'),q.get('variant','FULL'),q.get('kind','GIBBS'),q.get('sweeps',32))
   f.write(json.dumps(dict(**q,source=b),separators=(',',':'))+'\n')
 with (dest/'worker.log').open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker747.cjs'),str(dest/'sources.jsonl'),str(dest/'packets.jsonl'),str(START.timestamp()+12900)],env=env(),stdout=log,stderr=log,check=True)
 regen=list(stream(dest/'packets.jsonl'));assert [objsha(p) for p in saved]==[objsha(p) for p in regen]
 z=dict(status='PASS',slow_balanced_blocks=trials,slow_packets=len(records),records=records,seed_balanced_blocks=seed_trials,regenerated_packets=len(regen),canonical_packet_hashes_identical=True,slow_role_selection='Every packet' if selector is None else 'Six machines at a balanced rotating dial plus both uniform roles at a second rotating dial; fixed before corrected redraw, no value selection')
 save(stage.upper()+'_AUDIT.json',z);clock(stage+'_audit_checkpoint');return z
def bootstrap(rows,base=P,name='BOOTSTRAP'):
 import numpy as np
 by=collections.defaultdict(dict)
 for r in rows:by[r['trial']][r['id']]=r
 strata=collections.defaultdict(list)
 for t,v in by.items():
  r=next(iter(v.values()));strata[r['language'],r['book']['book'],tuple(sorted(v))].append(t)
 ts=sorted(by);at={t:i for i,t in enumerate(ts)};arms=list(dict.fromkeys(r['id'] for r in rows));fields=['S2','E8','R','J','M','CM','C5','joint']+['occupancy'+str(i) for i in range(5)]
 keys=[(a,f) for a in arms for f in fields];mat=np.full((len(ts),len(keys)),np.nan)
 for i,t in enumerate(ts):
  for j,(a,f) in enumerate(keys):
   r=by[t].get(a)
   if r:
    v=r['occupancy'][int(f[-1])] if f.startswith('occupancy') else r[f]
    if v is not None:mat[i,j]=v
 rng=np.random.default_rng(747091000);plan=np.empty((2000,len(ts)),np.int32);draws=np.empty((2000,len(keys)))
 for z in range(2000):
  sample=[]
  for key,pool in sorted(strata.items()):sample.extend(rng.choice(pool,len(pool),replace=True).tolist())
  plan[z]=[at[t] for t in sample];v=mat[plan[z]]
  for j,(a,f) in enumerate(keys):
   values=v[:,j];values=values[np.isfinite(values)]
   draws[z,j]=np.mean(values) if len(values) and f in ('CM','C5','joint') else np.median(values) if len(values) else np.nan
 out=dict(draws=2000,seed=747091000,unit='whole paired block, stratified by language/actual book/exact arm and null availability',columns={a+'/'+f:dict(lower95=float(np.nanquantile(draws[:,j],.025)),upper95=float(np.nanquantile(draws[:,j],.975))) if np.isfinite(draws[:,j]).any() else dict(lower95=None,upper95=None) for j,(a,f) in enumerate(keys)})
 save(name+'.json',out,base);dest=G if base==P else base;np.save(dest/(name+'_draws.npy'),draws);np.save(dest/(name+'_plan.npy'),plan);return out
def rebuild(stage,name,final=False,resamples=False):
 import numpy as np
 rows=list(stream(G/stage/'rows.jsonl'));expected=load(G/stage/'expected.json');dest=G/(stage+'_empty_rebuild');dest.mkdir(exist_ok=False)
 if final:z=report(rows,name,expected,base=dest)
 else:z=descriptive(rows,name,base=dest)
 assert objsha(json.loads(json.dumps(z)))==objsha(load(P/(name+'.json')))
 assert (dest/(name+'.md')).read_bytes()==(P/(name+'.md')).read_bytes()
 if resamples:
  a=bootstrap(rows,P,name+'_BOOTSTRAP');b=bootstrap(rows,dest,name+'_BOOTSTRAP');assert a==b
  for suffix in ('_draws.npy','_plan.npy'):assert np.array_equal(np.load(G/(name+'_BOOTSTRAP'+suffix)),np.load(dest/(name+'_BOOTSTRAP'+suffix)),equal_nan=True)
 z=dict(status='PASS',table_canonical_JSON=True,Markdown_identical=True,whole_block_2000_resamples=resamples,empty_directory=str(dest.relative_to(ROOT)))
 save(stage.upper()+'_REBUILD.json',z);return z
