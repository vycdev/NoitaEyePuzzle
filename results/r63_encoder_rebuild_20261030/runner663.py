"""Serialized paired report, stop gates and stratified whole-block bootstrap."""
import collections,datetime as dt,json,math,pathlib,statistics,subprocess,os,time
import numpy as np
from measure663 import measure,FLOORS
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';START=dt.datetime.fromisoformat('2026-10-30T10:51:28+00:00');DEADLINE=START.timestamp()+10800;RESERVE=1200
ARMS=('R_6_3','K0');FIELDS=('passages','extras','closures','noncommuting','triangle_agreements','max_offsets','J5','C5','S2','E8','doubles','triangle_failures','UNKNOWN','bin0','bin1','bin2','bin3','bin4')
def now():return time.time()
def gate(status,deadline=DEADLINE-RESERVE):
 if status!='PASS':raise RuntimeError('FAILED_CONTROL')
 if now()>=deadline:raise TimeoutError('exhausted budget')
def generate(ids,path,status='PASS',deadline=DEADLINE-RESERVE):
 gate(status,deadline)
 env=os.environ.copy();env.update(EDIT_NAMESPACE='663000000',NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/public',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),UV_THREADPOOL_SIZE='1',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'produce663.cjs'),json.dumps(ids),str(path),str(deadline)],env=env,check=True,timeout=max(1,deadline-now()))
def rows(path):
 with open(path) as f:return [json.loads(line) for line in f if line.strip()]
def score(p):
 r=measure(p);r.update(trial=p['trial'],id=p['id'],language=p['language'],book=p['book'],discrepancies=p['discrepancies']);return r
def value(r,field):
 if field=='UNKNOWN':return int(r['closure_status']=='UNKNOWN')
 if field.startswith('bin'):
  i=int(field[3:]);return r['bin_hits'][i]/r['bin_opportunities'][i] if r['bin_opportunities'][i] else None
 return r[field]
def summarize(records,n,seed=663380000,reps=2000):
 if n<=0:raise ValueError('empty cohort')
 by={}
 for r in records:
  k=(r['trial'],r['id'])
  if k in by:raise ValueError('duplicate arm')
  if r['id'] not in ARMS:raise ValueError('unexpected arm')
  by[k]=r
 ids=sorted(set(t for t,a in by))
 if len(ids)!=n or len(by)!=2*n or any((t,a) not in by for t in ids for a in ARMS):raise ValueError('missing arm')
 if any(by[t,ARMS[0]]['book']!=by[t,ARMS[1]]['book'] or by[t,ARMS[0]]['language']!=by[t,ARMS[1]]['language'] for t in ids):raise ValueError('unpaired source')
 out={}
 for scope in ('all','en','fi'):
  trials=[t for t in ids if scope=='all' or by[t,ARMS[0]]['language']==scope]
  if not trials:continue
  result={'n':len(trials),'arms':{},'contrasts':{}}
  for arm in ARMS:
   rr=[by[t,arm] for t in trials];summary={'floor_hits':{f:sum(v['floor_hits'][f] for v in rr) for f in FLOORS},'J5':sum(v['J5'] for v in rr),'C5':sum(v['C5'] for v in rr),'S2_median':statistics.median(v['S2'] for v in rr),'E8_median':statistics.median(v['E8'] for v in rr if v['E8'] is not None) if any(v['E8'] is not None for v in rr) else None,'doubles':sum(v['doubles'] for v in rr),'conflicts':sum(v['triangle_failures'] for v in rr),'UNKNOWN':sum(v['closure_status']=='UNKNOWN' for v in rr),'bins':[{'hits':sum(v['bin_hits'][i] for v in rr),'opportunities':sum(v['bin_opportunities'][i] for v in rr)} for i in range(5)],'books':dict(collections.Counter(str(v['book']['id']) if isinstance(v['book'],dict) else str(v['book']) for v in rr))};result['arms'][arm]=summary
  strata=collections.defaultdict(list)
  for t in trials:
   r=by[t,ARMS[0]];strata[(r['language'],str(r['book']['id']) if isinstance(r['book'],dict) else str(r['book']))].append(t)
  rng=np.random.default_rng(seed+('all','en','fi').index(scope));draws=[[t for group in strata.values() for t in rng.choice(group,size=len(group),replace=True)] for _ in range(reps)]
  for field in FIELDS+tuple('floor_'+f for f in FLOORS):
   def val(r):return int(r['floor_hits'][field[6:]]) if field.startswith('floor_') else value(r,field)
   diff={t:(None if val(by[t,ARMS[0]]) is None or val(by[t,ARMS[1]]) is None else float(val(by[t,ARMS[0]]))-float(val(by[t,ARMS[1]]))) for t in trials};known=[x for x in diff.values() if x is not None]
   if not known:result['contrasts'][field]=None;continue
   dist=[statistics.mean([diff[t] for t in d if diff[t] is not None]) for d in draws if any(diff[t] is not None for t in d)]
   result['contrasts'][field]={'n_defined':len(known),'mean':statistics.mean(known),'interval95':[float(x) for x in np.quantile(dist,[.025,.975])]}
  out[scope]=result
 return {'scopes':out,'bootstrap':{'replicates':reps,'seed':seed,'unit':'paired whole block, resampled within language and book','type':'descriptive percentile'},'discrepancies':[{'trial':r['trial'],'arm':r['id'],'detail':r['discrepancies']} for r in records if r['discrepancies']]}
def markdown(z):
 lines=['|Scope|Arm|n|Floor hits P/X/C/NC/T|J5|C5|S2 median|E8 median|Doubles|Conflicts|UNKNOWN|','|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|']
 for scope,v in z['scopes'].items():
  for arm,r in v['arms'].items():lines.append('|'+ '|'.join(map(str,[scope,arm,v['n'],'/'.join(str(r['floor_hits'][f]) for f in FLOORS),r['J5'],r['C5'],r['S2_median'],r['E8_median'],r['doubles'],r['conflicts'],r['UNKNOWN']]))+'|')
 return '\n'.join(lines)+'\n'
def write_report(records,n,folder,reps=2000):
 z=summarize(records,n,reps=reps);folder=pathlib.Path(folder);folder.mkdir(parents=True,exist_ok=True);(folder/'summary.json').write_text(json.dumps(z,indent=2,sort_keys=True,allow_nan=False)+'\n');(folder/'table.md').write_text(markdown(z));return z
