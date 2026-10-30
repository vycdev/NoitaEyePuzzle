from common735 import *
import sys,subprocess,itertools
# Reuse the pinned scientific source/graph definitions, not any target arrays or fits.
OLD=ROOT/'results/r63_held_out_card_20261030';sys.path.insert(0,str(OLD))
import study644 as L
import audit611 as Slow
from second599 import verify as physical

def env():
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='735000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));return e

def balanced(base,n):
 # Equal language counts; rotate through3 EN and6 FI books as closely as possible.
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

def score(p):
 # Frozen632/644 graph and floor law; task-owned exact within-body and component reducer.
 old=L.score(p);raw=literal(p['S']);assert raw==positions(p['S'])
 r={k:old[k] for k in (*FLOORS,'closure_status','triangle_failures','doubles')};r.update(trial=p['trial'],id=p['id'],language=p['language'],book=p['book']['id'],lag=old['lag_counts'],opportunities=old['opportunities'],raw=raw,component_sizes=graph_sizes(p['S'],p['H']),opening=opening(p['S']))
 r=derive(r);assert (r['S2'],r['E8'],r['J'],r['C5'])==(old['S2'],old['E8'],old['J'],old['group_corner']);return r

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
 with (out/'worker.log').open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker735.cjs'),str(out/'jobs.json'),str(out/'packets.jsonl'),str(START.timestamp()+14400-1500)],check=True,env=env(),stdout=log,stderr=log,timeout=clock(stage+'_worker_before'))
 return out,time.monotonic()-t

def generate(stage,n):
 clock('stage4_'+stage+'_before');jobs=[{'trial':t,'stage':stage,'null':i<(32 if stage=='pilot' else 512)} for i,t in enumerate(balanced(735100000 if stage=='pilot' else 735200000,n))];out,wsec=worker(stage,jobs);rs=[];parents={};trial=None;chars=0;nulls=0;s=time.monotonic()
 with (out/'rows.jsonl').open('w') as f:
  for p in stream(out/'packets.jsonl'):
   if trial!=p['trial']:trial=p['trial'];parents={}
   if p['control']:nullcheck(p,parents[p['parent_id']]);nulls+=1
   else:parents[p['id']]=p;chars+=physical(p)
   r=score(p);rs.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n')
 receipt={'n_blocks':n,'packets':len(rs),'worker_seconds':wsec,'score_physical_null_seconds':time.monotonic()-s,'independent_physical_characters':chars,'nulls':nulls,'packets_pin':pin(out/'packets.jsonl'),'rows_pin':pin(out/'rows.jsonl')};save(stage.upper()+'_RUN.json',receipt);clock('stage4_'+stage+'_checkpoint');return rs,receipt

def audit(stage,ids):
 rs=list(stream(G/stage/'rows.jsonl'));by={(r['trial'],r['id']):r for r in rs};n=0;chars=0;records=[];saved=[]
 for p in stream(G/stage/'packets.jsonl'):
  if p['trial'] not in ids:continue
  r=by[p['trial'],p['id']];H=Slow.slow_detect(p['S']);assert H==p['H'];z=Slow.slow_floors(p['S'],H)
  for f in (*FLOORS,'closure_status','triangle_failures'):assert z[f]==r[f],(f,z[f],r[f])
  hit,opp=Slow.slow_lags(p['S']);assert hit==r['lag'] and opp==r['opportunities']
  independent=L.independent(p['S'],H);assert (independent['R'],independent['J'],independent['M'])==(r['R'],r['J'],r['M'])
  raw=positions(p['S']);assert raw==r['raw'];records.append({'trial':p['trial'],'id':p['id'],'H':len(H),'C5':r['C5']});n+=1
  if p['trial'] in ids[:8]:saved.append(p)
 jobs=[q for q in load(G/stage/'jobs.json') if q['trial'] in ids[:8]];out,sec=worker(stage+'_seed_replay',jobs);replayed=list(stream(out/'packets.jsonl'));assert replayed==saved
 return {'status':'PASS','distinct_all_role_blocks':ids,'slow_packets':n,'records':records,'regenerated_blocks':ids[:8],'regenerated_packets':len(replayed),'full_packet_objects_equal':True,'replay_seconds':sec}

def resamples(rows,base=P):
 import numpy as np
 # Whole-block paired resampling, stratified by book/language/null availability.
 idx=collections.defaultdict(dict)
 for r in rows:idx[r['trial']][r['id']]=r
 strata=collections.defaultdict(list)
 for t,v in idx.items():
  k=v['K0'];strata[(k['language'],k['book'],'K0_NULL' in v)].append(t)
 fields=('Omega','S2','E8','J','joint','C5','Q','E');keys=[a+'/'+f for a in ORDER for f in fields];rng=np.random.default_rng(735090000);draws=[]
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
   f=key.split('/')[1];valid=v[:,j][np.isfinite(v[:,j])];row.append(float(np.median(valid)) if f in ('Omega','S2','E8','J') and len(valid) else float(np.mean(valid)) if len(valid) else np.nan)
  draws.append(row)
 arr=np.array(draws);result={'seed':735090000,'replicates':2000,'strata':{str(k):len(v) for k,v in sorted(strata.items())},'columns':{k:{'lower95':float(np.nanquantile(arr[:,j],.025)) if np.isfinite(arr[:,j]).any() else None,'upper95':float(np.nanquantile(arr[:,j],.975)) if np.isfinite(arr[:,j]).any() else None,'undefined_draws':int(np.isnan(arr[:,j]).sum())} for j,k in enumerate(keys)}}
 save('BOOTSTRAP.json',result,base);np.save(G/('resamples.npy' if base==P else 'rebuild_resamples.npy'),arr);np.save(G/('resample_plan.npy' if base==P else 'rebuild_plan.npy'),plan);return result

def run():
 clock('stage4_before');stage_start=time.monotonic()-max(0,time.time()-datetime.datetime.fromisoformat('2026-10-30T15:34:31.963221+00:00').timestamp());tab=load(P/'CENSUS_TABLES.json');assert tab['644/R_6_3/all/all']['raw']['band']['OUT'];assert load(P/'LEGALITY.json')['status']=='PASS'
 rows,pilot=generate('pilot',32);ids=[q['trial'] for q in load(G/'pilot/jobs.json')];pa=audit('pilot',ids[:16]);save('PILOT_VALIDATION.json',pa)
 elapsed=time.monotonic()-stage_start;estimate=(pilot['worker_seconds']+pilot['score_physical_null_seconds'])*2 # pilot includes own nulls on every block; conservative for main
 available=min(4800-elapsed,clock('stage4_forecast_before'))
 forecasts={str(n):estimate*n/32+600+elapsed for n in (2048,1024)}
 # Include full pilot audit/seed replay extrapolation by physical+score cost already paid per original in generate; slow16/replay8 remain fixed allowances.
 choices=[n for n in (2048,1024) if forecasts[str(n)]<=min(4800,available+elapsed)]
 save('FRESH_PILOT.json',{'complete_blocks':32,'elapsed_seconds_including_audit':elapsed,'production_score_physical_double_per32':estimate,'forecasts_including_pilot_and600reserve':forecasts,'available_seconds':available,'chosen':choices[0] if choices else None,'pilot_all_roles_audited':pa})
 if not choices:raise TimeoutError('complete32 pilot forecast cannot fit minimum1024 within frozen Stage4 cap')
 n=choices[0]
 from controls735 import powercheck
 power=powercheck(n,200);save('POWER.json',power)
 if power['lower95_min']<.8:
  save('STAGE4_STOP.json',{'verdict':'UNPOWERED','power':power});return
 clock('stage4_power_checkpoint');assert time.monotonic()-stage_start<4800
 save('MAIN_FREEZE.json',{'n':n,'null_blocks':512,'power':pin(P/'POWER.json'),'pilot':pin(P/'FRESH_PILOT.json'),'law':pin(P/'THEORY.md'),'row_order':list(ORDER)})
 rs,receipt=generate('main',n);flags={'controls_pass':True,'pilot_separates':True,'powered':True,'no_arm_proof':False};write_final(rs,flags);resamples(rs)
 ids=[q['trial'] for q in load(G/'main/jobs.json')][:16];validation=audit('main',ids);save('VALIDATION.json',validation)
 empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);write_final(list(stream(G/'main/rows.jsonl')),flags,base=empty);assert load(empty/'STAGE4.json')==load(P/'STAGE4.json') and (empty/'STAGE4.md').read_bytes()==(P/'STAGE4.md').read_bytes();assert resamples(list(stream(G/'main/rows.jsonl')),empty)==load(P/'BOOTSTRAP.json')
 import numpy as np
 assert np.array_equal(np.load(G/'resamples.npy'),np.load(G/'rebuild_resamples.npy'),equal_nan=True) and np.array_equal(np.load(G/'resample_plan.npy'),np.load(G/'rebuild_plan.npy'))
 save('REBUILD.json',{'status':'PASS','empty_directory':str(empty),'tables':'canonical JSON and byte-exact Markdown','resamples':2000,'all_2000_draws_equal':True,'independence':'separate report invocation from serialized rows; later independent rebuild735.py additionally reconstructs reductions and resamples without production finalizer.'})
 clock('stage4_checkpoint');assert time.monotonic()-stage_start<=4800,'stage4 time limit'
if __name__=='__main__':run()
