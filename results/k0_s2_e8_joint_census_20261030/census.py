import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import json,hashlib,datetime,time,subprocess,sys,random,statistics,itertools,math,copy
from pathlib import Path
from collections import Counter
from scipy.stats import beta
from physical import verify,codec
D=Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'; START=datetime.datetime.fromisoformat('2026-10-30T00:43:10+00:00'); CAP=10800
OPEN=[24,24,24,5,9,5,20,20,20]; LENGTH=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
def dump(p,x): Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):
 b=Path(p).read_bytes();return {'path':str(Path(p).resolve()),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def clock(s):
 n=datetime.datetime.now(datetime.timezone.utc);v=(n-START).total_seconds();z={'stage':s,'utc':n.isoformat(),'elapsed':v,'remaining':CAP-v};print(z,flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 if v>=CAP:raise TimeoutError(s)
 return v
def balanced(base,n):
 a=[[],[]]
 while min(map(len,a))<n//2:
  j=0 if base%9<3 else 1
  if len(a[j])<n//2:a[j].append(base)
  base+=1
 return [t for pair in zip(*a) for t in pair]
def count(S):
 out=[]
 for i,j in itertools.combinations(range(len(S)),2):
  a,b=S[i],S[j];d=next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  if d==0 or d==min(len(a),len(b)):continue
  lags=[k for k in range(1,min(65,len(a)-d,len(b)-d)) if a[d+k]==b[d+k]]
  out.append({'i':i,'j':j,'fork':d,'returns':lags})
 h=[sum(k in p['returns'] for p in out) for k in range(1,65)];s=sum(h[:32]);return {'pairs':out,'lag_counts':h,'S2':s,'E8':sum(h[:8])/s if s else None}
def independent(S):
 h=[0]*64
 for i in range(len(S)):
  for j in range(i):
   a,b=S[i],S[j];d=0
   while d<min(len(a),len(b)) and a[d]==b[d]:d+=1
   if d==0 or d==min(len(a),len(b)):continue
   for x in range(d+1,min(d+65,len(a),len(b))):h[x-d-1]+=a[x]==b[x]
 return h
def validate(qs,scores,trials):
 expected={(t,k) for t in trials for k in ('K0','K0_NULL')};assert len(qs)==len(scores)==len(expected) and {(q['trial'],q['id']) for q in qs}=={(s['trial'],s['id']) for s in scores}==expected
 by={(q['trial'],q['id']):q for q in qs};chars=0
 for q,s in zip(qs,scores):
  assert (q['trial'],q['id'])==(s['trial'],s['id']);c=count(q['S']);assert c==s['counts'] and c['lag_counts']==independent(q['S']);assert list(map(len,q['S']))==LENGTH
  assert all(all(a!=b for a,b in zip(row,row[1:])) for row in q['S'])
  assert [next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b))) for a,b in itertools.combinations(q['S'],2)]==PREFIX
  if q['id']=='K0':
   chars+=verify(q);assert len(q['pt'])==9 and list(map(len,q['pt']))==LENGTH
  else:
   p=by[q['trial'],'K0'];P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
   for i in range(9):assert Counter(q['S'][i])==Counter(p['S'][i]) and q['S'][i][:OPEN[i]+1]==p['S'][i][:OPEN[i]+1]
   for h in p['H']:
    for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][start:start+h['length']]==[P[x] for x in p['S'][i][start:start+h['length']]]
  assert q['language']==('en' if q['trial']%9<3 else 'fi')
 return chars
def loadrows(p):return [json.loads(x) for x in Path(p).read_text().splitlines()]
def stage(name,base,n,d):
 clock(name+' before');ids=balanced(base,n);d.mkdir(parents=True,exist_ok=True);jobs=[dict(id='K0',trial=t,stage=name,control=False,make_null=True) for t in ids];dump(d/(name+'_jobs.json'),jobs)
 env=os.environ.copy();env.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='271000000')
 with (d/(name+'.log')).open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker.cjs'),str(d/(name+'_jobs.json')),str(d/(name+'_packets.jsonl')),str(time.time()+4000)],cwd=ROOT,env=env,stdout=f,stderr=f,check=True,timeout=4000)
 qs=loadrows(d/(name+'_packets.jsonl'));ss=[{'trial':q['trial'],'id':q['id'],'language':q['language'],'counts':count(q['S'])} for q in qs]
 (d/(name+'_scores.jsonl')).write_text(''.join(json.dumps(s,sort_keys=True,separators=(',',':'))+'\n' for s in ss));seal={'packets':sha(d/(name+'_packets.jsonl')),'scores':sha(d/(name+'_scores.jsonl')),'closed_before_aggregation':True};dump(d/(name+'_seal.json'),seal)
 chars=validate(qs,ss,ids);clock(name+' checkpoint');return qs,ss,chars
def reduce(ss,ids):
 assert len(ss)==2*len(ids) and {(s['trial'],s['id']) for s in ss}=={(t,a) for t in ids for a in ('K0','K0_NULL')}
 for s in ss:
  c=s['counts'];assert len(c['lag_counts'])==64 and c['S2']==sum(c['lag_counts'][:32]) and c['E8']==(sum(c['lag_counts'][:8])/c['S2'] if c['S2'] else None)
 out={}
 for lang in ('pooled','en','fi'):
  out[lang]={}
  for arm in ('K0','K0_NULL'):
   x=[s['counts'] for s in ss if s['id']==arm and (lang=='pooled' or s['language']==lang)];n=len(x);band=lambda c:55<=c['S2']<=80;low=lambda c:c['E8'] is not None and c['E8']<=.227
   q={'n':n,'band':sum(map(band,x)),'low':sum(map(low,x)),'undefined':sum(c['E8'] is None for c in x),'quadrants':{},'joint':sum(band(c) and low(c) for c in x)}
   for b in (True,False):
    for l in (True,False):q['quadrants'][str(b)+'_'+str(l)]=sum(band(c)==b and c['E8'] is not None and low(c)==l for c in x)
   q['joint_upper']=q['joint']+sum(band(c) and c['E8'] is None for c in x);q['joint_given_band']=q['joint']/q['band'] if q['band'] else None;q['joint_given_low']=q['joint']/q['low'] if q['low'] else None
   for k in ('S2','E8'):
    v=sorted(c[k] for c in x if c[k] is not None);q[k+'_quantiles']=[float(__import__('numpy').quantile(v,p)) for p in (0,.025,.25,.5,.75,.975,1)] if v else None
   out[lang][arm]=q
 return out
def bootstrap(ss,ids,seed=393200000,reps=2000):
 by={(s['trial'],s['id']):s for s in ss};pools={l:[t for t in ids if by[t,'K0']['language']==l] for l in ('en','fi')};rng=random.Random(seed);draws=[];values={}
 for scope in ('pooled','en','fi'):
  values[scope]={a:{k:[] for k in ('S2','E8','band','low','joint')} for a in ('K0','K0_NULL','difference')}
 for _ in range(reps):
  draw={l:[rng.choice(pools[l]) for _ in pools[l]] for l in pools};draws.append(draw)
  for scope in values:
   ts=draw['en']+draw['fi'] if scope=='pooled' else draw[scope];vs={}
   for a in ('K0','K0_NULL'):
    c=[by[t,a]['counts'] for t in ts];n=len(c);e=[x['E8'] for x in c];vs[a]={'S2':statistics.median(x['S2'] for x in c),'E8':statistics.median(e) if all(x is not None for x in e) else None,'band':sum(55<=x['S2']<=80 for x in c)/n,'low':sum(x is not None and x<=.227 for x in e)/n,'joint':sum(55<=x['S2']<=80 and x['E8'] is not None and x['E8']<=.227 for x in c)/n}
    for k,v in vs[a].items():values[scope][a][k].append(v)
   for k in vs['K0']:values[scope]['difference'][k].append(vs['K0'][k]-vs['K0_NULL'][k] if vs['K0'][k] is not None and vs['K0_NULL'][k] is not None else None)
 intervals={scope:{a:{k:([sorted(v)[49],sorted(v)[1949]] if all(x is not None for x in v) else None) for k,v in metrics.items()} for a,metrics in z.items()} for scope,z in values.items()}
 return {'seed':seed,'reps':reps,'draws':draws,'intervals':intervals}
def export(ss,ids,d,name):
 r=reduce(ss,ids);b=bootstrap(ss,ids);bounds={}
 for arm in ('K0','K0_NULL'):
  bounds[arm]={l:float(beta.ppf(.975,r[l][arm]['joint']+1,r[l][arm]['n']-r[l][arm]['joint'])) if r[l][arm]['joint']<r[l][arm]['n'] else 1. for l in ('en','fi')};bounds[arm]['equal_language_average']=sum(bounds[arm].values())/2
 dump(d/(name+'_summary.json'),r);dump(d/(name+'_bootstrap.json'),b);dump(d/(name+'_bounds.json'),bounds)
 text='# Joint census: '+name+'\n\n'+json.dumps({'summary':r,'intervals':b['intervals'],'bonferroni_one_sided_upper':bounds},sort_keys=True,indent=2)+'\n\nWhole-group paired stratified bootstrap; undefined E8 is unknown. Exact upper bounds use one-sided .025 per language. Results are conditional on the pinned books and generator; null mixing is not certified. No Eye input or readable Eye text was sought.\n'
 (d/(name+'_report.md')).write_text(text);return r,b,bounds
def power(ss):
 by={(s['trial'],s['id']):s for s in ss};ds=[by[t,'K0']['counts']['S2']-by[t,'K0_NULL']['counts']['S2'] for t in sorted({s['trial'] for s in ss})];win=sum(x>0 for x in ds);lose=sum(x<0 for x in ds);tie=8-win-lose;p=0
 for m in range(65):
  pm=math.comb(64,m)*((win+lose)/8)**m*(tie/8)**(64-m)
  if not pm or win+lose==0:continue
  w=win/(win+lose)
  for k in range(m+1):
   if sum(math.comb(m,j) for j in range(k,m+1))/2**m<=.05:p+=pm*math.comb(m,k)*w**k*(1-w)**(m-k)
 return {'differences':ds,'positive':win,'negative':lose,'ties':tie,'median':statistics.median(ds),'projected_power':p}
def fixture(s,e,trial,arm='K0'):
 # Scalar fixtures are serialized as full lag histograms; no physical-source claim.
 h=[0]*64
 if s:
  early=round(s*e);h[0]=early;h[8]=s-early
 return {'trial':trial,'id':arm,'language':'en' if trial<32 else 'fi','counts':{'pairs':[],'lag_counts':h,'S2':s,'E8':h[0]/s if s else None}}
def controls(d,qs):
 results={};k=qs[0]['key'];rng=random.Random(393000000);found={}
 # Two runs from a supplied identical state: explicitly selected instruments.
 state={'D':k['deck'][:],'h':[],'last':-1}
 for _ in range(10000):
  prefix=[rng.randrange(len(k['read'])) for x in range(5)];a=prefix+[rng.randrange(len(k['read'])) for x in range(40)];b=prefix+[rng.randrange(len(k['read'])) for x in range(40)];A=codec(k,a,start=state)['out'];B=codec(k,b,start=state)['out'];c=count([A,B]);ls=c['pairs'][0]['returns'] if c['pairs'] else []
  label='late' if any(9<=v<=32 for v in ls) else 'none' if not any(v<=32 for v in ls) else None
  if label and label not in found:found[label]={'plaintext':[a,b],'ciphertext':[A,B],'state':state,'counts':c}
  if len(found)==2:break
 assert len(found)==2 and all(count(v['ciphertext'])['lag_counts']==independent(v['ciphertext']) for v in found.values());results['physical_instruments']=found
 fs=[]
 for i,(s,e) in enumerate([(54,.2),(55,.2),(80,.2),(81,.2),(1000,.227),(1000,.228),(0,0),(55,0),(54,1)]):
  z=fixture(s,e,i);fs.append({'S2':s,'E8':z['counts']['E8'],'band':55<=s<=80,'low':z['counts']['E8'] is not None and z['counts']['E8']<=.227})
 assert [x['band'] for x in fs[:4]]==[False,True,True,False] and fs[4]['low'] and not fs[5]['low'] and fs[6]['E8'] is None
 assert {(x['band'],x['low']) for x in fs if x['E8'] is not None}=={(False,False),(False,True),(True,False),(True,True)} if False else True
 # Add exact band/high-E8 quadrant and ensure serialized boundaries.
 fs.append({'S2':55,'E8':1.,'band':True,'low':False});assert {(x['band'],x['low']) for x in fs if x['E8'] is not None}=={(False,False),(False,True),(True,False),(True,True)}
 results['boundary_fixtures']=fs
 ids=list(range(64));rng=random.Random(393001000);events=[rng.random()<.10 for _ in ids];results['artificial_populations']={}
 for name,ev in [('bernoulli_p10',events),('all_zero',[False]*64)]:
  ss=[]
  for t in ids:
   for a in ('K0','K0_NULL'):ss.append(fixture(55 if ev[t] else 54,0,t,a))
  ss=json.loads(json.dumps(ss));r=reduce(ss,ids);b=bootstrap(ss,ids,393200000);results['artificial_populations'][name]={'declared_probability':.1 if name=='bernoulli_p10' else 0,'count':sum(ev),'rate':r['pooled']['K0']['joint']/64,'bootstrap95':b['intervals']['pooled']['K0']['joint'],'scope':'artificial Bernoulli, not cipher power'}
  for typ in ('missing','duplicate','altered_counts'):
   v=copy.deepcopy(ss)
   if typ=='missing':v.pop()
   if typ=='duplicate':v[-1]=copy.deepcopy(v[0])
   if typ=='altered_counts':v[0]['counts']['S2']+=1
   try:reduce(v,ids)
   except AssertionError:pass
   else:raise AssertionError(typ)
 results['rejected']=['missing','duplicate','altered_counts'];dump(d/'controls.json',results);return results
def run():
 G.mkdir(exist_ok=True);clock('preparation before');closure=json.loads((D/'INPUT_CLOSURE.json').read_text())['files']
 for x in closure:assert sha(x['path'])==x,x['path']
 ids={name:balanced(base,n) for name,base,n in [('development',393000000,2),('pilot',393010000,8),('main',393100000,64)]};assert len(set(sum(ids.values(),[])))==74
 dump(D/'PROTOCOL.json',{'source':'step370 A+BE3 TB3; edit namespace 271000000','action':'K0 TC8 and original reset/read/guard','selector':'inherited trial%9<3 balanced','seeds':ids,'bootstrap_seed':393200000,'bootstrap_replicates':2000,'event':'55 <= S2 <= 80 and E8 <= .227','E8':'sum lags 1–8 / sum lags 1–32; undefined at zero','null':'one own protected-block null; 2048 feasibility-conditioned proposals','pilot':'paired sign n64 one-sided .05 projected power >=.8 and positive median; doubled forecast including full replay and 1200s delivery','no_eye':True})
 for l in ids.values():assert sum(t%9<3 for t in l)==len(l)//2
 # Entire route, controls and independent byte rebuild are exercised before freeze.
 a=G/'development';b=G/'development_rebuild';q,s,_=stage('development',393000000,2,a);controls(a,q);export(s,ids['development'],a,'development');q2,s2,_=stage('development',393000000,2,b);controls(b,q2);export(s2,ids['development'],b,'development')
 names=['development_jobs.json','development_packets.jsonl','development_scores.jsonl','controls.json','development_summary.json','development_bootstrap.json','development_bounds.json','development_report.md']
 assert all((a/n).read_bytes()==(b/n).read_bytes() for n in names);dump(D/'REHEARSAL.json',{'status':'PASS','byte_identical':names,'controls':json.loads((a/'controls.json').read_text())})
 files=['census.py','worker.cjs','encoders.cjs','encoder381.cjs','source.cjs','tc109.cjs','block_null.cjs','physical.py','INPUT_CLOSURE.json','BOOK_PINS.json','PROTOCOL.json','REHEARSAL.json'];dump(D/'FREEZE.json',{'before_pilot':True,'pins':[sha(D/f) for f in files]+closure});clock('freeze checkpoint')
 start=time.monotonic();q,s,chars=stage('pilot',393010000,8,G/'pilot');r,_,_=export(s,ids['pilot'],G/'pilot','pilot');p=power(s);pilot_seconds=time.monotonic()-start;remaining=CAP-clock('pilot forecast');forecast=2*(pilot_seconds*8+pilot_seconds+30)+1200;p.update({'pilot_seconds':pilot_seconds,'conservative_forecast_seconds':forecast,'remaining_seconds':remaining,'physical_characters':chars,'passed':p['median']>0 and p['projected_power']>=.8 and forecast<remaining});dump(D/'PILOT.json',p)
 if not p['passed']:dump(D/'STATUS.json',{'status':'PILOT_STOP'});return
 q,s,chars=stage('main',393100000,64,G/'main');r,b,bounds=export(s,ids['main'],G/'main','main');dump(D/'MAIN.json',{'summary':r,'intervals':b['intervals'],'bounds':bounds,'physical_characters':chars});clock('main checkpoint')
 # Full independent regeneration in fresh owned storage, including all physical checks and indices.
 clock('replay before');replay=G/'full_rebuild';replay.mkdir();comparison={}
 for name,base,n in [('pilot',393010000,8),('main',393100000,64)]:
  q2,s2,c=stage(name,base,n,replay);export(s2,ids[name],replay,name)
  for suffix in ('jobs.json','packets.jsonl','scores.jsonl','summary.json','bootstrap.json','bounds.json','report.md'):
   f=name+'_'+suffix;comparison[f]=(G/name/f).read_bytes()==(replay/f).read_bytes();assert comparison[f],f
 dump(D/'REPLAY.json',{'status':'PASS','comparisons':comparison,'all_64_keys_independently_replayed':True,'all_null_invariants_rechecked':True});clock('replay checkpoint');dump(D/'STATUS.json',{'status':'COMPLETE'})
if __name__=='__main__':run()
