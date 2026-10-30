"""Step462 one-worker frozen dose ladder. Synthetic sources only."""
import inherited as B
from inherited import Path, json, math, statistics, random, copy, subprocess, time
import numpy as np
from scipy.stats import beta, binomtest
OUT=B.OUT; GEN=B.GEN; ROOT=B.ROOT
DOSED=['M0','M1','M3','LATE','AIM','PLANT']; ARMS=B.ARMS
CTX={'phase':'main','matched':DOSED+['REFRAIN'],'controls':True}
base_score=B.score

def first_returns(S):
 e=[0]*64;r=[0]*64
 for i,a in enumerate(S):
  for b in S[i+1:]:
   d=B.C.lcp(a,b)
   if not 0<d<min(len(a),len(b)):continue
   for L in range(1,min(65,min(len(a),len(b))-d)):
    r[L-1]+=1
    if a[d+L]==b[d+L]:e[L-1]+=1;break
 return dict(events=e,risk=r)

def score(q):
 z=base_score(q)
 if q.get('artificial'):z['first_returns']=q['measurements'].get('first_returns',dict(events=[0]*64,risk=[36]*64))
 else:
  z['first_returns']=first_returns(q['S'])
  if not q['control']:assert z['first_returns']==q['first_returns']
 z['dose']=q.get('dose',0 if q['id'].startswith('NAT') else 1)
 return z
B.score=score

def interval(v):
 v=sorted(v);n=len(v)
 return [v[max(0,math.ceil(.025*n)-1)],v[math.ceil(.975*n)-1]] if n else [None,None]

def bootstrap(ss,name,size=None,reps=4000):
 rng=np.random.default_rng(462005000);pools=[[s[name] for s in ss if s['language']==l] for l in ('en','fi')]
 if any(not p or any(x is None for x in p) for p in pools):return [None,None]
 draws=np.concatenate([rng.choice(p,(reps,len(p) if size is None else size//2),replace=True) for p in pools],axis=1)
 return interval(np.median(draws,axis=1).tolist())

def corner(s):return s['E8'] is not None and s['E8']<=.227 and 55<=s['S2']<=80 and s['joint'] is True

def cell(ss):
 n=len(ss);j=sum(s['joint'] is True for s in ss)
 ci=[0. if j==0 else float(beta.ppf(.025,j,n-j+1)),1. if j==n else float(beta.ppf(.975,j+1,n-j))]
 z=dict(n=n,joint=j,joint95_CP=ci,corner=sum(corner(s) for s in ss),floors={k:sum(s['hits'][k] is True for s in ss) for k in B.FLOORS},unknowns={k:sum(s['hits'][k] is None for s in ss) for k in B.FLOORS},doubles=sum(s['doubles'] for s in ss),conflicts=sum(s['triangle_failures'] for s in ss))
 for k in ['E8','S2','triangle_agreements']:
  xs=[s[k] for s in ss];z[k]=dict(median=statistics.median(xs) if all(x is not None for x in xs) else None,bootstrap95=bootstrap(ss,k),central95=interval([x for x in xs if x is not None]))
 z['lag_counts']=[sum(s['lag_counts'][L] for s in ss) for L in range(64)]
 z['opportunities']=[sum(s['opportunities'][L] for s in ss) for L in range(64)]
 e=[sum(s['first_returns']['events'][L] for s in ss) for L in range(64)];r=[sum(s['first_returns']['risk'][L] for s in ss) for L in range(64)]
 h=[sum(e[u:v])/sum(r[u:v]) if sum(r[u:v]) else None for u,v in [(0,4),(4,8)]]
 z['first_return']=dict(events=e,risk=r,hazard_1_4=h[0],hazard_5_8=h[1],H=h[1]/h[0] if h[0] and h[1] is not None else None,definition='first post-divergence return only; pooled events / at-risk pair clocks; H=h5_8/h1_4')
 return z

def holm(tests):
 ordered=sorted(tests,key=lambda k:(tests[k],k));last=0.;out={}
 for rank,k in enumerate(ordered):last=max(last,min(1.,tests[k]*(len(ordered)-rank)));out[k]=dict(raw_p=tests[k],holm_p=last)
 return out

def finalizer(ss,arms,failed=False):
 cells={a:cell([s for s in ss if s['id']==a]) for x in arms for a in (x,x+'_NULL')}
 matched=[a for a in CTX['matched'] if a in arms];tests={}
 for a in matched:
  xs=[s['E8'] for s in ss if s['id']==a];n=sum(x!=.227 for x in xs)
  for direction in ['above','below']:
   k=sum((x>.227 if direction=='above' else x<.227) for x in xs)
   tests[a+':'+direction]=float(binomtest(k,n,.5,alternative='greater').pvalue) if n else 1.
 best=min(matched,key=lambda a:(-cells[a]['corner'],cells[a]['E8']['median'],abs(cells[a]['S2']['median']-67),a)) if matched else None
 if failed or not CTX.get('controls',True) or any(c['doubles'] or c['conflicts'] for c in cells.values()):v='FAILED_CONTROL'
 elif CTX['phase']=='calibration' and not matched:v='NO_S2_MATCH'
 elif CTX['phase']=='pilot' and CTX.get('power_stop',False):v='PILOT_STOP'
 elif CTX['phase']!='main':v='DEVELOPMENT' if CTX['phase']=='calibration' else 'PILOT_PASS'
 elif best and cells[best+'_NULL']['corner']>=cells[best]['corner']:v='NULL_REACHES'
 elif matched and all(cells[a]['E8']['bootstrap95'][0]>.227 for a in matched):v='NO_SOURCE_ESCAPE'
 elif any(cells[a]['E8']['median']<=.227 and 55<=cells[a]['S2']['median']<=80 and cells[a]['joint']>=10 for a in matched):v='SOURCE_ESCAPE'
 else:v='SOURCE_PARTIAL'
 return dict(verdict=v,cells=cells,matched=matched,best=best,holm_E8_tests=holm(tests),context=copy.deepcopy(CTX))
B.finalizer=finalizer

def render(z):
 ls=['# K0 S2-matched source ladder — numerical report','',f"Verdict: **{z['verdict']}**. Synthetic supplied-key sources only; no unknown readable text sought.",'','|Arm|E8 median [bootstrap95]|S2 median [bootstrap95]|Joint [exact binomial95]|Corner|','|---|---|---|---|---|']
 for a,c in z['cells'].items():ls.append(f"|{a}|{c['E8']['median']} {c['E8']['bootstrap95']}|{c['S2']['median']} {c['S2']['bootstrap95']}|{c['joint']}/{c['n']} {c['joint95_CP']}|{c['corner']}|")
 return '\n'.join(ls)+'\n'
B.render=render

def run(name,trials,doses,phase='calibration',nulls=True):
 B.clock(name+' before draw');check_freeze()
 jobs=[dict(id=a,dose=d,trial=t,stage=name) for t in trials for a,d in doses.items()]
 src=GEN/(name+'_jobs.json');B.save(src,jobs);raw=GEN/(name+'_raw.jsonl')
 with (GEN/(name+'.log')).open('x') as f:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(raw),str(time.time()+min(3600,B.CAP-B.clock(name+' worker budget')-900))],env=B.environment(),cwd=ROOT,stdout=f,stderr=f,check=True)
 CTX.update(phase=phase,matched=[a for a in doses if a!='NAT'],controls=True,power_stop=False)
 z,ss=B.export_finalize(B.rows(raw),list(doses),trials,GEN/name)
 B.save(OUT/(name.upper()+'.json'),z);B.save(OUT/(name.upper()+'_VALIDATION.json'),B.read(GEN/name/'validation.json'))
 B.clock(name+' checkpoint');print(json.dumps(dict(stage=name,S2={a:c['S2']['median'] for a,c in z['cells'].items() if not a.endswith('_NULL')})),flush=True)
 return z,ss

def check_freeze():
 if (OUT/'FREEZE.json').exists():
  for x in B.read(OUT/'FREEZE.json')['pins']:assert B.pin(x['path'])==x

def fixture(e8,s2,joint=True,doubles=0):
 counts=[0]*64;early=round(e8*s2)
 for j in range(early):counts[j%8]+=1
 for j in range(s2-early):counts[8+j%24]+=1
 v=dict(lag_counts=counts,opportunities=[360]*64,S2=s2,E8=early/s2,doubles=doubles,triangle_failures=0,closure_status='EXACT',b=1.,Q=None,**B.FLOORS)
 if not joint:v['passages']=0
 v['hits'],v['joint']=B.G.reduce(v,B.G.BASE)
 for k in B.MARG:v[k]=0.
 return v

def rehearse():
 B.clock('Stage0 before rehearsal');receipts=[]
 for branch in ['FAILED_CONTROL','NULL_REACHES','NO_SOURCE_ESCAPE','SOURCE_ESCAPE','SOURCE_PARTIAL','NO_S2_MATCH','PILOT_STOP']:
  raw=[];trials=B.balanced(462000000,32)
  for j,t in enumerate(trials):
   for a in ['NAT','M0','NAT_NULL','M0_NULL']:
    orig=a=='M0';null=a=='M0_NULL';e=.5;s2=60
    if branch=='SOURCE_ESCAPE' and orig:e=.1
    if branch=='NULL_REACHES' and (orig or null):e=.1
    if branch=='NO_SOURCE_ESCAPE' and orig and j<3:e=.1
    if branch=='SOURCE_PARTIAL' and orig:e=.2 if j<16 else .3
    if branch=='SOURCE_PARTIAL' and orig and j<3:e=.1
    raw.append(dict(id=a,trial=t,language='en' if t%9<3 else 'fi',stage='rehearsal',control=a.endswith('_NULL'),artificial=True,measurements=fixture(e,s2,doubles=1 if branch=='FAILED_CONTROL' and orig and j==0 else 0)))
  CTX.update(phase='calibration' if branch=='NO_S2_MATCH' else 'pilot' if branch=='PILOT_STOP' else 'main',matched=[] if branch=='NO_S2_MATCH' else ['M0'],controls=True,power_stop=branch=='PILOT_STOP')
  # Compute the fixture's own summary before exporter: misses are preparation bugs.
  prepared=finalizer([score(q) for q in raw],['NAT','M0']);assert prepared['verdict']==branch,(branch,prepared['verdict'])
  z,ss=B.export_finalize(raw,['NAT','M0'],trials,GEN/('rehearsal_'+branch))
  zz,_=B.export_finalize(raw,['NAT','M0'],trials,GEN/('rebuild_'+branch))
  assert z==zz==prepared and z['verdict']==branch
  assert (GEN/('rehearsal_'+branch)/'report.md').read_bytes()==(GEN/('rebuild_'+branch)/'report.md').read_bytes()
  for fault in ['missing','duplicate','score']:
   qs=copy.deepcopy(raw);ts=copy.deepcopy(ss)
   if fault=='missing':qs.pop()
   if fault=='duplicate':qs.append(qs[0]);ts.append(ts[0])
   if fault=='score':ts[0]['S2']+=1
   try:B.validate(qs,ts,['NAT','M0'],trials)
   except (AssertionError,KeyError):pass
   else:raise AssertionError('fault accepted '+fault)
  receipts.append(dict(branch=branch,status='PASS',fixture_precomputed=prepared['verdict'],best_original_corner=z['cells']['M0']['corner'],best_null_corner=z['cells']['M0_NULL']['corner']))
 B.save(OUT/'REHEARSAL.json',dict(status='PASS',branches=receipts,empty_rebuilds=7,rejected_corruptions=21,recorded_repairs=[]));B.clock('Stage0 rehearsal checkpoint')

def calibrate():
 trials=B.balanced(462001000,8);curves={a:[] for a in DOSED};bounds={a:[0.,1.] for a in DOSED}
 for k in range(6):
  doses={a:0. if k==0 else 1. if k==1 else sum(bounds[a])/2 for a in DOSED}
  z,ss=run('dose'+str(k),trials,{'NAT':0.,**doses,**({'REFRAIN':1.} if k==0 else {})})
  if k==0:refrain=copy.deepcopy(z['cells']['REFRAIN']);B.save(OUT/'REFRAIN_DEVELOPMENT.json',refrain)
  for a,d in doses.items():
   c=z['cells'][a];s=c['S2']['median'];curves[a].append(dict(dose=d,S2=s,E8=c['E8']['median'],E8_interval=c['E8']['bootstrap95'],S2_interval=c['S2']['bootstrap95'],joint=c['joint'],n=c['n']))
   if k>=2:
    if s>67:bounds[a][0]=d
    else:bounds[a][1]=d
  B.save(OUT/'DOSE_CURVES.json',curves)
 selected={};status={}
 for a,curve in curves.items():
  valid=[v for v in curve if 55<=v['S2']<=80]
  if valid:selected[a]=min(valid,key=lambda v:(abs(v['S2']-67),v['dose']))['dose'];status[a]='S2_MATCH'
  else:status[a]='S2_UNREACHABLE'
 # REFRAIN is fixed, not dose-selected; it remains a matched candidate by instruction.
 if 55<=refrain['S2']['median']<=80:selected['REFRAIN']=1.;status['REFRAIN']='S2_MATCH_FIXED'
 else:status['REFRAIN']='S2_UNREACHABLE_FIXED'
 B.save(OUT/'DOSE_SELECTION.json',dict(chosen=selected,status=status,selection_fields=['S2','dose'],rule='min abs(S2 median-67) among observed [55,80]; tie lower dose',development_trials=trials))
 B.clock('Stage1 dose calibration checkpoint');return selected

def power(ss,selected):
 nat={s['trial']:s for s in ss if s['id']=='NAT'};plant={s['trial']:s for s in ss if s['id']=='PLANT_FULL'}
 # PLANT_FULL packets are a distinct paired control at full dose.
 shifts={t:plant[t]['E8']-nat[t]['E8'] for t in nat};rng=random.Random(462009000);pools=[[t for t in nat if nat[t]['language']==l] for l in ('en','fi')]
 bs=[statistics.mean(shifts[rng.choice(p)] for p in pools for _ in p) for _ in range(4000)]
 physical=dict(median_shift=statistics.median(shifts.values()),mean_shift=statistics.mean(shifts.values()),bootstrap95_mean_shift=interval(bs),paired_shifts=shifts)
 raw=[]
 for j,t in enumerate(nat):
  for a,e in [('NAT',.4+j/100),('PLANT',.3+j/100)]:
   for suffix in ['', '_NULL']:raw.append(dict(id=a+suffix,trial=t,stage='measurement',language=nat[t]['language'],control=bool(suffix),artificial=True,measurements=fixture(e,100)))
 CTX.update(phase='pilot',matched=['PLANT'],controls=True,power_stop=False)
 _,ps=B.export_finalize(raw,['NAT','PLANT'],list(nat),GEN/'measurement_plant')
 ds=[next(s['E8'] for s in ps if s['id']=='PLANT' and s['trial']==t)-next(s['E8'] for s in ps if s['id']=='NAT' and s['trial']==t) for t in nat]
 measured=all(abs(d+.1)<1e-12 for d in ds)
 widths={a:(lambda ci:(ci[1]-ci[0])/2)(bootstrap([s for s in ss if s['id']==a],'E8',size=32)) for a in selected}
 s2={a:statistics.median(s['S2'] for s in ss if s['id']==a) for a in selected}
 checks=dict(NAT_window=.33<=statistics.median(s['E8'] for s in nat.values())<=.60,full_PLANT_drop=physical['median_shift']<=-.1 and physical['bootstrap95_mean_shift'][1]<0,serialized_point10=measured,matched_pilot_S2=all(50<=v<=85 for v in s2.values()))
 ok=all(checks.values());stop=all(v>.07 for v in widths.values())
 z=dict(verdict='FAILED_CONTROL' if not ok else 'PILOT_STOP' if stop else 'PILOT_PASS',checks=checks,physical_plant=physical,measurement_shifts=ds,pilot_S2=s2,projected32_halfwidth=widths,method='4000 language-stratified bootstrap draws of16+16 from pilot4+4, percentile95 half-range',main_authorized=ok and not stop)
 B.save(OUT/'POWER.json',z);return z

if __name__=='__main__':
 cmd=B.sys.argv[1]
 if cmd=='rehearse':rehearse()
 elif cmd=='calibrate':calibrate()
 elif cmd=='pilot':
  selected=B.read(OUT/'DOSE_SELECTION.json')['chosen'];doses={'NAT':0.,**selected,'PLANT_FULL':1.}
  z,ss=run('pilot',B.balanced(462010000,8),doses,'pilot');p=power(ss,selected)
  CTX.update(phase='pilot',matched=list(selected),controls=all(p['checks'].values()),power_stop=p['verdict']=='PILOT_STOP')
  z=finalizer(ss,list(doses));B.save(OUT/'PILOT_FINALIZED.json',z);(OUT/'PILOT_REPORT.md').write_text(render(z));B.clock('Stage2 pilot power checkpoint');print(json.dumps(p),flush=True)
 elif cmd=='main':
  assert B.read(OUT/'POWER.json')['main_authorized'];selected=B.read(OUT/'DOSE_SELECTION.json')['chosen'];run('main',B.balanced(462100000,32),{'NAT':0.,**selected},'main')
