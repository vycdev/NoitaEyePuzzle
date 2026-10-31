from common756 import *
from physical756 import verify,verify_null
from source756 import strict_source

def score(p):
 r=A.score(p);r['event']=event_metrics(p['S']);r['strict_R0']=p.get('strict_R0',False);r['source_inequalities']=p.get('source_inequalities',0)
 counts=[sum(s[t]==s[t+d]for s in p['S']for t in range(len(s)-d))for d in range(2,13)];odd=sum(counts[1::2]);even=sum(counts[::2]);r['gap_counts']=counts;r['Omega']=odd/(odd+even)if odd+even else None;r['CM_gates']=gates(r)
 u=graph(edges(p['H']));r['planted_edge_coverage']=sum(u.root(a)==u.root(b)for a,b in C.ES)/len(C.ES)
 r['map_kept']=any(h['i']==g['i']and h['j']==g['j']and h['other_start']-h['start']==g['other_start']-g['start']and min(h['start']+h['length'],g['start']+g['length'])-max(h['start'],g['start'])>=24 for h in p['H']for g in S.S.I['passages'])
 assert r['CM']==all(r['CM_gates'].values());return r

def validate(rows,expected=None,stage=None):
 seen=set();sources={}
 for r in rows:
  key=(r['trial'],r['id']);assert key not in seen;seen.add(key);assert r['trial']>=756000000
  assert r['id']==r['machine']+('_NULL'if r['control']else'')
  assert stage is None or r['stage']==stage
  if r['w']=='R0':assert r['strict_R0']and r['source_inequalities']==83
  v=A.derive(copy.deepcopy(r))
  for f in('CM','C5','joint','S2','E8','R','J','M'):assert v[f]==r[f]
  assert r['CM']==all(gates(r).values());assert sum(r['pair_returns'])==r['S2'];assert r['event']['positions']==[50,62,148,514,1152]
  k=(r['trial'],r['w']);assert k not in sources or sources[k]==r['source_hash'];sources[k]=r['source_hash']
 if expected is not None:assert seen==set(map(tuple,expected)),(len(seen),len(expected))
 return dict(status='PASS',rows=len(rows),allocation_checked=expected is not None)

def run(stage,base,n,arms,null_n=0,cap=1200,nomap=False):
 clock(stage+'_before');t0=time.monotonic();d=G/stage;d.mkdir(exist_ok=False);jobs=[];expected=[]
 with(d/'sources.jsonl').open('w')as f:
  for i,t in enumerate(balanced(base,n)):
   b=strict_source(t,nomap);q=dict(trial=t,stage=stage,machines=arms,null=i<null_n,source=b);jobs.append({k:v for k,v in q.items()if k!='source'});f.write(json.dumps(q,separators=(',',':'))+'\n')
   for a in arms:
    expected.append([t,a])
    if i<null_n:expected.append([t,a+'_NULL'])
 save('jobs.json',jobs,d);source_seconds=time.monotonic()-t0;run_node(P/'worker756.cjs',d/'sources.jsonl',d/'packets.jsonl',max(1,cap-source_seconds));rows=[];chars=nullchars=0;parents={}
 with(d/'rows.jsonl').open('w')as f:
  for p in stream(d/'packets.jsonl'):
   if not p['control']:chars+=verify(p);parents[p['trial'],p['id']]=p
   else:nullchars+=verify_null(p,parents[p['trial'],p['parent_id']])
   r=score(p);rows.append(r);f.write(json.dumps(r,separators=(',',':'))+'\n')
 validate(rows,expected,stage);save('expected.json',expected,d);meta=dict(status='PASS',blocks=n,arms=arms,rows=len(rows),source_seconds=source_seconds,seconds=time.monotonic()-t0,physical_characters=chars,null_channel_characters=nullchars,packets_sha256=sha(d/'packets.jsonl'),rows_sha256=sha(d/'rows.jsonl'));save(stage.upper()+'_RUN.json',meta);clock(stage+'_checkpoint');return rows,meta

def boot(vals,tags):
 a=np.array([float('nan')if x is None else x for x in vals]);rr=np.random.default_rng(756090000);strata={}
 for i,t in enumerate(tags):strata.setdefault(tuple(t),[]).append(i)
 ix=np.concatenate([rr.choice(g,(2000,len(g)),replace=True)for g in strata.values()],axis=1)
 if np.all(np.isnan(a)):return dict(median=None,whole_block95=None)
 y=np.nanmedian(a[ix],axis=1);return dict(median=float(np.nanmedian(a)),whole_block95=np.quantile(y,[.025,.975]).tolist())

def tables(rows):
 out={}
 for id in dict.fromkeys(r['id']for r in rows):
  for lang in('all','en','fi'):
   v=sorted([r for r in rows if r['id']==id and(lang=='all'or r['language']==lang)],key=lambda r:r['trial'])
   if not v:continue
   tags=[(r['language'],r['book']['book'])for r in v];z=dict(n=len(v))
   for f in('S2','E8','R','J','M','Omega'):z[f]=boot([r[f]for r in v],tags)
   z['bins']=[boot([sum(r['lag'][lo-1:hi])for r in v],tags)for lo,hi in BINS];z['event_bins']=[boot([r['event']['bins'][k]for r in v],tags)for k in range(5)];z['event_E8']=boot([r['event']['E8']for r in v],tags)
   z['floors']={f:dict(median=boot([r[f]for r in v],tags),count=sum(gates(r)[f]for r in v),exact95=cp(sum(gates(r)[f]for r in v),len(v)))for f in FLOORS}
   for f in('joint','CM','C5','mask_exact','overshoot_T'):
    k=sum(r[f]for r in v);z[f]=dict(count=k,n=len(v),rate=k/len(v),exact95=cp(k,len(v)))
   z['doubles']=sum(r['doubles']for r in v);z['map_detected']=sum(r['map_kept']for r in v);z['runs13']=dict(blocks=sum(r['runs13']>0 for r in v),runs=sum(r['runs13']for r in v));out[id+'/'+lang]=z
 return out

def markdown(z):
 out=['|Arm/scope|n|S2|E8|Five bins|J|five floors|joint|CM [exact95]|','|---|---:|---:|---:|---|---:|---|---:|---|']
 for k,v in z.items():out.append('|'+ '|'.join(map(str,[k,v['n'],v['S2']['median'],v['E8']['median'],[b['median']for b in v['bins']],v['J']['median'],[v['floors'][f]['count']for f in FLOORS],v['joint']['count'],str(v['CM']['count'])+' '+str(v['CM']['exact95'])]))+'|')
 return'\n'.join(out)+'\n'
