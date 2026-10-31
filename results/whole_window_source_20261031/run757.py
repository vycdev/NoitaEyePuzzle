import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from reduce757 import *
from stage2757 import wholecheck

def sourcecheck(p):
 assert list(map(len,p['pt']))==L
 for i,j in itertools.combinations(range(9),2):assert Counters.lcp(p['pt'][i],p['pt'][j])==fork(i,j)
 if p['law'] not in ('BASELINE','UNIFORM','RECORD_SLOTS'):wholecheck(dict(pt=p['pt'],provenance=p['source_provenance'],plan=p['source_plan']))
 seen={}
 for s,prov in zip(p['pt'],p['source_provenance']):
  for a,t in zip(s,prov):assert t not in seen or seen[t]==a;seen[t]=a

def run(stage,n,cells,base,null_n=0,baseline=('K0','IRREG_R6_3'),cap=1200):
 clock(stage+'_before');start=time.monotonic();out=G/stage;out.mkdir(exist_ok=False);ts=balanced(base,n);original_cells=list(cells);lawids=list(dict.fromkeys(a.split('__')[0] for a in cells));illegal=[]
 if lawids:
  save('source_jobs.json',[dict(trial=t,laws=lawids) for t in ts],out)
  node(P/'laws757.cjs',[out/'source_jobs.json',out/'source_cache.jsonl'],out/'source_worker.log',cap-30)
  cache_rows=list(stream(out/'source_cache.jsonl'));illegal=sorted({s['law'] for s in cache_rows if s.get('status')=='ILLEGAL_SOURCE'});cells=[a for a in cells if a.split('__')[0] not in illegal]
  for s in cache_rows:
   if not s.get('status'):wholecheck(s)
  save('SOURCE_LEGALITY.json',dict(status='PASS',guard=20000,failed_settings=illegal,whole_sources_checked=sum(not s.get('status') for s in cache_rows),rule='A setting whose source guard fails on any required fresh block is ILLEGAL_SOURCE for this stage; no source or key is redrawn, and all its cells are omitted before cipher generation.'),out)
  os.environ['SOURCE757_CACHE']=str(out/'source_cache.jsonl')
 ids=['BASELINE__'+m for m in baseline]+list(cells);jobs=[]
 for i,t in enumerate(ts):
  if stage=='main':
   jobs.append(dict(trial=t,stage=stage,cells=['BASELINE__'+m for m in baseline],null=False))
   jobs.append(dict(trial=t,stage=stage,cells=list(cells),null=i<null_n))
  else:jobs.append(dict(trial=t,stage=stage,cells=ids,null=i<null_n))
 save('jobs.json',jobs,out)
 node(P/'worker757.cjs',[out/'jobs.json',out/'packets.jsonl',min(time.time()+cap-30,STOP)],out/'worker.log',cap)
 os.environ.pop('SOURCE757_CACHE',None)
 worker=time.monotonic()-start;rows=[];expected={};chars=0;nulls=0;parents={};last=None;times=collections.Counter()
 with (out/'rows.jsonl').open('w') as f:
  for p in stream(out/'packets.jsonl'):
   assert time.monotonic()-start<cap
   if p['trial']!=last:parents={};last=p['trial']
   at=time.monotonic()
   if p['control']:
    parent=parents[p['parent_id']];nullcheck(p,parent);nulls+=1;p['source_hash']=parent['source_hash'];p['parent_keyhash']=objsha(parent['key'])
   else:sourcecheck(p);chars+=physical(p);parents[p['id']]=p
   times['physical_source_null']+=time.monotonic()-at;at=time.monotonic();r=score(p);times['score']+=time.monotonic()-at;expected[r['trial'],r['id']]=[r['source_hash'],r['key_hash'],r['stage']];rows.append(r);f.write(canon(r)+'\n')
 assert len(rows)==n*len(ids)+null_n*(len(cells) if stage=='main' else len(ids))
 validate(rows,expected,stage);save('expected.json',[[t,a,*v] for (t,a),v in expected.items()],out);meta=dict(status='PASS',n=n,ids=ids,illegal_source_settings=illegal,requested_cells=original_cells,rows=len(rows),worker_seconds=worker,components=dict(times),seconds=time.monotonic()-start,independent_physical_characters=chars,every_null_checked=nulls,packets_sha256=sha(out/'packets.jsonl'),rows_sha256=sha(out/'rows.jsonl'));save(stage.upper()+'_CHECKPOINT.json',meta);clock(stage+'_checkpoint');return rows,meta

def audit(stage):
 clock(stage+'_validation_before');out=G/stage;jobs=load(out/'jobs.json');ids=list(dict.fromkeys(q['trial'] for q in jobs))[:16];replayids=ids[:8];by={(r['trial'],r['id']):r for r in stream(out/'rows.jsonl')};records=[];old={}
 slowfloor=extracted(G/'pinned745/generated/closure/audit611.py','slow_floors',dict(collections=collections,T=type('Floors',(),dict(FLOORS=FLOORS))))
 slowlags=extracted(G/'pinned745/generated/closure/audit611.py','slow_lags',{})
 for p in stream(out/'packets.jsonl'):
  if p['trial'] in replayids:old[p['trial'],p['id']]=objsha(p)
  if p['trial'] not in ids:continue
  H=Slow.slow_detect(p['S']);assert H==p['H'];r=by[p['trial'],p['id']];z=slowfloor(p['S'],H)
  for f in (*FLOORS,'closure_status','triangle_failures'):assert z[f]==r[f],(f,z[f],r[f])
  hit,opp=slowlags(p['S']);assert hit==r['lag'] and opp==r['opportunities'];cs=components_bfs(H);assert (sum(map(len,cs)),len(cs),sum(len(c)-1 for c in cs))==(r['R'],r['J'],r['M']);assert rigid_independent(cs)==(r['rigid_run_count'],r['longest_run']);records.append([p['trial'],p['id']])
 rep=G/(stage+'_seed_replay');rep.mkdir(exist_ok=False);save('jobs.json',[q for q in jobs if q['trial'] in replayids],rep);node(P/'worker757.cjs',[rep/'jobs.json',rep/'packets.jsonl',time.time()+600],rep/'worker.log',600);new={(p['trial'],p['id']):objsha(p) for p in stream(rep/'packets.jsonl')};assert old==new
 z=dict(status='PASS',slow_balanced_blocks=ids,slow_packets=len(records),RJM_BFS_and_rigid_runs_exact=True,detector_and_floors_independent=True,seed_replay_balanced_blocks=replayids,whole_object_hashes_equal=len(new),records=records);save(stage.upper()+'_VALIDATION.json',z);clock(stage+'_validation_checkpoint');return z
