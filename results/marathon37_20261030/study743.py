from common743 import *
import subprocess,itertools
import study740 as Old
from physical740 import verify as physical
def sourcecheck(p):
 assert [len(s) for s in p['pt']]==LENGTHS
 want=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,5,9,5,9,9,9,5,5,5,5,5,5,9,20,20,20,5,5,5,20,20]
 # Derive the expected tree from the public hierarchy, not a copied data flag.
 groups=[(list(range(9)),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)]
 expected=[]
 for i,j in itertools.combinations(range(9),2):expected.append(max(n for g,n in groups if i in g and j in g))
 actual=[next((t for t,(x,y) in enumerate(zip(p['pt'][i],p['pt'][j])) if x!=y),min(len(p['pt'][i]),len(p['pt'][j]))) for i,j in itertools.combinations(range(9),2)]
 assert actual==expected,(actual,expected)
 assert all(0<=x<len(p['key']['read']) for s in p['pt'] for x in s)
 # Every declared repeated donor coordinate must name the same character.
 seen={}
 for s,pr in zip(p['pt'],p['source_provenance']):
  assert len(s)==len(pr)
  for a,tag in zip(s,pr):
   if tag in seen:assert seen[tag]==a
   seen[tag]=a
 return True
def score(p):
 r=Old.score(p);r['H']=len(p['H']);r['passage_lengths']=[h['length'] for h in p['H']];return r
def run(stage,jobs):
 clock(stage+'_before');out=G/stage;out.mkdir(exist_ok=False);save('jobs.json',jobs,out);t=time.monotonic()
 with (out/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker743.cjs'),'run',str(out/'jobs.json'),str(out/'packets.jsonl'),str(min(time.time()+3500,START.timestamp()+12900))],check=True,env=env(),stdout=f,stderr=f,timeout=clock(stage+'_worker_before'))
 worker=time.monotonic()-t;seconds=collections.Counter();rows=[];parents={};trial=None;chars=0;nulls=0
 with (out/'rows.jsonl').open('w') as f:
  for p in stream(out/'packets.jsonl'):
   if p['trial']!=trial:parents={};trial=p['trial']
   t=time.monotonic()
   if p['control']:Old.nullcheck(p,parents[p['parent_id']]);nulls+=1;seconds['null_checks']+=time.monotonic()-t
   else:parents[p['id']]=p;sourcecheck(p);chars+=physical(p);seconds['physical_source']+=time.monotonic()-t
   t=time.monotonic();r=score(p);seconds['scoring']+=time.monotonic()-t;rows.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n')
 meta={'stage':stage,'blocks':len(jobs),'rows':len(rows),'worker_seconds':worker,'components':dict(seconds),'node_components':load(out/'packets.jsonl.TIMING.json'),'physical_characters':chars,'every_null_checked':nulls,'packets':pin(out/'packets.jsonl'),'rows_pin':pin(out/'rows.jsonl')};save(stage.upper()+'_RUN.json',meta);clock(stage+'_checkpoint');return rows,meta
def jobs(stage,n,cells,null_n=0,base=743100000):
 trials=balanced(base,n);return [{'trial':t,'stage':stage,'cells':list(BASES)+list(cells),'null':i<null_n} for i,t in enumerate(trials)]
def allocation(jobs):return {'trials':[q['trial'] for q in jobs],'null_trials':[q['trial'] for q in jobs if q['null']]}
def audit(stage,ids,cells):
 by={(r['trial'],r['id']):r for r in stream(G/stage/'rows.jsonl')};records=[];saved=[]
 for p in stream(G/stage/'packets.jsonl'):
  if p['trial'] not in ids:continue
  r=by[p['trial'],p['id']];H=Old.Slow.slow_detect(p['S']);assert H==p['H'];z=Old.Slow.slow_floors(p['S'],H)
  for f in (*C.FLOORS,'closure_status','triangle_failures'):assert z[f]==r[f],(f,z[f],r[f])
  hit,opp=Old.Slow.slow_lags(p['S']);assert hit==r['lag'] and opp==r['opportunities'];ind=Old.L.independent(p['S'],H);assert (ind['R'],ind['J'],ind['M'])==(r['R'],r['J'],r['M']);assert C.positions(p['S'])==r['raw']
  if not p['control']:sourcecheck(p)
  records.append({'trial':p['trial'],'id':p['id'],'H':len(H),'J':r['J']})
  if p['trial'] in ids[:8]:saved.append(p)
 js=[q for q in load(G/stage/'jobs.json') if q['trial'] in ids[:8]];dest=G/(stage+'_regenerated');dest.mkdir(exist_ok=False);save('jobs.json',js,dest)
 with (dest/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker743.cjs'),'run',str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(START.timestamp()+12900)],check=True,env=env(),stdout=f,stderr=f)
 regenerated=list(stream(dest/'packets.jsonl'));assert regenerated==saved
 return {'status':'PASS','slow_distinct_balanced_blocks':ids,'slow_packets':len(records),'records':records,'seed_regenerated_blocks':ids[:8],'seed_packets':len(saved),'all_sources_regenerated_and_tree_rechecked':True,'complete_canonical_packet_comparison':True}
def resamples(rows,cells,base=P):
 import numpy as np
 rows=[C.derive(r) for r in rows];idx=collections.defaultdict(dict)
 for r in rows:idx[r['trial']][r['id']]=r
 strata=collections.defaultdict(list)
 for t,v in idx.items():r=v[BASES[0]];strata[(r['language'],str(r['book']),tuple(sorted(v)))].append(t)
 fields=('S2','E8','J','R','M','joint','C5','E');keys=[a+'/'+f for a in order(cells) for f in fields];ts=sorted(idx);at={t:i for i,t in enumerate(ts)};mat=np.full((len(ts),len(keys)),np.nan)
 for i,t in enumerate(ts):
  for j,key in enumerate(keys):
   a,f=key.split('/');v=idx[t].get(a);value=v[f] if v else None
   if value is not None:mat[i,j]=value
 rng=np.random.default_rng(743090000);plan=np.empty((2000,len(ts)),np.int32);draws=[]
 for b in range(2000):
  chosen=[]
  for key,pool in sorted(strata.items()):chosen.extend(rng.choice(pool,len(pool),replace=True).tolist())
  plan[b]=[at[t] for t in chosen];v=mat[plan[b]];row=[]
  for j,key in enumerate(keys):
   f=key.split('/')[1];valid=v[:,j][np.isfinite(v[:,j])];row.append(float(np.median(valid)) if len(valid) and f in fields[:5] else float(np.mean(valid)) if len(valid) else np.nan)
  draws.append(row)
 arr=np.array(draws);summary={'seed':743090000,'draws':2000,'unit':'whole paired block, stratified by language/book/exact allocation incl common-null availability','columns':{k:{'lower95':float(np.nanquantile(arr[:,j],.025)) if np.isfinite(arr[:,j]).any() else None,'upper95':float(np.nanquantile(arr[:,j],.975)) if np.isfinite(arr[:,j]).any() else None} for j,k in enumerate(keys)}}
 save('BOOTSTRAP.json',summary,base);dest=G if base==P else base;np.save(dest/'resamples.npy',arr);np.save(dest/'resample_plan.npy',plan);return summary
def rebuild(rows,cells,state,alloc,empty):
 import numpy as np
 empty.mkdir(exist_ok=False);z=report(json.loads(json.dumps(rows)),cells,state,empty,allocation=alloc);b=resamples(json.loads(json.dumps(rows)),cells,empty)
 assert z==load(P/'TABLES.json') and b==load(P/'BOOTSTRAP.json') and (empty/'TABLES.md').read_bytes()==(P/'TABLES.md').read_bytes()
 assert np.array_equal(np.load(G/'resamples.npy'),np.load(empty/'resamples.npy'),equal_nan=True) and np.array_equal(np.load(G/'resample_plan.npy'),np.load(empty/'resample_plan.npy'))
 return {'status':'PASS','every_summary_table_canonical_JSON':True,'Markdown_bytes_identical':True,'all2000_draws_identical':True,'whole_block_draw_plan_identical':True,'empty_directory':str(empty.relative_to(ROOT))}
