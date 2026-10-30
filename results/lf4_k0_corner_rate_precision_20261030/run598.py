import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
os.environ.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='582000000')
import sys,json,pathlib,time,datetime,subprocess,statistics,math,hashlib,collections,itertools
import numpy as np
from scipy.stats import beta,binom
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'; G.mkdir(exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT))
sys.path[:0]=[str(ROOT/'results/queued_reader_tape_grid_20261030'),str(ROOT/'results/marathon31_delayed_commit_20261030'),str(ROOT/'results/lf4_k0_fresh_replication_20261030')]
import study582 as S
import counters570 as slow
START=datetime.datetime.fromisoformat('2026-10-30T08:33:54+00:00'); LIMIT=10800
T={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def clock(s):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); print(s,elapsed,flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=s,utc=now.isoformat(),elapsed=elapsed))+'\n')
 assert elapsed<LIMIT
 return elapsed
def save(name,x): (D/name).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def load(p):return [json.loads(x) for x in pathlib.Path(p).read_text().splitlines() if x]
def flags(r):
 h={k:r[k]>=v for k,v in T.items()};h['closures'] &= r['closure_status']!='UNKNOWN';h['triangle_agreements'] &= r['triangle_failures']==0
 return h
def reduce(r):
 h=flags(r); five=all(v for k,v in h.items() if k!='max_offsets');six=all(h.values()); o=r['opportunities'];c=r['lag_counts'];a=sum(o[:4]);b=sum(o[4:8]);s=sum(c[:32]);band=45<=s<=95;onset=a>0 and b>0 and sum(c[:4])*144<=6*a and sum(c[4:8])*144>=8*b
 return dict(hits=h,five=five,six=six,corner5=five and band and onset,corner6=six and band and onset,S2=s,E8=sum(c[:8])/s if s else None,occ1=sum(c[:4])/a if a else None,occ2=sum(c[4:8])/b if b else None)
def cp(k,n,alpha=.05):return [float(beta.ppf(alpha/2,k,n-k+1)) if k else 0.,float(beta.ppf(1-alpha/2,k+1,n-k)) if k<n else 1.]
def rate(xs):return dict(count=sum(xs),denominator=len(xs),exact95=cp(sum(xs),len(xs)))
def pair(a,b):
 n=len(a);w=sum(x and not y for x,y in zip(a,b));l=sum(y and not x for x,y in zip(a,b));ciw=cp(w,n,.025);cil=cp(l,n,.025)
 return dict(lf_only=w,k0_only=l,ties=n-w-l,difference=(w-l)/n,interval95=[ciw[0]-cil[1],ciw[1]-cil[0]],method='Bonferroni simultaneous Clopper-Pearson discordance bounds',one_sided_p=float(binom.sf(w-1,w+l,.5)) if w+l else 1.)
def final(rows):
 out={};by={(r['id'],r['trial']):r for r in rows}
 for lang in ('all','en','fi'):
  ts=sorted(r['trial'] for r in rows if r['id']=='K0' and (lang=='all' or r['language']==lang));z={}
  if not ts: continue
  for arm in ('K0','LF4_TC6'):
   rr=[by[arm,t] for t in ts];v=[reduce(r) for r in rr]; z[arm]={k:rate([x[k] for x in v]) for k in ('five','six','corner5','corner6')};z[arm]['floors']={k:rate([x['hits'][k] for x in v]) for k in T};z[arm]['closure_status']=dict(collections.Counter(r['closure_status'] for r in rr))
   for k in ('S2','E8','occ1','occ2'):
    a=[x[k] for x in v if x[k] is not None];z[arm][k]={'median':statistics.median(a) if a else None,'min':min(a) if a else None,'max':max(a) if a else None,'missing':len(v)-len(a)}
  for k in ('five','six','corner5','corner6',*T):
   a=[reduce(by['LF4_TC6',t]) for t in ts];b=[reduce(by['K0',t]) for t in ts];z[k+'_paired']=pair([x['hits'][k] if k in T else x[k] for x in a],[x['hits'][k] if k in T else x[k] for x in b])
  out[lang]=z
 p=out['all']['corner5_paired'];out['verdict']='RATE_ADVANTAGE_SUPPORTED' if p['interval95'][0]>0 and p['one_sided_p']<=.05 else 'ADVANTAGE_UNRESOLVED';return out
def balanced(base,n):return S.balanced(base,n)
def run(stage,base,n):
 clock(stage+'_before');g=G/stage;g.mkdir();jobs=[dict(id=a,trial=t,stage=stage) for t in balanced(base,n) for a in ('K0','LF4_TC6')];(g/'jobs.json').write_text(json.dumps(jobs));t=time.monotonic()
 subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',"require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)",str(D/'worker582.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(START.timestamp()+LIMIT-1200)],cwd=ROOT,check=True,stdout=subprocess.DEVNULL,stderr=open(g/'worker.log','w'),env=os.environ)
 packets=load(g/'packets.jsonl'); rows=[]
 for q in packets: rows.append(S.score(q))
 (g/'scores.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows));save(stage.upper()+'_TABLES.json',final(rows));elapsed=time.monotonic()-t;save(stage.upper()+'_CHECKPOINT.json',dict(n=n,seconds=elapsed,rows=len(rows)));clock(stage+'_checkpoint');return elapsed
def controls():
 clock('controls_before');base={**T,'closure_status':'EXACT','triangle_failures':0,'lag_counts':[0]*64,'opportunities':[36]*64}
 base['lag_counts'][0]=6;base['lag_counts'][4]=8;base['lag_counts'][8]=31
 fixtures=[]
 def add(name,r,e5,e6):fixtures.append(dict(name=name,row=r,expected={'corner5':e5,'corner6':e6}))
 add('all_exact',base,True,True)
 for k,v in T.items():
  for delta in (-1,0,1):
   r=dict(base);r[k]=v+delta;add(k+str(delta),r,delta>=0 or k=='max_offsets',delta>=0)
 for name,upd in [('closure_unknown',{'closure_status':'UNKNOWN'}),('global_conflict',{'triangle_failures':1})]:add(name,dict(base,**upd),False,False)
 for name,index,delta,expected in [('S2_below',8,-1,False),('S2_lower',8,0,True),('S2_upper',8,50,True),('S2_above',8,51,False),('early_above',0,1,False),('late_below',4,-1,False)]:
  r=dict(base);r['lag_counts']=base['lag_counts'].copy();r['lag_counts'][index]+=delta;add(name,r,expected,expected)
 r=dict(base);r['lag_counts']=[0]*64;r['opportunities']=[0]*64;add('zero_risk_and_E8_missing',r,False,False)
 save('ARITHMETIC_FIXTURES.json',fixtures)
 for f in fixtures:
  x=reduce(f['row']);assert all(x[k]==v for k,v in f['expected'].items()),f['name']
  if f['name']=='zero_risk_and_E8_missing':assert x['E8'] is None and x['occ1'] is None
 assert cp(0,256)[1]>0
 # Exercise the finalizer, including an offset-only difference and zero-event outputs.
 def row(r,arm,t):return dict(r,id=arm,trial=t,language='en')
 k=dict(base);l=dict(base,max_offsets=3);res=final([row(k,'K0',1),row(l,'LF4_TC6',1)])
 assert res['all']['corner5_paired']['ties']==1 and res['all']['corner6_paired']['k0_only']==1
 z=dict(base,triangle_failures=1);res0=final([row(z,'K0',1),row(z,'LF4_TC6',1)]);assert res0['all']['K0']['corner5']['exact95'][1]>0
 old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/queued_reader_tape_grid_20261030/generated/main')
 scores=[r for r in load(old/'scores.jsonl') if r['id'] in ('K0','LF4_TC6')];assert len(scores)==128
 for r in scores:
  x=reduce(r);assert x['hits']==r['hits'] and x['six']==r['joint'] and x['corner6']==r['group_corner'] and x['S2']==r['S2'] and x['E8']==r['E8']
 expected=[('K0',582200032,True),('LF4_TC6',582200011,True),('LF4_TC6',582200015,True),('LF4_TC6',582200047,True),('LF4_TC6',582200048,True),('LF4_TC6',582200083,True),('K0',582200001,False),('LF4_TC6',582200001,False)]
 save('PHYSICAL_FIXTURE_FREEZE.json',expected)
 packets={(q['id'],q['trial']):q for q in load(old/'packets.jsonl') if q['id'] in ('K0','LF4_TC6')}
 # first eight predetermined fixtures plus four balanced shared trials, yielding >=16 distinct carriers
 chosen=[(a,t) for a,t,_ in expected]
 for t in [582200000,582200002,582200003,582200004]:
  for a in ('K0','LF4_TC6'):
   if (a,t) not in chosen:chosen.append((a,t))
 for a,t in chosen:
  q=packets[a,t];S.verify(q);r=S.score(q);sr=slow.count(q['S'],q['H']);assert all(sr[k]==r[k] for k in sr if k not in ('closures','closure_status'));assert (sr['closures']>=69)==(r['closures']>=69) and (sr['closure_status']=='UNKNOWN')==(r['closure_status']=='UNKNOWN');assert reduce(r)['corner6']==r['group_corner']
 for a,t,e in expected:assert reduce(S.score(packets[a,t]))['corner6']==e
 physical=[S.score(packets[a,t]) for a,t in chosen]; assert any(reduce(r)['corner6'] for r in physical);save('PHYSICAL_CONTROLS.json',dict(identities=chosen,characters=1027*len(chosen),historical_whole_groups_compared=len(scores),positive_fixtures=6,finalizer=final([r for r in scores if r['trial'] in set(t for _,t,_ in expected)])))
 clock('controls_checkpoint')
def power():
 clock('power_before');n=256;p=6/64
 def rejection(d):return next((k for k in range(d+1) if binom.sf(k-1,d,.5)<=.05),d+1)
 def calc(q):return sum(binom.pmf(d,n,p)*binom.sf(rejection(d)-1,d,q) for d in range(n+1))
 exact=calc(5/6);size=calc(.5);rng=np.random.default_rng(598);N=200000
 def sim(q):
  d=rng.binomial(n,p,N);w=rng.binomial(d,q);cut=np.array([rejection(i) for i in range(n+1)]);return float(np.mean(w>=cut[d]))
 a=sim(5/6);b=sim(.5);assert abs(a-exact)<.005 and abs(b-size)<.005 and exact>=.8 and size<=.05
 save('POWER.json',dict(n=n,lf_only=5/64,k0_only=1/64,exact_power=exact,exact_null_size=size,simulation_N=N,simulation_power=a,simulation_null_size=b,seed=598));clock('power_checkpoint')
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='controls':controls();power()
 elif mode=='pilot':
  sec=run('pilot',598000000,16);forecast=2*sec*16+1200;status='PASS' if forecast<5400 and forecast<LIMIT-clock('forecast') else 'BUDGET_STOP';save('PILOT_GATE.json',dict(status=status,seconds=sec,forecast_seconds_including_reserve=forecast));print(status)
 elif mode=='main':
  assert json.loads((D/'PILOT_GATE.json').read_text())['status']=='PASS';run('main',598100000,256)
