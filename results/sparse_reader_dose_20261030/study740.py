"""Sealed producer, all-original physical/null checks, reducers and rebuild. No Eye loader."""
import sys
sys.dont_write_bytecode=True
from common740 import *
import subprocess,itertools
OLD=ROOT/'results/r63_held_out_card_20261030';sys.path.insert(0,str(OLD))
import study644 as L
import audit611 as Slow
from physical740 import verify as physical

def env():
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='740000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));return e

def balanced(base,n):
 en=[t for t in range(base,base+3*n+30) if t%9<3];fi=[t for t in range(base,base+3*n+30) if t%9>=3]
 return [x for ab in zip(en[:n//2],fi[:n//2]) for x in ab]
def graph_sizes(S,H):
 offsets=[];n=0
 for s in S:offsets.append(n);n+=len(s)
 parent=list(range(n))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for h in H:
  for j in range(h['length']):parent[root(offsets[h['i']]+h['start']+j)]=root(offsets[h['j']]+h['other_start']+j)
 return sorted(v for v in collections.Counter(root(x) for x in range(n)).values() if v>1)
def runs(S):
 lens=[]
 for a,b in itertools.combinations(S,2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)));run=0
  for g in range(1,66):
   hit=g<=64 and 0<d<min(len(a),len(b)) and d+g<min(len(a),len(b)) and a[d+g]==b[d+g]
   if hit:run+=1
   elif run:lens.append(run);run=0
 return lens

def score(p):
 old=L.score(p);raw=literal(p['S']);assert raw==positions(p['S'])
 r={k:old[k] for k in (*FLOORS,'closure_status','triangle_failures','doubles')};r.update(trial=p['trial'],id=p['id'],language=p['language'],book=p['book']['id'],lag=old['lag_counts'],opportunities=old['opportunities'],raw=raw,component_sizes=graph_sizes(p['S'],p['H']),opening=opening(p['S']))
 rs=runs(p['S']);r.update(Lmax=max(rs,default=0),runs13=sum(x>=13 for x in rs),mask_exact=''.join('1' if x==y else '0' for x,y in zip(p['S'][0][:49],p['S'][1][:49]))=='1'*24+'0'*4+'1'*4+'0'*4+'1'*13)
 r=derive(r);assert (r['S2'],r['E8'],r['J'],r['C5'],r['Lmax'],r['mask_exact'])==(old['S2'],old['E8'],old['J'],old['group_corner'],old['Lmax'],old['mask_exact']);return r

def nullcheck(p,parent):
 receipt=p['null_receipt'];perm=receipt['P'];assert sorted(perm)==list(range(83))
 for i,(a,b) in enumerate(zip(parent['S'],p['S'])):
  assert len(a)==len(b) and collections.Counter(a)==collections.Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
  ends=[]
  for j,c in enumerate(parent['S']):
   if i==j:continue
   n=next((k for k,(x,y) in enumerate(zip(a,c)) if x!=y),min(len(a),len(c)));ends.append(n)
   bn=next((k for k,(x,y) in enumerate(zip(b,p['S'][j])) if x!=y),min(len(b),len(p['S'][j])));assert bn==n
  end=max(ends);assert a[:end+1]==b[:end+1]
 for h in parent['H']:
  for i,at in ((h['i'],h['start']),(h['j'],h['other_start'])):assert p['S'][i][at:at+h['length']]==[perm[x] for x in parent['S'][i][at:at+h['length']]]

def worker(stage,jobs):
 out=G/stage;out.mkdir(exist_ok=False);save('jobs.json',jobs,out);t=time.monotonic()
 with (out/'worker.log').open('w') as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker740.cjs'),str(out/'jobs.json'),str(out/'packets.jsonl'),str(min(START.timestamp()+14400-1500,time.time()+6600))],check=True,env=env(),stdout=log,stderr=log,timeout=clock(stage+'_worker_before'))
 return out,time.monotonic()-t

def generate(stage,n=1024,dose_n=1024,drop=()):
 clock(stage+'_before');base=740100000 if stage=='pilot' else 740200000
 jobs=[{'trial':t,'stage':stage,'null':i<(32 if stage=='pilot' else 512),'arms':[a for a in ARMS if a not in drop and (a not in DOSES[1:] or i<dose_n)]} for i,t in enumerate(balanced(base,n))]
 out,wsec=worker(stage,jobs);rs=[];parents={};trial=None;chars=0;nulls=0;s=time.monotonic();components=collections.Counter()
 with (out/'rows.jsonl').open('w') as f:
  for p in stream(out/'packets.jsonl'):
   t=time.monotonic()
   if trial!=p['trial']:trial=p['trial'];parents={}
   if p['control']:nullcheck(p,parents[p['parent_id']]);nulls+=1;components['null_check']+=time.monotonic()-t
   else:parents[p['id']]=p;chars+=physical(p);components['independent_physical']+=time.monotonic()-t
   t=time.monotonic();r=score(p);components['score_all_counters']+=time.monotonic()-t;rs.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n')
 receipt={'n_blocks':n,'dose_blocks':dose_n,'drop':list(drop),'packets':len(rs),'worker_seconds':wsec,'score_physical_null_seconds':time.monotonic()-s,'components_seconds':dict(components),'independent_physical_characters':chars,'nulls':nulls,'packets_pin':pin(out/'packets.jsonl'),'rows_pin':pin(out/'rows.jsonl')};save(stage.upper()+'_RUN.json',receipt);clock(stage+'_generation_checkpoint');return rs,receipt

def audit(stage,ids):
 clock(stage+'_slow_audit_before');by={(r['trial'],r['id']):r for r in stream(G/stage/'rows.jsonl')};records=[];saved=[]
 for p in stream(G/stage/'packets.jsonl'):
  if p['trial'] not in ids:continue
  r=by[p['trial'],p['id']];H=Slow.slow_detect(p['S']);assert H==p['H'];z=Slow.slow_floors(p['S'],H)
  for f in (*FLOORS,'closure_status','triangle_failures'):assert z[f]==r[f],(f,z[f],r[f])
  hit,opp=Slow.slow_lags(p['S']);assert hit==r['lag'] and opp==r['opportunities']
  independent=L.independent(p['S'],H);assert (independent['R'],independent['J'],independent['M'])==(r['R'],r['J'],r['M'])
  assert positions(p['S'])==r['raw'];records.append({'trial':p['trial'],'id':p['id'],'H':len(H),'C5':r['C5']})
  if p['trial'] in ids[:8]:saved.append(p)
 jobs=[q for q in load(G/stage/'jobs.json') if q['trial'] in ids[:8]];out,sec=worker(stage+'_seed_replay',jobs);assert list(stream(out/'packets.jsonl'))==saved
 return {'status':'PASS','distinct_balanced_all_role_blocks':ids,'slow_packets':len(records),'records':records,'regenerated_blocks':ids[:8],'regenerated_packets':len(saved),'full_packet_objects_equal':True,'replay_seconds':sec}

def resamples(rows,base=P):
 import numpy as np
 idx=collections.defaultdict(dict)
 for r in rows:idx[r['trial']][r['id']]=r
 strata=collections.defaultdict(list)
 for t,v in idx.items():
  k=v['K0'];strata[(k['language'],k['book'],'K0_NULL' in v,tuple(sorted(v)))].append(t)
 fields=('Omega','S2','E8','J','R','M','joint','C5','Q','E');keys=[a+'/'+f for a in ORDER for f in fields];rng=np.random.default_rng(740090000);draws=[]
 ts=sorted(idx);at={t:i for i,t in enumerate(ts)};mat=np.full((len(ts),len(keys)),np.nan)
 for i,t in enumerate(ts):
  for j,key in enumerate(keys):
   a,f=key.split('/');v=idx[t].get(a);x=v[f] if v else None
   if x is not None:mat[i,j]=x
 plan=np.empty((2000,len(ts)),dtype=np.int32)
 for b in range(2000):
  chosen=[]
  for key,pool in sorted(strata.items()):chosen.extend(rng.choice(pool,len(pool),replace=True).tolist())
  plan[b]=[at[t] for t in chosen];v=mat[plan[b]];row=[]
  for j,key in enumerate(keys):
   f=key.split('/')[1];valid=v[:,j][np.isfinite(v[:,j])];row.append(float(np.median(valid)) if f in ('Omega','S2','E8','J','R','M') and len(valid) else float(np.mean(valid)) if len(valid) else np.nan)
  draws.append(row)
 arr=np.array(draws);result={'seed':740090000,'replicates':2000,'unit':'paired whole source/key block; stratified by language,book,null availability and exact arm allocation','strata':{str(k):len(v) for k,v in sorted(strata.items())},'columns':{k:{'lower95':float(np.nanquantile(arr[:,j],.025)) if np.isfinite(arr[:,j]).any() else None,'upper95':float(np.nanquantile(arr[:,j],.975)) if np.isfinite(arr[:,j]).any() else None,'undefined_draws':int(np.isnan(arr[:,j]).sum())} for j,k in enumerate(keys)}}
 save('BOOTSTRAP.json',result,base);dest=G if base==P else base;np.save(dest/'resamples.npy',arr);np.save(dest/'resample_plan.npy',plan);return result

def rebuild(rows,primitives,empty):
 empty.mkdir(exist_ok=False);z=report(json.loads(json.dumps(rows)),primitives,empty);bs=resamples([derive(r) for r in json.loads(json.dumps(rows))],empty)
 assert z==load(P/'TABLES.json') and (empty/'TABLES.md').read_bytes()==(P/'TABLES.md').read_bytes() and bs==load(P/'BOOTSTRAP.json')
 import numpy as np
 assert np.array_equal(np.load(G/'resamples.npy'),np.load(empty/'resamples.npy'),equal_nan=True) and np.array_equal(np.load(G/'resample_plan.npy'),np.load(empty/'resample_plan.npy'))
 return {'status':'PASS','empty_directory':str(empty),'canonical_JSON_equal':True,'Markdown_bytes_equal':True,'all_2000_draws_exact':True,'plan_exact':True,'note':'Every table is a renderer of TABLES.json; prose uses only sealed table fields. Slow independent physical/detector/floor/gap/graph checks are separate.'}
