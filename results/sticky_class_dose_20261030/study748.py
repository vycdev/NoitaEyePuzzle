from common748 import *
import subprocess
from physical748 import verify as physical,codec as independent_codec
import slow748 as Slow
def nullcheck(p,parent):
 S,T=parent['S'],p['S'];perm=p['null_receipt']['P'];assert sorted(perm)==list(range(83))
 for i,(s,t) in enumerate(zip(S,T)):
  assert collections.Counter(s)==collections.Counter(t) and all(x!=y for x,y in zip(t,t[1:]))
  for j in range(i):
   lcp=lambda a,b:next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
   assert lcp(s,S[j])==lcp(t,T[j])
  assert s[:OPEN[i]+1]==t[:OPEN[i]+1]
 for h in parent['H']:
  for body,at in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert T[body][at:at+h['length']]==[perm[x] for x in S[body][at:at+h['length']]]
 # The inherited null is an output-space residual-position randomization, not
 # a legal key of the original cipher. Certify its invertible physical composite
 # codec by an independently constructed occurrence permutation per body.
 chars=0
 for pt,s,t in zip(parent['pt'],S,T):
  pos=collections.defaultdict(collections.deque)
  for j,x in enumerate(s):pos[x].append(j)
  transport=[pos[x].popleft() for x in t];assert sorted(transport)==list(range(len(s)))
  recovered=[None]*len(s)
  for j,k in enumerate(transport):recovered[k]=t[j]
  decoded=independent_codec(parent['key'],recovered,True)['out'];assert decoded==pt
  encrypted=independent_codec(parent['key'],decoded)['out'];assert [encrypted[k] for k in transport]==t;chars+=len(t)
 return chars
def jobs(stage,n,arms,null_n,base):return [dict(trial=t,stage=stage,arms=arms,null=i<null_n) for i,t in enumerate(balanced(base,n))]
def worker(stage,js,cap):
 out=G/stage;out.mkdir(exist_ok=False);save('jobs.json',js,out);t=clock(stage+'_before');deadline=min(time.time()+cap,START.timestamp()+12900)
 with (out/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'machine748.cjs'),'run',str(out/'jobs.json'),str(out/'packets.jsonl'),str(deadline)],check=True,env=env(),stdout=f,stderr=f,timeout=max(1,deadline-time.time()))
 worker_seconds=time.monotonic()-t;rs=[];parents={};trial=None;chars=nc=0;components=collections.Counter()
 with (out/'rows.jsonl').open('w') as f:
  for p in stream(out/'packets.jsonl'):
   if p['trial']!=trial:parents={};trial=p['trial']
   now=time.monotonic()
   if p['control']:nc+=nullcheck(p,parents[p['parent_id']])
   else:
    parents[p['id']]=p;chars+=physical(p)
    assert len({hashlib.sha256(canonical(x['pt']).encode()).hexdigest() for x in parents.values()})==1
    assert p['guards']==p['selected_guards']==0
   components['physical']+=time.monotonic()-now;now=time.monotonic();r=score(p);rs.append(r);f.write(canonical(r)+'\n');components['scoring']+=time.monotonic()-now
 validate(rs,js);meta=dict(stage=stage,blocks=len(js),rows=len(rs),worker_seconds=worker_seconds,seconds=time.monotonic()-t,components=dict(components),original_physical_characters=chars,null_composite_physical_characters=nc,null_codec_scope='Independent inverse occurrence transport + parent physical cipher; does not assert null ciphertext has a legal original-family key',packets=pin(out/'packets.jsonl'),rows_pin=pin(out/'rows.jsonl'));save(stage.upper()+'_RUN.json',meta);clock(stage+'_checkpoint');assert meta['seconds']<cap
 return rs,meta
def audit(stage,ids):
 clock(stage+'_audit_before');rr={(r['trial'],r['id']):r for r in stream(G/stage/'rows.jsonl')};expected=[];records=[]
 for p in stream(G/stage/'packets.jsonl'):
  if p['trial'] not in ids:continue
  r=rr[p['trial'],p['id']];h=Slow.slow_detect(p['S']);assert h==p['H'];f=Slow.slow_floors(p['S'],h)
  for k in (*FLOORS,'closure_status','triangle_failures'):assert f[k]==r[k],(k,f[k],r[k])
  hit,opp=Slow.slow_lags(p['S']);assert hit==r['lag_counts'] and opp==r['opportunities'];assert literal(p['S'])==r['raw'];assert I.bfs(I.passages(p['S'],h))==I.union(I.passages(p['S'],h));assert I.discover(p['S'])==h
  records.append(dict(trial=p['trial'],id=p['id'],H=len(h),J=r['J']))
  if p['trial'] in ids[:8]:expected.append(p)
 js=[q for q in load(G/stage/'jobs.json') if q['trial'] in ids[:8]];dest=G/(stage+'_seed_replay');dest.mkdir(exist_ok=False);save('jobs.json',js,dest)
 with (dest/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'machine748.cjs'),'run',str(dest/'jobs.json'),str(dest/'packets.jsonl'),str(START.timestamp()+12900)],env=env(),check=True,stdout=f,stderr=f)
 actual=list(stream(dest/'packets.jsonl'));assert actual==expected;clock(stage+'_audit_checkpoint');return dict(status='PASS',balanced_distinct_blocks=ids,records=records,slow_packets=len(records),seed_blocks=ids[:8],seed_packets=len(actual),object_hashes=[hashlib.sha256(canonical(p).encode()).hexdigest() for p in actual],all_objects_canonical_identical=True)
def resamples(rows,arms,base=P,tag='BOOTSTRAP'):
 import numpy as np
 idx=collections.defaultdict(dict)
 for r in rows:idx[r['trial']][r['id']]=r
 strata=collections.defaultdict(list)
 for t,v in idx.items():r=v['K0'];strata[(r['language'],str(r['book']),tuple(sorted(v)))].append(t)
 roles=arms+[a+'_NULL' for a in arms if any(r['id']==a+'_NULL' for r in rows)];fields=['total','total64','removed_total','removed_total64','Omega','S2','E8','R','J','M','C5','E','joint',*FLOORS,*['bin'+str(i) for i in range(5)]]
 columns=[a+'/'+f for a in roles for f in fields]+[a+'/paired_J' for a in arms if a!='K0'];ts=sorted(idx);at={t:i for i,t in enumerate(ts)};mat=np.full((len(ts),len(columns)),np.nan)
 for i,t in enumerate(ts):
  for j,c in enumerate(columns):
   a,f=c.split('/');r=idx[t].get(a)
   if r is None:continue
   value=r['J']-idx[t]['K0']['J'] if f=='paired_J' else r['occupancy'][int(f[-1])] if f.startswith('bin') else r[f]
   if value is not None:mat[i,j]=value
 rng=np.random.default_rng(748090000);plan=np.empty((2000,len(ts)),np.int32);draws=[]
 for b in range(2000):
  chosen=[int(t) for key,pool in sorted(strata.items()) for t in rng.choice(pool,len(pool),replace=True)];plan[b]=[at[t] for t in chosen];v=mat[plan[b]];res=[]
  for j,c in enumerate(columns):
   x=v[:,j];x=x[np.isfinite(x)];f=c.split('/')[1];res.append(float(np.mean(x)) if len(x) and f in ('C5','E','joint','total','total64','removed_total','removed_total64') else float(np.median(x)) if len(x) else np.nan)
  draws.append(res)
 arr=np.array(draws);z=dict(seed=748090000,draws=2000,unit='whole paired source/key block stratified by language/book/exact allocation',columns={c:dict(lower95=float(np.nanquantile(arr[:,j],.025)) if np.isfinite(arr[:,j]).any() else None,upper95=float(np.nanquantile(arr[:,j],.975)) if np.isfinite(arr[:,j]).any() else None) for j,c in enumerate(columns)})
 save(tag+'.json',z,base);np.save(base/('resamples.npy') if base!=P else G/'resamples.npy',arr);np.save(base/'resample_plan.npy' if base!=P else G/'resample_plan.npy',plan);return z
