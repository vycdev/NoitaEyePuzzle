import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import json,hashlib,pathlib,itertools,statistics,math,random,time,datetime,sys,collections,subprocess
from scipy.stats import beta
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parents[1]; G=P/'generated'; G.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-30T09:15:15+00:00'); LIMIT=10800
SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/lf4_k0_corner_rate_precision_20261030/generated/main')
NAMES=('E1','W1','E2','W2','E3','W3','E4','W4','E5'); PAIRS=sorted(tuple(sorted(x)) for x in itertools.combinations(NAMES,2)); DES=(('E1','W1'),('E4','E5'))
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds();assert elapsed<LIMIT-1200,(stage,elapsed)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed':elapsed})+'\n')
 print(stage,round(elapsed,2),flush=True)
def save(p,x):pathlib.Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def loadlines(p):
 with open(p) as f:return [json.loads(s) for s in f if s.strip()]
def sha(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def paircounts(bodies,names=NAMES):
 if len(bodies)!=9 or len(set(names))!=9 or set(names)!=set(NAMES):raise ValueError('body names')
 by=dict(zip(names,bodies));out={}
 for a,b in PAIRS:
  x,y=by[a],by[b];n=min(len(x),len(y));d=0
  while d<n and x[d]==y[d]:d+=1
  eligible=0<d<n;end=min(n,d+33) if eligible else d+1
  opp=max(0,end-d-1) if eligible else 0
  out[a+'-'+b]={'prefix':d,'eligible':eligible,'count':sum(x[t]==y[t] for t in range(d+1,end)) if eligible else 0,'opportunities':opp}
 return out
def literal(bodies,names=NAMES):
 out={}
 for a,b in PAIRS:
  x=bodies[names.index(a)];y=bodies[names.index(b)];d=next((i for i in range(min(len(x),len(y))) if x[i]!=y[i]),min(len(x),len(y)))
  ok=d>0 and d<len(x) and d<len(y);c=o=0
  if ok:
   for lag in range(1,33):
    t=d+lag
    if t<len(x) and t<len(y):o+=1;c+=int(x[t]==y[t])
  out[a+'-'+b]={'prefix':d,'eligible':ok,'count':c,'opportunities':o}
 return out
def reduce(p):
 vals={k:v['count'] for k,v in p.items()};total=sum(vals.values());ordered=sorted(vals,key=lambda k:(-vals[k],k));nums=[vals[x] for x in ordered];dn=sum(vals['-'.join(x)] for x in DES)
 if not total:return {'S2':0,'T2':None,'D2':None,'gap':None,'top':[],'ties':[],'selected_num':0,'designated_num':0,'stratum':'0'}
 cut=nums[1];return {'S2':total,'T2':sum(nums[:2])/total,'D2':dn/total,'gap':(sum(nums[:2])-dn)/total,'top':ordered[:2],'ties':[k for k in ordered if vals[k]>=cut], 'selected_num':sum(nums[:2]),'designated_num':dn,'stratum':'1–44' if total<=44 else '45–95' if total<=95 else '>95'}
def vector(v):
 p={a+'-'+b:{'count':0} for a,b in PAIRS}
 for pair,n in v.items():p[pair]['count']=n
 return reduce(p)
def cp(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else None
def quant(x):
 a=sorted(x);return {str(q):a[max(0,math.ceil(q*len(a))-1)] if a else None for q in (.025,.25,.5,.75,.975)}
def summary(rows):
 x=[r for r in rows if r['S2']];pairs={k:{'count':sum(r['pairs'][k]['count'] for r in rows),'opportunities':sum(r['pairs'][k]['opportunities'] for r in rows)} for k in [a+'-'+b for a,b in PAIRS]}
 def event(field):
  n=len(x);k=sum(66*r[field]>=29*r['S2'] for r in x);return {'count':k,'n':n,'interval95':cp(k,n)}
 return {'n':len(rows),'missing':len(rows)-len(x),'T2':quant([r['T2'] for r in x]),'D2':quant([r['D2'] for r in x]),'gap':quant([r['gap'] for r in x]),'means':{v:statistics.mean(r[v] for r in x) if x else None for v in ('T2','D2','gap')},'selected_event':event('selected_num'),'designated_event':event('designated_num'),'identities':dict(sorted(collections.Counter('|'.join(r['top']) for r in x).items())),'tie_sets':dict(sorted(collections.Counter('|'.join(r['ties']) for r in x).items())),'pooled_pairs':pairs}
def tables(rows):
 return {f'{fam}/{lang}/{st}':summary([r for r in rows if r['id']==fam and (lang=='all' or r['language']==lang) and (st=='all' or r['stratum']==st)]) for fam in ('K0','LF4_TC6') for lang in ('all','en','fi') for st in ('all','0','1–44','45–95','>95')}
def markdown(tab):
 s=['| Group | n | missing | T2 median | D2 median | selected ≥29/66 | designated ≥29/66 |','|---|---:|---:|---:|---:|---:|---:|']
 for k,r in tab.items():
  f=lambda x:'missing' if x is None else f'{x:.4f}'
  a,b=r['selected_event'],r['designated_event']; s.append(f"| {k} | {r['n']} | {r['missing']} | {f(r['T2']['0.5'])} | {f(r['D2']['0.5'])} | {a['count']}/{a['n']} | {b['count']}/{b['n']} |")
 return '\n'.join(s)+'\n'
def contrasts(rows,B=5000):
 by=collections.defaultdict(dict)
 for r in rows:by[r['trial']][r['id']]=r
 groups=collections.defaultdict(list)
 for trial,v in sorted(by.items()):
  assert set(v)=={'K0','LF4_TC6'};a,b=v['LF4_TC6'],v['K0'];assert (a['book'],a['language'])==(b['book'],b['language'])
  if a['S2'] and b['S2']:groups[(a['language'],str(a['book']['id']))].append((a,b))
 blocks=[z for v in groups.values() for z in v];rng=random.Random(62020261030);out={}
 for measure in ('T2','D2','gap'):
  def calc(z):
   a=[x[0][measure] for x in z];b=[x[1][measure] for x in z];return statistics.mean(a)-statistics.mean(b),statistics.median(a)-statistics.median(b)
  orig=calc(blocks);rep=[[],[]]
  for _ in range(B):
   z=[rng.choice(v) for v in groups.values() for __ in v];q=calc(z)
   for i in (0,1):rep[i].append(q[i])
  out[measure]={'n_complete_pairs':len(blocks),'mean_difference':orig[0],'median_difference':orig[1],'mean_ci95':[quant(rep[0])['0.025'],quant(rep[0])['0.975']],'median_ci95':[quant(rep[1])['0.025'],quant(rep[1])['0.975']]}
 return {'seed':62020261030,'replicates':B,'strata':{str(k):len(v) for k,v in groups.items()},'contrasts':out}
def physical(q):
 k=q['key'];n=len(k['deck']);A=len(k['read']); inv=[]
 for action in k['actions']:
  assert sorted(action)==list(range(n));z=[0]*n
  for dest,src in enumerate(action):z[src]=dest
  inv.append(z)
 guards=selected=0
 for ciphertext,truth in zip(q['S'],q['pt']):
  pos=[0]*n
  for site,face in enumerate(k['deck']):pos[face]=site
  hist=[];last=None;decoded=[];emitted=[]
  for c,expected in zip(ciphertext,truth):
   shift=sum(hist);sites=[k['read'][a if k['kind']=='K0' else (shift-a)%A] for a in range(A)]
   faces=[next(face for face in range(n) if pos[face]==p) for p in sites]
   j=faces.index(last) if last in faces else -1
   if j>=0:faces[j]=next(face for face in range(n) if pos[face]==k['spare']);guards+=1
   assert len(set(faces))==A and c in faces
   a=faces.index(c);selected+=int(j==a);decoded.append(a);emitted.append(faces[expected]);assert a==expected
   pos=[inv[a][p] for p in pos];hist=(hist+[a])[-3:] if k['kind']=='LF4' else [];last=c
  assert decoded==truth and emitted==ciphertext and len(ciphertext)==len(truth)
 assert (guards,selected)==(q['guards'],q['selected_guards']);return sum(map(len,q['S']))
def controls():
 a='E1-W1';b='E4-E5';c=next(x for x in (u+'-'+v for u,v in PAIRS) if x not in (a,b))
 assert abs(vector({u+'-'+v:1 for u,v in PAIRS})['T2']-1/18)<1e-15
 z=vector({a:18,b:11,c:37});assert z['T2']==55/66 and z['D2']==29/66 and z['T2']!=z['D2']
 rest=[u+'-'+v for u,v in PAIRS if u+'-'+v not in (a,b)];z=vector(dict([(a,18),(b,11)]+list(zip(rest,[10,9,8,6,4]))));assert z['T2']==z['D2']==29/66
 assert vector({a:1})['T2']==1 and vector({})['T2'] is None
 z=vector({a:3,b:3,c:3});assert len(z['ties'])==3 and z['T2']==2/3
 assert 66*29>=29*66 and not 66*28>=29*66
 # Nine real sequences: one eligible pair with prefix 1, two observed lags, one match.
 bodies=[[1,2,4,5],[1,3,4,6]]+[[10+i,20+i] for i in range(7)];p=paircounts(bodies);assert p==literal(bodies);assert p[a]=={'prefix':1,'eligible':True,'count':1,'opportunities':2};assert sum(v['count'] for v in p.values())==1
 perm=[8,6,4,2,0,1,3,5,7];assert paircounts([bodies[i] for i in perm],tuple(NAMES[i] for i in perm))==p
 assert z['T2']!=z['D2'] or vector({a:18,b:11,c:37})['T2']!=vector({a:18,b:11,c:37})['D2']
 v=vector({a:18,b:11,c:37});assert v['T2']!=55/65 and v['D2']!=(18+37)/66
 assert summary([])['selected_event']['interval95'] is None;assert 'missing' in markdown(tables([]));assert json.loads(json.dumps(tables([])))==tables([])
 # 256 fixed total blocks, through real finalizer and bootstrap.
 rows=[]
 for t in range(256):
  for fam,vs in [('K0',[3,3,3,3]),('LF4_TC6',[6,6,0,0])]:
   pp={u+'-'+w:{'count':0,'opportunities':32} for u,w in PAIRS}
   for key,n in zip([a,b]+rest,vs):pp[key]['count']=n
   rows.append({'id':fam,'trial':t,'language':'en' if t%2 else 'fi','book':{'id':t%9},'pairs':pp,**reduce(pp)})
 q=contrasts(rows,200);assert q['contrasts']['T2']['mean_difference']==.5 and q['contrasts']['D2']['mean_difference']==.5
 assert q['contrasts']['T2']['mean_ci95']==[.5,.5]
 for r in rows:
  if r['id']=='LF4_TC6':r.update(reduce(next(s['pairs'] for s in rows if s['trial']==r['trial'] and s['id']=='K0')))
 q=contrasts(rows,200);assert q['contrasts']['T2']['mean_difference']==0 and q['contrasts']['T2']['mean_ci95']==[0,0]
 t=tables(rows);assert json.loads(json.dumps(t))==t and '| K0/all/all |' in markdown(t)
 save(P/'CONTROLS.json',{'status':'PASS','expected':'EXPECTED.json','fixed_total_shift':.5,'no_change':0,'toy':p,'bugs':[]})
def authenticate():
 m=json.loads((ROOT/'results/lf4_k0_corner_rate_precision_20261030/GENERATED_MANIFEST.json').read_text());want={pathlib.Path(x['path']).name:x for x in m['files'] if '/generated/main/' in x['path']}
 files={}
 for n in ('jobs.json','packets.jsonl','scores.jsonl'):
  got=sha(SRC/n);assert got['bytes']==want[n]['bytes'] and got['sha256']==want[n]['sha256'];files[n]={'absolute_path':str(SRC/n),**got}
 for n in ('GENERATED_MANIFEST.json','INPUTS.json','REPRODUCE.md','FREEZE.json'):files['committed_'+n]=sha(ROOT/'results/lf4_k0_corner_rate_precision_20261030'/n)
 jobs=json.loads((SRC/'jobs.json').read_text());packets=loadlines(SRC/'packets.jsonl');scores=loadlines(SRC/'scores.jsonl');assert len(jobs)==len(packets)==len(scores)==512
 index=lambda x:{(q['trial'],q['id']):q for q in x};j,p,s=map(index,(jobs,packets,scores));assert len(j)==len(p)==len(s)==512 and j.keys()==p.keys()==s.keys()
 trials=sorted({x[0] for x in j});assert len(trials)==256 and all({(t,'K0'),(t,'LF4_TC6')}<=j.keys() for t in trials)
 assert all(q['stage']=='main' and not q['control'] for q in packets);assert collections.Counter(p[t,'K0']['language'] for t in trials)=={'en':128,'fi':128}
 blocks=[]
 for t in trials:
  x,y=p[t,'K0'],p[t,'LF4_TC6'];assert x['book']==y['book'] and x['language']==y['language'] and x['pt']==y['pt'];blocks.append({'trial':t,'language':x['language'],'book':x['book']})
 save(P/'INPUTS.json',{'files':files,'allowlist':'three named original archive files and the four committed metadata files; prior source definitions only for physical/generator specification','body_order':NAMES,'blocks':blocks,'carriers':512,'languages':{'en':128,'fi':128},'prior_search':'IDEAS and research-map searched for top-two/pair concentration/29/66; 575 designated and largest-pair are distinct.'});return p,s,trials
def row(q,s,fn):
 p=fn(q['S']);r=reduce(p);assert r['S2']==s['S2'];assert sum(x['opportunities'] for x in p.values())==sum(s['opportunities'][:32]);assert sum(x['count'] for x in p.values())==sum(s['lag_counts'][:32]);return {'id':q['id'],'trial':q['trial'],'language':q['language'],'book':q['book'],'pairs':p,**r}
def pilot(p,s,trials):
 chosen=[]
 for lang in ('en','fi'):
  candidates=[t for t in trials if p[t,'K0']['language']==lang];chosen.extend([candidates[0],candidates[-1]])
 t0=time.monotonic();chars=0
 for t in chosen:
  for fam in ('K0','LF4_TC6'):
   q=p[t,fam];assert row(q,s[t,fam],paircounts)==row(q,s[t,fam],literal);chars+=physical(q)
 elapsed=time.monotonic()-t0;forecast=2*elapsed*(256/4)+elapsed*2+1200
 save(P/'PILOT.json',{'trials':chosen,'physical_characters':chars,'both_pair_counters_and_saved_s2_opportunities':'PASS','seconds':elapsed,'forecast_seconds':forecast,'forecast_scope':'two full recounts, 8-block physical validation, plus 20 minute reserve; generator timing measured separately','runtime_gate':forecast<5400 and forecast<(LIMIT-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds())})
 assert forecast<5400 and forecast<(LIMIT-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()),'UNPOWERED_RUNTIME';return chosen

def main():
 clock('authentication_before');p,s,trials=authenticate();clock('authentication_checkpoint')
 clock('controls_before');controls();clock('controls_checkpoint')
 clock('pilot_before');pilot(p,s,trials);clock('pilot_checkpoint')
 clock('main_before');t0=time.monotonic();rows=[row(p[t,f],s[t,f],paircounts) for t in trials for f in ('K0','LF4_TC6')];sec=time.monotonic()-t0
 (G/'rows.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in rows));tab=tables(rows);save(P/'TABLES.json',tab);save(P/'PAIRED.json',contrasts(rows));(G/'tables.md').write_text(markdown(tab));save(P/'MAIN_CHECKPOINT.json',{'rows':len(rows),'seconds':sec,'summary_written_before_published_comparison':True});clock('main_checkpoint')
 clock('rebuild_before');t0=time.monotonic();reb=G/'rebuild';reb.mkdir(exist_ok=False);again=[row(p[t,f],s[t,f],literal) for t in trials for f in ('K0','LF4_TC6')];(reb/'rows.jsonl').write_text(''.join(json.dumps(x,sort_keys=True)+'\n' for x in again));assert rows==again
 t2=tables(again);assert t2==tab and contrasts(again)==json.loads((P/'PAIRED.json').read_text()) and markdown(t2)==(G/'tables.md').read_text();save(reb/'tables.json',t2);save(P/'REBUILD.json',{'carriers':len(again),'pair_rows':len(again)*36,'independent_literal_equals_primary':True,'canonical_table_equality':True,'bootstrap_rebuild_equal':True,'count_opportunity_identities':True,'seconds':time.monotonic()-t0});clock('rebuild_checkpoint')
 regenerate(p,trials)
def regenerate(p,trials):
 clock('regeneration_before');eight=[]
 for lang in ('en','fi'):
  vals=[t for t in trials if p[t,'K0']['language']==lang];eight.extend([vals[0],vals[len(vals)//3],vals[2*len(vals)//3],vals[-1]])
 regen=G/'regeneration';regen.mkdir();jobs=[{'id':f,'trial':t,'stage':'main'} for t in eight for f in ('K0','LF4_TC6')];save(regen/'jobs.json',jobs)
 env=os.environ.copy();env.update(EDIT_NAMESPACE='582000000',NOITA_DATA_ROOT=str(ROOT),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
 cmd=['node','--single-threaded','--v8-pool-size=1','-e','require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)',str(P/'worker620.cjs'),str(regen/'jobs.json'),str(regen/'packets.jsonl'),str(START.timestamp()+LIMIT-1200)]
 t0=time.monotonic()
 with (regen/'worker.log').open('w') as log:proc=subprocess.run(cmd,cwd=ROOT,env=env,stdout=subprocess.DEVNULL,stderr=log)
 if proc.returncode:save(P/'REGENERATION.json',{'status':'FAILED','returncode':proc.returncode,'log':(regen/'worker.log').read_text()[-4000:],'trials':eight});raise RuntimeError('regeneration failed; see receipt')
 new=loadlines(regen/'packets.jsonl');assert len(new)==16 and all(q==p[q['trial'],q['id']] for q in new);chars=sum(physical(q) for q in new)
 save(P/'REGENERATION.json',{'status':'PASS','blocks':eight,'packets':len(new),'canonical_packet_equality':True,'independent_physical_characters':chars,'seconds':time.monotonic()-t0,'generator':'authenticated step 598 worker, in owned empty storage','command':cmd});clock('regeneration_checkpoint')
 files=[]
 for path in sorted(G.rglob('*')):
  if path.is_file():files.append({'path':str(path.relative_to(ROOT)),**sha(path)})
 save(P/'GENERATED_MANIFEST.json',{'files':files});clock('manifest_checkpoint')
if __name__=='__main__':
 if '--resume-regeneration' in sys.argv:
  p,s,trials=authenticate();regenerate(p,trials)
 else:main()
