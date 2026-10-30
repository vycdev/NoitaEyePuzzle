"""Step474 serial synthetic exporter, validator, finalizer and report."""
import os
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[_k]='1'
import collections,copy,csv,datetime as dt,hashlib,importlib.util,itertools,json,math,random,statistics,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1];GEN=OUT/'generated';PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-10-30T03:58:55+00:00');CAP=14400
try:
 os.nice(10);_priority='own-process nice+10 applied'
except PermissionError:_priority='own-process nice+10 denied by sandbox; inherited priority retained'
with (OUT/'PRIORITY.jsonl').open('a') as _f:_f.write(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),result=_priority))+'\n')
ARMS=['NAT','M0','M1','M3','LATE','REFRAIN','AIM','PLANT']
PLAUSIBLE={'NAT':True,'M0':False,'M1':False,'M3':False,'LATE':False,'REFRAIN':True,'AIM':False,'PLANT':False}
def load(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
C=load('c398',ROOT/'results/canonical_saved_card_census_20261029/counters.py')
G=load('g398',ROOT/'results/threshold_neighbourhood_census_20261030/graph.py')
I=load('i398',ROOT/'results/threshold_neighbourhood_census_20261030/instrument.py')
FLOORS=dict(zip(G.NAMES,G.BASE));MARG=list(C.MARGINAL_NAMES)
def clean(x):
 if isinstance(x,float) and not math.isfinite(x):return '+Infinity' if x>0 else '-Infinity' if x<0 else None
 if isinstance(x,dict):return {k:clean(v) for k,v in x.items()}
 if isinstance(x,(tuple,list)):return [clean(v) for v in x]
 return x
def save(p,x):Path(p).write_text(json.dumps(clean(x),indent=2,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def rows(p):return [json.loads(s) for s in Path(p).open() if s.strip()]
def pin(p):
 p=Path(p).resolve();assert '/scratch/' not in str(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();x=dict(stage=stage,utc=now.isoformat(),charged_seconds=elapsed,remaining_seconds=CAP-elapsed)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True);assert elapsed<CAP;return elapsed
def environment():
 e=os.environ.copy();e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',EDIT_NAMESPACE='271000000',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'));return e
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  j=0 if base%9<3 else 1
  if len(a[j])<n//2:a[j].append(base)
  base+=1
 return [t for pair in zip(*a) for t in pair]
def score(q):
 if q.get('artificial'):
  s=copy.deepcopy(q['measurements'])
 else:
  s=C.scalar_count(q['S'],q['H']);s.update(G.count(q['S'],q['H'],cap=70));s.pop('closure_witnesses');s.update(C.lag_count(q['S']))
  for k,v in zip(MARG,C.marginals(s['counts'],s['bin_opportunities'])):s[k]=v
  hits,joint=G.reduce(s,G.BASE);s['hits']=hits;s['joint']=joint
  s['Q']=q.get('Q');s['gap']=q.get('gap');s['source_attempts']=q.get('source_attempts')
 s.update({k:q[k] for k in ['id','trial','stage','control','language']});return clean(s)
def verify_null(q,p):
 P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
 for i,(s,t) in enumerate(zip(q['S'],p['S'])):
  assert collections.Counter(s)==collections.Counter(t)
  assert s[:C.OPEN[i]+1]==t[:C.OPEN[i]+1] and all(a!=b for a,b in zip(s,s[1:]))
 for h in p['H']:
  for i,at in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert q['S'][i][at:at+h['length']]==[P[a] for a in p['S'][i][at:at+h['length']]]
def validate(qs,ss,arms,trials):
 expected={(a+s,t) for a in arms for s in ('','_NULL') for t in trials}
 assert len(qs)==len(ss)==len(expected);assert {(s['id'],s['trial']) for s in qs}=={(s['id'],s['trial']) for s in ss}==expected
 by={(q['id'],q['trial']):q for q in qs};chars=0
 for q,s in zip(qs,ss):
  assert s==score(q),'score stream corruption'
  assert len(s['lag_counts'])==len(s['opportunities'])==64
  assert all(type(c) is int and 0<=c<=o for c,o in zip(s['lag_counts'],s['opportunities']))
  assert s['S2']==sum(s['lag_counts'][:32])
  assert s['E8']==(sum(s['lag_counts'][:8])/s['S2'] if s['S2'] else None)
  if q.get('artificial'):continue
  assert tuple(map(len,q['S']))==C.LENGTHS
  assert tuple(C.lcp(a,b) for a,b in itertools.combinations(q['S'],2))==C.PREFIX
  for h in q['H']:
   x=q['S'][h['i']][h['start']:h['end']];y=q['S'][h['j']][h['other_start']:h['other_end']]
   arrows=dict(zip(x,y));assert len(x)==len(y)==h['length'] and len(arrows)==len(set(arrows.values()))
   assert all(arrows[a]==b for a,b in zip(x,y)) and sorted(map(list,arrows.items()))==h['arrows']
   assert len(x)>=24 and len(x)-len(arrows)>=3 and 4*sum(a==b for a,b in zip(x,y))<=len(x)
  independent=C.independent_returns(q['S']);assert independent['lag_counts']==s['lag_counts'] and independent['opportunities']==s['opportunities']
  if q['control']:verify_null(q,by[q['parent_id'],q['trial']])
  else:
   assert q['histograms']==q['base_histograms'],'unigram drift'
   assert [[collections.Counter(p)[a] for a in range(len(q['key']['read']))] for p in q['pt']]==q['histograms']
   for ct,pt in zip(q['S'],q['pt']):
    a,guards=I.scatter(q['key'],ct,mode='K0',decode=True);b,_=I.scatter(q['key'],pt,mode='K0');assert a==pt and b==ct and guards==0;chars+=len(pt)
   for a in range(len(q['key']['read'])):assert all(q['key']['actions'][a][p]!=q['key']['read'][a] for p in q['key']['read'])
   if q['gap'] and q.get('dose',1)==1:
    for i,j in itertools.combinations(range(9),2):
     d=C.lcp(q['pt'][i],q['pt'][j]);assert all(q['pt'][i][d+L]!=q['pt'][j][d+L] for L in range(1,q['gap']+1))
 for t in trials:
  orig=[by[a,t] for a in arms]
  if not orig[0].get('artificial'):
   assert len({q['base_source_hash'] for q in orig})==1
   for level in {q.get('key_level') for q in orig}:
    assert len({q['key_hash'] for q in orig if q.get('key_level')==level})==1
 return dict(status='PASS',groups=len(trials),originals=len(qs)//2,nulls=len(qs)//2,physical_characters=chars,all_scores_recounted=True)
def distribution(xs):
 valid=sorted(float(x) for x in xs if isinstance(x,(int,float)) or x in ['+Infinity','-Infinity']);n=len(valid)
 if not n:return dict(n=0,missing=len(xs),median=None,central95=[None,None])
 return dict(n=n,missing=len(xs)-n,median=statistics.median(valid),central95=[valid[max(0,math.ceil(.025*n)-1)],valid[math.ceil(.975*n)-1]])
def bootstrap(ss,name,reps=2000):
 rng=random.Random(462005000);values=[];pools=[[s for s in ss if s['language']==l] for l in ('en','fi')]
 for _ in range(reps):
  draw=[rng.choice(p) for p in pools for j in p];v=[s[name] for s in draw if isinstance(s.get(name),(int,float))]
  if v:values.append(statistics.median(v))
 return distribution(values)['central95']
def cell(ss):
 names=['E8','S2','b',*MARG,*FLOORS,'triangle_failures'];z=dict(n=len(ss),joint=sum(s['joint'] is True for s in ss),floors={k:sum(s['hits'][k] is True for s in ss) for k in FLOORS},unknowns={k:sum(s['hits'][k] is None for s in ss) for k in FLOORS},conflicts=sum(s['triangle_failures'] for s in ss),doubles=sum(s['doubles'] for s in ss))
 for k in names:z[k]=dict(**distribution([s.get(k) for s in ss]),bootstrap95_median=bootstrap(ss,k))
 z['lag_counts']=[sum(s['lag_counts'][k] for s in ss) for k in range(64)];z['opportunities']=[sum(s['opportunities'][k] for s in ss) for k in range(64)]
 z['lag_windows']=[dict(count=sum(z['lag_counts'][u:v]),opportunities=sum(z['opportunities'][u:v]),rate=sum(z['lag_counts'][u:v])/sum(z['opportunities'][u:v]) if sum(z['opportunities'][u:v]) else None) for u,v in C.EDGES]
 qs=[s['Q'] for s in ss if s.get('Q')]
 if qs:z['Q_rate']=[sum(q['rate'][k] for q in qs)/len(qs) for k in range(64)];z['source_occupancy_rate']=[sum(q['occupancy'][k] for q in qs)/(36*len(qs)) for k in range(64)]
 return z
def finalizer(ss,arms,failed=False):
 if failed:return dict(verdict='FAILED_CONTROL',cells={},gates={},winners=[])
 cells={a:cell([s for s in ss if s['id']==a]) for a in [b for a in arms for b in (a,a+'_NULL')]}
 gates={}
 for a in arms:
  c=cells[a];gates[a]=dict(lateness=c['E8']['n']==c['n'] and c['E8']['central95'][1]<=.227,S2=55<=c['S2']['median']<=80,triangle=c['triangle_agreements']['median']>=25 and c['conflicts']==0,floors=c['joint']>=math.ceil(10*c['n']/32),no_doubles=c['doubles']==0,plausible=PLAUSIBLE.get(a,False))
 winners=[a for a,g in gates.items() if all(g.values())]
 late=[a for a in arms if cells[a]['E8']['median'] is not None and cells[a]['E8']['median']<=.227]
 verdict='SOURCE_ESCAPE' if winners else 'SOURCE_PARTIAL' if late else 'NO_SOURCE_ESCAPE'
 return dict(verdict=verdict,cells=cells,gates=gates,winners=winners,lateness_definition='empirical nearest-rank central95 upper endpoint <= .227; partial lateness median <= .227',strata={l:{a:cell([s for s in ss if s['id']==a and s['language']==l]) for a in cells} for l in ('en','fi')})
def render(z):
 ls=['# K0 source-side lateness — numerical report','',f"Verdict: **{z['verdict']}**. Synthetic supplied-key messages only. No unknown readable text was produced or sought.",'','|Arm|E8 median [central95]|S2 median|Six-floor hits|Joint|Triangle median / conflicts|','|---|---|---:|---|---:|---|']
 for a,c in z['cells'].items():ls.append(f"|{a}|{c['E8']['median']} {c['E8']['central95']}|{c['S2']['median']}|{'/'.join(str(c['floors'][k]) for k in FLOORS)}|{c['joint']}/{c['n']}|{c['triangle_agreements']['median']} / {c['conflicts']}|")
 ls+=['','Whole-group, language-stratified bootstrap intervals describe the median. Central95 describes the packet distribution. Nulls are feasibility-conditioned own block controls; uniformity and mixing are not certified.','']
 return '\n'.join(ls)
def export_finalize(raw,arms,trials,dest,failed=False):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=False)
 rawpath=dest/'packets.jsonl';rawpath.write_text(''.join(json.dumps(clean(q),separators=(',',':'))+'\n' for q in raw))
 qs=rows(rawpath);ss=[score(q) for q in qs];scorepath=dest/'scores.jsonl';scorepath.write_text(''.join(json.dumps(s,separators=(',',':'))+'\n' for s in ss))
 save(dest/'closed_seal.json',dict(pins=[pin(rawpath),pin(scorepath)],before_inference=True))
 check=validate(rows(rawpath),rows(scorepath),arms,trials);z=finalizer(rows(scorepath),arms,failed=failed)
 save(dest/'tables.json',z);(dest/'report.md').write_text(render(read(dest/'tables.json')));save(dest/'validation.json',check)
 return z,ss
def rehearse(suffix=''):
 clock('Stage0 before full serialized rehearsal');checks=[]
 for branch,e8,s2,joint,plausible,failed in [('SOURCE_ESCAPE',.1,60,True,True,False),('SOURCE_PARTIAL',.1,100,True,True,False),('NO_SOURCE_ESCAPE',.5,60,True,True,False),('FAILED_CONTROL',.5,60,True,True,True)]:
  raw=[]
  for t,l in [(398000000,'en'),(398000001,'fi')]:
   counts=[0]*64;early=round(s2*e8)
   for j in range(early):counts[j%8]+=1
   for j in range(s2-early):counts[8+j%24]+=1
   v=dict(lag_counts=counts,opportunities=[36]*64,S2=s2,E8=sum(counts[:8])/s2,doubles=0,triangle_failures=0,closure_status='EXACT',b=1.,Q=None,**FLOORS)
   v['hits'],v['joint']=G.reduce(v,G.BASE)
   for k in MARG:v[k]=0.
   for a in ('NAT','NAT_NULL'):raw.append(dict(id=a,trial=t,stage='rehearsal',control=a.endswith('_NULL'),language=l,artificial=True,measurements=v))
  dest=GEN/('rehearsal_'+branch+suffix);z,ss=export_finalize(raw,['NAT'],[398000000,398000001],dest,failed)
  assert z['verdict']==branch,(branch,z['verdict']);again=GEN/('rebuild_'+branch+suffix);zz,_=export_finalize(raw,['NAT'],[398000000,398000001],again,failed)
  assert (dest/'report.md').read_bytes()==(again/'report.md').read_bytes() and z==zz
  checks.append(branch)
  for change in ('missing','duplicate','score'):
   qq=copy.deepcopy(raw);ts=copy.deepcopy(ss)
   if change=='missing':qq.pop()
   if change=='duplicate':qq.append(qq[0]);ts.append(ts[0])
   if change=='score':ts[0]['S2']+=1
   try:validate(qq,ts,['NAT'],[398000000,398000001])
   except (AssertionError,KeyError):pass
   else:raise AssertionError('corruption accepted '+change)
 save(OUT/'REHEARSAL.json',dict(status='PASS',two_artificial_groups=True,serialized_branches=checks,identical_empty_rebuilds=4,corruptions_rejected=12,fixture_scope='Artificial count and structure instruments traverse the identical production export/score/validate/finalize/report path; actual physics is separately required for every non-artificial packet.'))
 clock('Stage0 rehearsal checkpoint')
def stage(name,trials,arms):
 clock(name+' before draw');jobs=[dict(id=a,trial=t,stage=name) for t in trials for a in arms];src=GEN/(name+'_jobs.json');save(src,jobs);dest=GEN/(name+'_raw.jsonl')
 with (GEN/(name+'.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dest),str(time.time()+min(3600,CAP-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-900))],env=environment(),cwd=ROOT,stdout=f,stderr=f,check=True)
 z,ss=export_finalize(rows(dest),arms,trials,GEN/name);save(OUT/(name.upper()+'.json'),z);save(OUT/(name.upper()+'_VALIDATION.json'),read(GEN/name/'validation.json'))
 save(OUT/(name.upper()+'_CLOSED_SEAL.json'),read(GEN/name/'closed_seal.json'));clock(name+' checkpoint');return z,ss
if __name__=='__main__':
 if sys.argv[1]=='rehearse':rehearse()
