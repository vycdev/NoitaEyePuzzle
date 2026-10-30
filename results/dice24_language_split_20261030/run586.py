import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json, pathlib, itertools, time, datetime, hashlib, subprocess, statistics, math, sys, collections
import floors586 as F
import study523 as old
from second523 import verify
from scipy.stats import nct, t
P=pathlib.Path(__file__).resolve().parent; R=P.parent.parent; G=P/'generated'; START=1793347015

def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(s):
 now=time.time(); z={'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':now-START};print(json.dumps(z),flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 if now-START>9900:raise TimeoutError(s)
def rows(path):return [json.loads(x) for x in path.read_text().splitlines()]
def lag(S):
 hits=[0]*64; opportunities=[0]*64
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b)); d=0
  while d<n and a[d]==b[d]:d+=1
  if not 0<d<n:continue
  for j in range(64):
   pos=d+j+1
   if pos<n:opportunities[j]+=1;hits[j]+=int(a[pos]==b[pos])
 bins=[(0,4),(4,8),(8,16),(16,32),(32,64)]; counts=[sum(hits[a:b]) for a,b in bins]; opp=[sum(opportunities[a:b]) for a,b in bins]; s=sum(hits[:32])
 return dict(S2=s,E8=sum(hits[:8])/s if s else None,counts=counts,bin_opportunities=opp,occupancy=[c/o if o else None for c,o in zip(counts,opp)],lag_counts=hits,opportunities=opportunities)
def score(q):
 v=lag(q['S']); graph=F.count(q['S'],q['H']);dec=F.decide(graph); v.update(graph);v.update(dec)
 v['corner']=v['joint'] is True and 45<=v['S2']<=95 and ((v['E8'] is not None and v['E8']<=.30) or (v['occupancy'][0] is not None and v['occupancy'][1] is not None and v['occupancy'][0]<=6/144 and v['occupancy'][1]>=8/144))
 return {k:q[k] for k in ('id','trial','language','book','control')}|v

def jobs(base,n):
 by=[[t for t in range(base,base+1000) if (t%9<3)==(l=='en')][:n] for l in ('en','fi')]
 return [dict(id=a,trial=t,stage='pilot' if base==586000000 else 'main') for pair in zip(*by) for t in pair for a in ('K0','DICE24')]
def gen(js,dest):
 save(dest.with_suffix('.jobs.json'),js); env=os.environ.copy();env.update(EDIT_NAMESPACE='523000000',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1',NOITA_DATA_ROOT=str(R))
 cmd=['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(dest.with_suffix('.jobs.json')),str(dest),str(START+9900)]
 subprocess.run(cmd,cwd=R,env=env,check=True,stdout=subprocess.DEVNULL,stderr=(dest.with_suffix('.log')).open('w'))
def audit(qs):
 by={(q['trial'],q['id']):q for q in qs}; out=[];chars=0
 for q in qs:
  if q['control']:old.null_verify(q,by[q['trial'],q['parent_id']])
  else:chars+=verify(q)
  v=score(q); prior=old.score(q)
  assert v['lag_counts']==prior['lag_counts'] and v['opportunities']==prior['opportunities']
  for k in ('passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures'):assert v[k]==prior[k],(q['id'],q['trial'],k)
  assert all((v['hits'][k] is True)==prior['hits'][k] for k in F.T) and (v['joint'] is True)==prior['joint'] and v['corner']==prior['group_corner']
  out.append(v)
 return out,chars

def control():
 # Predeclared independent hand calculations, including absent forks and truncated opportunities.
 cases=[('no_fork',[[0,1],[2,1]],0,None,0),('lag2',[[0,1,2,3],[0,4,5,3]],1,1.0,2),('lag9',[[0,1]+list(range(2,11)),[0,30]+list(range(20,28))+[10]],1,0.0,9),('truncated',[[0,1],[0,2]],0,None,0)]
 result=[]
 for name,S,s,e,lagindex in cases:
  z=lag(S); assert z['S2']==s and z['E8']==e and (not lagindex or z['lag_counts'][lagindex-1]==1); result.append({'case':name,'expected_S2':s,'expected_E8':e,'observed':z})
 truth=F.truth();save(P/'CONTROLS.json',{'hands':result,'truth':truth,'status':'PASS'})

def main():
 clock('before_controls');control();clock('controls_checkpoint')
 # Replay exact saved carriers, using the original seed and source namespace.
 src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon30_nondeck_machines_20261030/generated/pilot')
 saved=rows(src/'packets.jsonl'); specs=[]
 for id in ('K0','DICE24'):
  for q in [x for x in saved if x['id']==id and not x['control']][:2]:specs.append({k:q[k] for k in ('id','trial','stage')})
 specs.sort(key=lambda x:(x['trial'],x['id']));gen(specs,G/'controls.jsonl'); replay=rows(G/'controls.jsonl'); baseline={(x['id'],x['trial']):x for x in saved}
 assert all(q==baseline[q['id'],q['trial']] for q in replay); ar,chars=audit(replay)
 oldscores={(x['id'],x['trial']):x for x in rows(src/'scores.jsonl')}
 for a in ar:
  b=oldscores[a['id'],a['trial']];assert a['S2']==b['S2'] and a['E8']==b['E8'] and a['lag_counts']==b['lag_counts'] and a['opportunities']==b['opportunities'] and (a['joint'] is True)==b['joint'] and a['corner']==b['group_corner']
 save(P/'REPLAY_CONTROLS.json',{'status':'PASS','originals':specs,'carriers':len(replay),'independent_physical_characters':chars})
 clock('controls_replay_checkpoint');clock('before_pilot'); start=time.monotonic();gen(jobs(586000000,8),G/'pilot.jsonl');qs=rows(G/'pilot.jsonl');rs,chars=audit(qs);save(G/'pilot_scores.json',rs);duration=time.monotonic()-start
 # t-test power for fixed alternative; independent paired block differences.
 checks={};
 for lang in ('en','fi'):
  by={(x['id'],x['trial']):x for x in rs if x['language']==lang};ts=sorted(x['trial'] for x in rs if x['language']==lang and x['id']=='K0');valid=[by['K0',x]['E8']-by['DICE24',x]['E8'] for x in ts if by['K0',x]['E8'] is not None and by['DICE24',x]['E8'] is not None]; sd=statistics.stdev(valid) if len(valid)>1 else None;power=float(nct.sf(t.ppf(.95,15),15,.15*4/sd)) if sd and len(valid)>1 else None
  checks[lang]={'n':len(ts),'undefined_pairs':len(ts)-len(valid),'paired_differences':valid,'sd':sd,'power_n16':power}
 # Simulated paired normal fixture, explicitly fixed effect and noise; whole blocks.
 import random
 rng=random.Random(586000999);wins=0
 for _ in range(1000):
  vals=[rng.gauss(.15,.16) for i in range(16)]; stat=statistics.mean(vals)/(statistics.stdev(vals)/4);wins+=stat>t.ppf(.95,15)
 fixture=wins/1000; forecast=duration*4
 gate='PASS' if fixture>=.8 and all(x['undefined_pairs']<=1 and x['power_n16'] is not None and x['power_n16']>=.8 for x in checks.values()) else 'UNPOWERED'
 if gate=='PASS' and forecast>5400:gate='BUDGET_STOP'
 save(P/'PILOT_GATE.json',{'status':gate,'checks':checks,'fixture':{'description':'fixed synthetic whole-block normal paired return-shift differences, mean .15 SD .16, one-sided t test','successes':wins,'simulations':1000,'power':fixture},'seconds':duration,'twice_main_forecast_seconds':forecast,'physical_characters':chars,'carriers':len(qs),'sampler_failures':0})
 clock('pilot_checkpoint');print(gate,flush=True)
 if gate=='PASS':
  clock('before_main');gen(jobs(586100000,16),G/'main.jsonl');q=rows(G/'main.jsonl');r,c=audit(q);save(G/'main_scores.json',r);save(P/'MAIN_CHECKPOINT.json',{'carriers':len(q),'physical_characters':c});clock('main_checkpoint')
if __name__=='__main__':main()
