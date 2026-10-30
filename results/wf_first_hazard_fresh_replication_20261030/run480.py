from common419 import *
import numpy as np
import study419 as inherited
from physical419 import codec
from itertools import combinations

ARMS=['K0','WF11','WFD11']; IDS=[a+s for a in ARMS for s in ('','_NULL')]
PILOT=balanced(480300000,8); MAIN=balanced(480400000,32)
SEED=480050000; POWER=480060000

def counter_a(S):
 first=[0]*64; risk=[0]*64; hits=[0]*64; opp=[0]*64
 for x,y in combinations(S,2):
  n=min(len(x),len(y));d=next((i for i in range(n) if x[i]!=y[i]),n)
  if not 0<d<n:continue
  alive=True
  for k in range(1,min(64,n-d-1)+1):
   hit=x[d+k]==y[d+k];opp[k-1]+=1;hits[k-1]+=hit
   if alive:
    risk[k-1]+=1
    if hit:first[k-1]+=1;alive=False
 return dict(first=first,risk=risk,hits=hits,opportunity=opp)

def counter_b(S):
 out={k:[0]*64 for k in ('first','risk','hits','opportunity')}
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   x,y=S[i],S[j];n=min(len(x),len(y));d=0
   while d<n and x[d]==y[d]:d+=1
   if d==0 or d==n:continue
   eq=[int(a==b) for a,b in zip(x[d+1:min(n,d+65)],y[d+1:min(n,d+65)])]
   for k in range(64):
    if k>=len(eq):break
    out['opportunity'][k]+=1;out['hits'][k]+=eq[k]
    if not any(eq[:k]):out['risk'][k]+=1;out['first'][k]+=eq[k]
 return out

def measure(q):
 z=counter_a(q['S']);s2=sum(z['hits'][:32]);z.update(id=q['id'],trial=q['trial'],language=q['language'],S2=s2,E8=sum(z['hits'][:8])/s2 if s2 else None)
 # The inherited graph detector produces the context floors; hazard counts above are independent.
 f=inherited.score(q);z['floors']=f['hits'];z['joint']=f['joint'];z['closure_status']=f['closure_status']
 if not q['control']:
  k=q['key'];z['distinct_actions']=len(set(map(tuple,k['actions'])));z['alphabet']=len(k['read']);z['identical_forks']=sum(k['actions'][q['pt'][i][d]]==k['actions'][q['pt'][j][d]] for i,j in combinations(range(9),2) for d in [next(t for t,(x,y) in enumerate(zip(q['pt'][i],q['pt'][j])) if x!=y)])
 return z

def verify(q):
 k=q['key'];n=len(k['deck']);assert sorted(k['deck'])==list(range(n));assert len(set(k['read']))==len(k['read'])
 for a,tape in enumerate(k['tapes']):
  perm=list(range(n))
  for x,y in tape:perm[x],perm[y]=perm[y],perm[x]
  assert [k['S'][x] for x in perm]==k['actions'][a]
  assert sorted(k['actions'][a])==list(range(n))
  assert all(k['actions'][a][s]!=k['read'][a] for s in k['read'])
 for p,c in zip(q['pt'],q['S']):assert codec(k,p)==c and codec(k,c,True)==p
 return sum(map(len,q['pt']))

def check(qs,ss,trials):
 expected={(a,t) for a in IDS for t in trials};assert len(qs)==len(ss)==len(expected)
 assert {(q['id'],q['trial']) for q in qs}==expected
 by={(q['id'],q['trial']):q for q in qs};chars=0
 for q,s in zip(qs,ss):
  assert (q['id'],q['trial'])==(s['id'],s['trial']) and s==measure(q)
  assert counter_b(q['S'])=={k:s[k] for k in ('first','risk','hits','opportunity')}
  assert all(a!=b for x in q['S'] for a,b in zip(x,x[1:]))
  if q['control']:inherited.verify_null(q,by[q['parent_id'],q['trial']])
  else:
   assert hashlib.sha256(json.dumps(q['key'],separators=(',',':')).encode()).hexdigest()==q['key_hash']
   assert hashlib.sha256(json.dumps(q['pt'],separators=(',',':')).encode()).hexdigest()==q['source_hash']
   chars+=verify(q)
 for t in trials:
  assert len({by[a,t]['source_hash'] for a in IDS})==1
  assert len({by[a,t]['language'] for a in IDS})==1
  assert by['K0',t]['language']==('fi' if t%9>=3 else 'en') or by['K0',t]['stage']=='rehearsal'
 return chars

def pooled(a):
 sums={k:np.array([x[k] for x in a],dtype=np.int64).sum(axis=0) for k in ('first','risk','hits','opportunity')}
 def rate(lo,hi):
  n=int(sums['first'][lo:hi].sum());d=int(sums['risk'][lo:hi].sum());return n/d if d else None
 e,l=rate(0,4),rate(4,8);H=l/e if e and l is not None else None
 return {**{k:v.tolist() for k,v in sums.items()},'h14':e,'h58':l,'H':H,'S2':int(sums['hits'][:32].sum()),'E8':int(sums['hits'][:8].sum())/int(sums['hits'][:32].sum()) if sums['hits'][:32].sum() else None}

def indices(langs,n,rng,draws):
 return np.concatenate([rng.choice(np.flatnonzero(np.array(langs)==l),(draws,n//2),replace=True) for l in ('en','fi')],axis=1)

def hdraw(arr,ix):
 f=arr[0][ix].sum(axis=1);r=arr[1][ix].sum(axis=1)
 with np.errstate(divide='ignore',invalid='ignore'):
  return (f[:,4:8].sum(axis=1)/r[:,4:8].sum(axis=1))/(f[:,:4].sum(axis=1)/r[:,:4].sum(axis=1))

def arrays(ss,trials):
 by={(s['id'],s['trial']):s for s in ss};return {a:(np.array([by[a,t]['first'] for t in trials]),np.array([by[a,t]['risk'] for t in trials])) for a in IDS}

def interval(x):
 good=np.isfinite(x);return {'unconditional95':np.quantile(x,[.025,.975]).tolist() if good.all() else None,'undefined':int((~good).sum()),'conditional95':np.quantile(x[good],[.025,.975]).tolist() if good.any() else None}

def product(ss,trials):
 by={(s['id'],s['trial']):s for s in ss};langs=[by['K0',t]['language'] for t in trials];assert langs.count('en')==langs.count('fi')==len(trials)//2
 rng=np.random.default_rng(SEED);ix=indices(langs,len(trials),rng,2000);ar=arrays(ss,trials); draws={a:hdraw(ar[a],ix) for a in IDS};cells={}
 for a in IDS:
  rows0=[by[a,t] for t in trials];z=pooled(rows0);z['bootstrap_H']=interval(draws[a]);z['median_E8']=statistics.median([s['E8'] for s in rows0 if s['E8'] is not None]);z['median_S2']=statistics.median(s['S2'] for s in rows0);z['floor_counts']={k:sum(s['floors'][k] for s in rows0) for k in FLOORS};z['joint_floors']=sum(s['joint'] for s in rows0)
  if not a.endswith('_NULL'):z['identical_forks']=sum(s['identical_forks'] for s in rows0);z['forks']=36*len(rows0);z['distinct_action_range']=[min(s['distinct_actions'] for s in rows0),max(s['distinct_actions'] for s in rows0)]
  cells[a]=z
 p=cells['WFD11']['H'];q=cells['WF11']['H'];delta=p-q if p is not None and q is not None else None;ci=interval(draws['WFD11']-draws['WF11']);w=cells['WF11']['bootstrap_H'];return dict(cells=cells,primary={'estimate':delta,**ci},shape='HAZARD_SHAPE_MISMATCH' if w['unconditional95'] is not None and w['unconditional95'][1]<1 else 'NOT_ESTABLISHED',indices_sha256=hashlib.sha256(ix.tobytes()).hexdigest())

def power(ss,trials):
 by={(s['id'],s['trial']):s for s in ss};langs=[by['K0',t]['language'] for t in trials];ar=arrays(ss,trials);rng=np.random.default_rng(POWER);outer=indices(langs,32,rng,200);success=0;undefined=0
 for o in outer:
  inner=indices(['en']*16+['fi']*16,32,rng,400);v=hdraw((ar['WFD11'][0][o],ar['WFD11'][1][o]),inner)-hdraw((ar['WF11'][0][o],ar['WF11'][1][o]),inner)
  if not np.isfinite(v).all():undefined+=1
  elif np.quantile(v,.025)>0:success+=1
 return dict(success=success,outer=200,inner=400,power=success/200,undefined_datasets=undefined,rule='paired 95% lower endpoint > 0; any undefined draw fails')

def prose(p):
 return json.dumps({'primary':p['primary'],'shape':p['shape'],'arms':{k:{x:v[x] for x in ['H','h14','h58','E8','S2','floor_counts','joint_floors']} for k,v in p['cells'].items()}},sort_keys=True,indent=2,allow_nan=False)+'\n'

def generate(name,trials,stage=None):
 clock(name+' generation start');jobs=[dict(id=a,trial=t,stage=stage or name,control=False,make_null=True) for t in trials for a in ARMS];j=GEN/(name+'_jobs.json');d=GEN/(name+'_packets.jsonl');j.write_text(json.dumps(jobs)+'\n');e=env();e['EDIT_NAMESPACE']='480000000'
 with (GEN/(name+'.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker450.cjs'),str(j),str(d),str(time.time()+6000)],env=e,cwd=ROOT,stdout=f,stderr=f,timeout=6000,check=True)
 qs=rows(d);ss=[measure(q) for q in qs];stream(GEN/(name+'_scores.jsonl'),ss)
 # Freeze before independent counter and aggregation.
 save(name.upper()+'_SEAL.json',dict(before_reference_counter_and_aggregation=True,pins=[pin(d),pin(GEN/(name+'_scores.jsonl'))]))
 chars=check(qs,ss,trials);p=product(ss,trials);(GEN/(name+'_product.json')).write_text(json.dumps(p,sort_keys=True,allow_nan=False)+'\n');(GEN/(name+'_prose.txt')).write_text(prose(p))
 save(name.upper()+'_VALIDATION.json',dict(status='PASS',physical_characters=chars,groups=len(trials),two_counters=True,source_pairing=True,all_reader_pairs=True));clock(name+' route complete');return qs,ss,p

def controls():
 # Explicit two-body schedules: first equality at each specified lag, including censoring.
 for event in [1,4,5,8,64,None]:
  x=[0]*67;y=[0]+[1]*66
  if event:y[1+event]=0
  if event==4:y[8]=0
  a=counter_a([x,y]);assert a==counter_b([x,y]);assert sum(a['first'])==int(event is not None)
  if event:assert a['first'][event-1]==1 and sum(a['risk'])==event
  else:assert sum(a['risk'])==64
 assert sum(counter_a([[0,0,0],[0,1,2]])['risk'])==1
 assert sum(counter_a([[0,1],[1,1]])['risk'])==0
 assert sum(counter_a([[0,1],[0,1]])['risk'])==0
 assert pooled([dict(first=[0]*64,risk=[0]*64,hits=[0]*64,opportunity=[0]*64)])['H'] is None
 # 32 balanced whole-group instrument with reproducible positive contrast vs null.
 def fake(e,l):
  f=[0]*64;r=[100]*64;f[0]=e;f[4]=l;return dict(first=f,risk=r,hits=f,opportunity=r)
 base=[fake(20,20) for _ in range(32)];alt=[fake(20,4) for _ in range(32)]
 rng=np.random.default_rng(480070000);ix=indices(['en']*16+['fi']*16,32,rng,2000)
 def ar(v):return (np.array([x['first'] for x in v]),np.array([x['risk'] for x in v]))
 no_effect=interval(hdraw(ar(base),ix)-hdraw(ar(base),ix));effect=interval(hdraw(ar(base),ix)-hdraw(ar(alt),ix))
 assert no_effect['unconditional95'][0]<=0 and effect['unconditional95'][0]>0
 save('CONTROLS.json',dict(status='PASS',cases=['events1,4,5,8,64','no event','short censor','d0','identical','two returns','zero early risk','32-group alternative instrument'],instrument={'null95':no_effect['unconditional95'],'alternative95':effect['unconditional95'],'meaning':'32 balanced whole groups; primary decision changes; not physical power'}))

def freeze():
 clock('freeze before controls');controls();files=['run480.py','common419.py','physical419.py','triangle419.py','study419.py','counters426.py','canonical419.cjs','block_null419.cjs','keys406.cjs','keys419.cjs','keys426.cjs','keys437.cjs','keys450.cjs','worker450.cjs','INPUT_CLOSURE.json']
 for p in read('INPUT_CLOSURE.json')['files']:assert pin(p['path'])==p
 save('PROTOCOL.json',dict(before_pilot=True,arms=ARMS,pilot=PILOT,main=MAIN,namespace=480000000,bootstrap_seed=SEED,bootstrap_draws=2000,power_seed=POWER,outer=200,inner=400,threshold=.8,pins=[pin(OUT/f) for f in files],null='one inherited block null per original, mixing uncertified',definition='d first difference; eligible 0<d<min length; k=1..min(64,min length-d-1); first/risk censored after first equality; pooled H=h5-8/h1-4',runtime='twice measured full main-plus-rebuild estimate must fit, with 900 seconds reserved'))
 clock('freeze complete')

def preflight():
 trials=balanced(480010000,2);q,s,p=generate('preflight',trials);q2,s2,p2=generate('preflight_rebuild',trials,stage='preflight')
 assert q==q2 and s==s2 and p==p2 and prose(p)==prose(p2)
 faults=[]
 for label in ['ciphertext','risk','event','arm','missing','duplicate','report']:
  a=copy.deepcopy(q);b=copy.deepcopy(s);report=prose(p)
  if label=='ciphertext':a[0]['S'][0][25]=(a[0]['S'][0][25]+1)%83
  if label=='risk':b[0]['risk'][0]+=1
  if label=='event':b[0]['first'][0]+=1
  if label=='arm':a[0]['id']='WFD11'
  if label=='missing':a.pop();b.pop()
  if label=='duplicate':a[-1]=copy.deepcopy(a[0]);b[-1]=copy.deepcopy(b[0])
  if label=='report':report=report.replace('h14','hXX',1)
  # Reserialize and rehash mutated artifacts before semantic validation.
  pa=GEN/('fault_'+label+'_packets.jsonl');pb=GEN/('fault_'+label+'_scores.jsonl');stream(pa,a);stream(pb,b);sha=[pin(pa)['sha256'],pin(pb)['sha256'],hashlib.sha256(report.encode()).hexdigest()]
  try:
   check(rows(pa),rows(pb),trials);assert report==prose(product(rows(pb),trials))
  except (AssertionError,KeyError,ValueError,IndexError):faults.append(dict(mutation=label,rejected=True,sha256=sha))
  else:raise AssertionError('accepted '+label)
 save('PREFLIGHT.json',dict(status='PASS',route='generation, physical, counters, bootstrap, prose, full empty rebuild',mutations=faults))
 clock('preflight complete')

def run():
 freeze();preflight();begin=clock('pilot start');q,s,p=generate('pilot',PILOT);pw=power(s,PILOT);elapsed=clock('pilot power complete')-begin
 # Empty-storage complete route rebuild, including sources, packets, physics, counters, product and prose.
 t=clock('pilot rebuild start');q2,s2,p2=generate('pilot_rebuild',PILOT,stage='pilot');reb=clock('pilot rebuild complete')-t
 assert q==q2 and s==s2 and p==p2 and prose(p)==prose(p2)
 remaining=10800-clock('pilot decision')-900;forecast=2*(elapsed+reb)*4
 decision=dict(status='PASS' if pw['power']>=.8 and forecast<=remaining else 'PILOT_STOP',pilot_power=pw,pilot_seconds=elapsed,rebuild_seconds=reb,twice_main_and_rebuild_forecast_seconds=forecast,remaining_after_delivery_reserve=remaining,empty_rebuild='PASS');save('PILOT_DECISION.json',decision)
 if decision['status']!='PASS':return
 q,s,p=generate('main',MAIN);q2,s2,p2=generate('main_rebuild',MAIN,stage='main');assert q==q2 and s==s2 and p==p2 and prose(p)==prose(p2);save('MAIN_REBUILD.json',dict(status='PASS',packet_score_bootstrap_and_prose_identical=True))
if __name__=='__main__':run()
