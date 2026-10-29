import os,sys,json,hashlib,math,subprocess,time,datetime,collections,itertools
from pathlib import Path
from instrument import gather,scatter
from detector_audit import fast,prefix
from counts import check
from floors import evaluate,scalars,LIMIT
from block_null import make,audit
O=Path(__file__).resolve().parent; G=O/'generated'; START=datetime.datetime.fromisoformat('2026-10-29T22:11:13+00:00')
os.environ.update(EDIT_NAMESPACE='335000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',UV_THREADPOOL_SIZE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
LENGTHS=[98,102,117,101,136,123,118,119,113]
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds()
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed_s':elapsed,'remaining_s':10800-elapsed})+'\n')
 if elapsed>=9600:raise RuntimeError('delivery reserve reached')
def canon(x):return json.dumps(json.loads(json.dumps(x,allow_nan=False)),sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(x):return hashlib.sha256(canon(json.loads(json.dumps(x,allow_nan=False)))).hexdigest()
def select(start,n):
 a=[];b=[];i=start
 while len(a)<n//2 or len(b)<n//2:
  if i%9 in (0,1,2) and len(a)<n//2:a.append(i)
  if i%9 in (6,7,8) and len(b)<n//2:b.append(i)
  i+=1
 return list(itertools.chain.from_iterable(zip(a,b)))
def factory(t,b,legacy=False):
 f=('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/lf4_independent_replication_20261029/factory.cjs' if legacy else str(O/'factory.cjs'))
 return json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',f,str(t)]+([] if legacy else [str(b)]),env=os.environ,capture_output=True,check=True,timeout=90).stdout)
def replay():
 res=[]
 for t in range(335000000,335000009):
  b=t%9;x=factory(t,b);y=factory(t,b,True)
  assert all(x[k]==y[k] for k in ('trial','language','book','pt','key16','key8','source_hash'))
  for arm in ('LF4','K0'):
   assert [gather(x['key8'],p,arm)[0] for p in x['pt']]==[gather(y['key8'],p,arm)[0] for p in y['pt']]
  res.append({'id':t,'book_slot':b,'source_hash':x['source_hash'],'key_hash':sha(x['key8']),'cipher_hash':sha(x['S'])})
 return res
def groups(ids):
 result=[]
 for t in ids:
  for assignment,b in [('legacy',t%9),('swapped',(t%9+3)%9)]:
   x=factory(t,b); k=x['key8']; arms={}
   assert len(k['read'])==(27 if x['language']=='en' else 30)
   for arm in ('LF4','K0'):
    S=[]
    for p in x['pt']:
     c,g=gather(k,p,arm);q,h=scatter(k,p,arm)
     assert (c,g)==(q,h) and scatter(k,c,arm,True)[0]==p and gather(k,c,arm,True)[0]==p
     assert len(c)==len(p) and all(a!=b for a,b in zip(c,c[1:]));S.append(c)
    assert [len(s) for s in S]==LENGTHS
    arms[arm]=S
   result.append({'trial':t,'assignment':assignment,'slot':b,'language':x['language'],'book':x['book'],'pt':x['pt'],'key':k,'source_hash':x['source_hash'],'attempts':x['structural_attempts'],'rejections':x['rejections'],'rejected_plans':x['rejected_plans'],'edits':x['edits'],'baseline_events':x['baseline_events'],'arms':arms})
 return result
def triangle_opportunities(S,H):
 edges=[];adj=collections.defaultdict(list)
 for h in H:
  f=dict(h['arrows']);i,j=h['i'],h['j'];d=h['offset']
  for e in ((i,j,h['start'],h['end'],d,f),(j,i,h['other_start'],h['other_end'],-d,{v:k for k,v in f.items()})):
   edges.append(e);adj[e[0]].append(e)
 cycles=labels=agree=conflict=0
 for a,b,lo,hi,d,f in edges:
  for z in adj[b]:
   if z[1]==a:continue
   for w in adj[z[1]]:
    if w[1]!=a or d+z[4]+w[4]:continue
    l=max(lo,z[2]-d,w[2]-d-z[4]);r=min(hi,z[3]-d,w[3]-d-z[4])
    if l>=r:continue
    cycles+=1
    for x in set(S[a][l:r]):
     labels+=1
     if w[5][z[5][f[x]]]==x:agree+=1
     else:conflict+=1
 return {'oriented_cycles':cycles,'label_opportunities':labels,'label_agreements':agree,'label_conflicts':conflict}
def metric(S,H):
 structure=evaluate(S,H);op=triangle_opportunities(S,H);assert op['label_conflicts']==structure['triangle_failures']
 return {'returns':check(S),'structure':structure,'triangle_opportunities':op,'scalars':scalars(S)}
def export(gs,path):
 flat=[(g,arm,g['arms'][arm]) for g in gs for arm in ('LF4','K0')]; Hs=fast([q[2] for q in flat]);rows=[]
 for (g,arm,S),H in zip(flat,Hs):
  base={k:g[k] for k in ('trial','assignment','slot','language','book')}
  base.update(arm=arm,control=False,S=S,H=H,metrics=metric(S,H),source_hash=g['source_hash'],key_hash=sha(g['key']))
  rows.append(base)
  T,info=make(S,H,g['trial'],arm+'_'+g['assignment']);rows.append(dict(base,control=True,S=T,H=None,metrics=None,null_info=info))
 nulls=[r for r in rows if r['control']]
 for r,H in zip(nulls,fast([r['S'] for r in nulls])):r['H']=H;r['metrics']=metric(r['S'],H)
 with Path(path).open('w') as f:
  for r in rows:f.write(json.dumps({'row':r,'sha256':sha(r)},sort_keys=True,separators=(',',':'))+'\n')
 return rows
def validate(path,gs):
 records=[json.loads(s) for s in Path(path).read_text().splitlines()]; seen={}; groups_by={(g['trial'],g['assignment']):g for g in gs}
 for g in gs:
  if not g['key'].get('fixture'):
   for arm in ('LF4','K0'):
    for pt,c in zip(g['pt'],g['arms'][arm]):
     if scatter(g['key'],c,arm,True)[0]!=pt or gather(g['key'],pt,arm)[0]!=c:raise ValueError('physical pairing')
 expected={(g['trial'],g['assignment'],a,c) for g in gs for a in ('LF4','K0') for c in (False,True)}
 for rr in records:
  r=rr['row'];key=(r['trial'],r['assignment'],r['arm'],r['control'])
  if key in seen or sha(r)!=rr['sha256']:raise ValueError('duplicate or hash')
  g=groups_by[(r['trial'],r['assignment'])]
  if any(r[k]!=g[k] for k in ('slot','language','book')) or r['source_hash']!=g['source_hash'] or r['key_hash']!=sha(g['key']):raise ValueError('metadata or key pairing')
  if [len(s) for s in r['S']]!=LENGTHS:raise ValueError('shape')
  if not r['control'] and r['S']!=g['arms'][r['arm']]:raise ValueError('original semantic mismatch')
  seen[key]=r
 if set(seen)!=expected:raise ValueError('missing or unexpected')
 for r,H in zip((x['row'] for x in records),fast([x['row']['S'] for x in records])):
  if r['H']!=H or canon(r['metrics'])!=canon(metric(r['S'],H)):raise ValueError('semantic corruption')
  if r['control']:
   base=seen[(r['trial'],r['assignment'],r['arm'],False)];audit(base['S'],r['S'],base['H'],r['null_info']['permutation'])
 return list(seen.values())
def paired(rows):
 d={(r['trial'],r['language']):r['metrics']['structure']['hits']['triangle_agreements'] for r in rows if r['arm']=='LF4' and not r['control']}
 ids=sorted({t for t,l in d});plus=sum(d[t,'fi'] and not d[t,'en'] for t in ids);minus=sum(d[t,'en'] and not d[t,'fi'] for t in ids);both=sum(d[t,'fi'] and d[t,'en'] for t in ids);neither=len(ids)-plus-minus-both;n=plus+minus
 return {'fi_only':plus,'en_only':minus,'both':both,'neither':neither,'discordant':n,'p':sum(math.comb(n,k) for k in range(plus,n+1))/2**n,'floor':2**-n}
def summary(rows):
 cells={}
 for arm,control,assignment,language,slot in itertools.product(('LF4','K0'),(False,True),('pooled','legacy','swapped'),('pooled','en','fi'),('pooled',*range(9))):
  a=[r for r in rows if r['arm']==arm and r['control']==control and (assignment=='pooled' or r['assignment']==assignment) and (language=='pooled' or r['language']==language) and (slot=='pooled' or r['slot']==slot)]
  if not a:continue
  s=[r['metrics']['structure'] for r in a]; v=[r['metrics']['returns'] for r in a]
  cells[f'{arm}/{int(control)}/{assignment}/{language}/{slot}']={'n':len(a),'floors':{k:sum(x['hits'][k] for x in s) for k in LIMIT},'joint':sum(x['joint'] for x in s),'triangle_agreements_sum':sum(x['triangle_agreements'] for x in s),'triangle_conflicts_sum':sum(x['triangle_failures'] for x in s),'triangle_opportunities':{k:sum(r['metrics']['triangle_opportunities'][k] for r in a) for k in ('oriented_cycles','label_opportunities','label_agreements','label_conflicts')},'S2_sum':sum(x['S2'] for x in v),'E8_counts': [sum(x['E8'][0] for x in v if x['E8']),sum(x['E8'][1] for x in v if x['E8'])], 'run13_groups':sum(x['run13']>0 for x in v),'mask_hits':sum(x['templates'] for x in v),'mask_opportunities':sum(x['eligibility'] for x in v)}
 return cells
def power(tie):
 out=0
 for n in range(65):
  pn=math.comb(64,n)*(1-tie)**n*tie**(64-n)
  out+=pn*sum(math.comb(n,k)*.8**k*.2**(n-k) for k in range(n+1) if sum(math.comb(n,j) for j in range(k,n+1))/2**n<=.05)
 return out
def final_report(path,gs):
 rows=validate(path,gs);return {'cells':summary(rows),'paired':paired(rows)}
def independent_floors(gs):
 import importlib.util
 p=Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029/counters.py')
 pin=next(x for x in json.loads((O/'INPUTS.json').read_text())['paths'] if x['path']==str(p));assert hashlib.sha256(p.read_bytes()).hexdigest()==pin['sha256']
 spec=importlib.util.spec_from_file_location('reference_counts',p);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 ss=[g['arms'][arm] for g in gs for arm in ('LF4','K0')];hs=fast(ss)
 for S,H in zip(ss,hs):
  a=evaluate(S,H);b=mod.structure_count(S,H)
  assert all(a[k]==b[k] for k in list(LIMIT)+['triangle_failures','hits','joint'])
 return len(ss)
def compare_arithmetic():
 from itertools import product
 for n in range(9):
  words=list(product((0,1),repeat=n))
  for k in range(n+1):
   actual=sum(sum(w)>=k for w in words)/len(words)
   assert abs(actual-sum(math.comb(n,j) for j in range(k,n+1))/2**n)<1e-15
 return 45
if __name__=='__main__':
 if sys.argv[1]=='replay':
  clock('before_replay');z=replay();(O/'REPLAY.json').write_text(json.dumps(z,indent=2)+'\n');clock('replay_done');print('legacy cases',len(z),flush=True)
