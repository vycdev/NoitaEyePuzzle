#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent saved-symbol audit; never imports historical drivers."""
import collections, hashlib, itertools, json, math, pathlib, random, statistics, sys, time
import numpy as np
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/k0_source_s2_matched_ladder_20261030')
O=pathlib.Path(__file__).resolve().parent
G=O/'generated'
STAGES=['development_physics']+['dose'+str(i) for i in range(6)]+['pilot']
ARMS=['M0','M1','M3','LATE','AIM','PLANT']
FIELDS=['id','trial','stage','control','language','dose','S']
def write(p,x): p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def digest(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def interval(x):
 x=sorted(x); n=len(x); return [x[max(0,math.ceil(.025*n)-1)],x[math.ceil(.975*n)-1]] if n else [None,None]
def counts(S):
 c=[0]*64;o=[0]*64;e=[0]*64;r=[0]*64;eligible=0
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b));d=0
  while d<n and a[d]==b[d]: d+=1
  if not 0<d<n: continue
  eligible+=1; alive=True
  for l in range(1,min(64,n-d-1)+1):
   eq=a[d+l]==b[d+l];o[l-1]+=1;c[l-1]+=eq
   if alive:
    r[l-1]+=1
    if eq:e[l-1]+=1;alive=False
 s=sum(c[:32]);return {'lag_counts':c,'opportunities':o,'events':e,'risk':r,'eligible':eligible,'S2':s,'E8':sum(c[:8])/s if s else None}
def boot(rows,key,size=None):
 pools=[[s[key] for s in rows if s['language']==l] for l in ('en','fi')]
 if any(not p or any(v is None for v in p) for p in pools):return [None,None]
 rng=np.random.default_rng(462005000)
 d=np.concatenate([rng.choice(p,(4000,len(p) if size is None else size//2),replace=True) for p in pools],axis=1)
 return interval(np.median(d,axis=1).tolist())
def cell(rows):
 def add(k):return [sum(r[k][i] for r in rows) for i in range(64)]
 e=add('events');r=add('risk');h=[sum(e[a:b])/sum(r[a:b]) if sum(r[a:b]) else None for a,b in [(0,4),(4,8)]]
 result={'n':len(rows),'undefined_E8':sum(x['E8'] is None for x in rows),'joint_shared':sum(x['joint'] is True for x in rows),'joint_unknown_shared':sum(x['joint'] is None for x in rows),'lag_counts':add('lag_counts'),'opportunities':add('opportunities'),'first_return':{'events':e,'risk':r,'hazard_1_4':h[0],'hazard_5_8':h[1],'H':h[1]/h[0] if h[0] and h[1] is not None else None}}
 for k in ('S2','E8'):
  v=[x[k] for x in rows];result[k]={'median':statistics.median(v) if all(x is not None for x in v) else None,'bootstrap95':boot(rows,k),'central95':interval([x for x in v if x is not None])}
 return result
def select(curves,ref):
 chosen={};status={}
 for a in ARMS:
  v=[x for x in curves[a] if 55<=x['S2']<=80]
  if v:chosen[a]=min(v,key=lambda x:(abs(x['S2']-67),x['dose']))['dose'];status[a]='S2_MATCH'
  else:status[a]='S2_UNREACHABLE'
 if 55<=ref<=80:chosen['REFRAIN']=1.;status['REFRAIN']='S2_MATCH_FIXED'
 else:status['REFRAIN']='S2_UNREACHABLE_FIXED'
 return chosen,status
def decision(checks,widths):return 'FAILED_CONTROL' if not all(checks.values()) else 'PILOT_STOP' if all(x>.07 for x in widths.values()) else 'PILOT_PASS'
def analyze(rows):
 by=collections.defaultdict(list)
 for r in rows: by[(r['stage'],r['id'])].append(r)
 cells={stage:{a:cell(v) for (s,a),v in by.items() if s==stage} for stage in STAGES}
 curves={a:[] for a in ARMS};bounds={a:[0.,1.] for a in ARMS}
 for i in range(6):
  for a in ARMS:
   rr=by[('dose'+str(i),a)]; ds={x['dose'] for x in rr};assert len(ds)==1
   d=ds.pop(); expected=0 if i==0 else 1 if i==1 else sum(bounds[a])/2;assert d==expected,(i,a,d,expected)
   c=cells['dose'+str(i)][a];curves[a].append({'dose':d,'S2':c['S2']['median'],'E8':c['E8']['median'],'E8_interval':c['E8']['bootstrap95'],'S2_interval':c['S2']['bootstrap95'],'joint':c['joint_shared'],'n':c['n']})
   if i>=2: bounds[a][0 if c['S2']['median']>67 else 1]=d
 chosen,status=select(curves,cells['dose0']['REFRAIN']['S2']['median'])
 assert select({a:[{k:v for k,v in x.items() if k!='E8'} for x in c] for a,c in curves.items()},cells['dose0']['REFRAIN']['S2']['median'])==(chosen,status)
 nat={r['trial']:r for r in by['pilot','NAT']};plant={r['trial']:r for r in by['pilot','PLANT_FULL']};assert nat.keys()==plant.keys()
 shifts={t:plant[t]['E8']-x['E8'] for t,x in nat.items()};rng=random.Random(462009000);pools=[[t for t,x in nat.items() if x['language']==l] for l in ('en','fi')]
 bs=[statistics.mean(shifts[rng.choice(p)] for p in pools for _ in p) for _ in range(4000)]; ci=interval(bs)
 widths={a:(lambda x:(x[1]-x[0])/2)(boot(by['pilot',a],'E8',32)) for a in chosen}; s2={a:cells['pilot'][a]['S2']['median'] for a in chosen}
 # Round-trip the declared artificial decimal fixture through JSON, preserving order.
 measurement=[]
 for j,t in enumerate(nat):
  x=json.loads(json.dumps({a:round(e*100) for a,e in [('NAT',.4+j/100),('PLANT',.3+j/100)]}));measurement.append(x['PLANT']/100-x['NAT']/100)
 checks={'NAT_window':.33<=cells['pilot']['NAT']['E8']['median']<=.60,'full_PLANT_drop':statistics.median(shifts.values())<=-.1 and ci[1]<0,'serialized_point10':all(abs(x+.1)<1e-12 for x in measurement),'matched_pilot_S2':all(50<=x<=85 for x in s2.values())}
 power={'verdict':decision(checks,widths),'checks':checks,'physical_plant':{'median_shift':statistics.median(shifts.values()),'mean_shift':statistics.mean(shifts.values()),'bootstrap95_mean_shift':ci,'paired_shifts':shifts},'measurement_shifts':measurement,'pilot_S2':s2,'projected32_halfwidth':widths,'main_authorized':decision(checks,widths)=='PILOT_PASS'}
 return {'cells':cells,'curves':curves,'chosen':chosen,'status':status,'power':power}
def export(dest):
 seals=json.loads((P/'SEALS.json').read_text());manifest={x['path']:x for x in json.loads((P/'GENERATED_MANIFEST.json').read_text())['files']};out=[];pins={}
 protocol=json.loads((P/'PROTOCOL.json').read_text())
 for st in STAGES:
  raw=P/'generated'/f'{st}_raw.jsonl';jobs=P/'generated'/f'{st}_jobs.json';scores=P/'generated'/st/'scores.jsonl'
  for f in (raw,jobs,scores):
   rel=str(f.relative_to(P)); d=digest(f);m=manifest[rel];assert d=={k:m[k] for k in ('bytes','sha256')};pins[rel]=d
  assert digest(raw)==seals[st]['raw'];assert digest(scores)==seals[st]['products']['scores.jsonl']
  js=json.loads(jobs.read_text()); expected={(j['id']+s,j['trial'],bool(s)):j for j in js for s in ('','_NULL')};assert len(expected)==2*len(js)
  rawrows=[json.loads(l) for l in raw.open()];scrows=[json.loads(l) for l in scores.open()];assert len(rawrows)==len(scrows)==len(expected)
  seen=set(); languages={}
  for q,z in zip(rawrows,scrows):
   k=(q['id'],q['trial'],q['control']);assert k in expected and k not in seen;seen.add(k);job=expected[k]
   assert q['stage']==st and q['dose']==job['dose'] and q['language'] in ('en','fi')
   assert all(q[k]==z[k] for k in FIELDS if k!='S');languages.setdefault(q['trial'],q['language']);assert languages[q['trial']]==q['language']
   x={k:q[k] for k in FIELDS};x.update(joint=z['joint'],hits=z['hits']);out.append(x)
  assert seen==set(expected);assert collections.Counter(languages.values())==({'en':1,'fi':1} if st=='development_physics' else {'en':4,'fi':4})
  if st.startswith('dose'): assert set(languages)==set(protocol['calibration']['trials'])
  if st=='pilot':assert set(languages)==set(protocol['pilot']['trials'])
 dest.mkdir(parents=True,exist_ok=False)
 with (dest/'projection.jsonl').open('w') as f:
  for x in out:f.write(json.dumps(x,separators=(',',':'))+'\n')
 write(dest/'pins.json',pins);return out
def tally(rows):
 out=[]
 for q in rows:
  x={k:v for k,v in q.items() if k!='S'};x.update(counts(q['S']));out.append(x)
 return out
def selftest():
 q=counts([[1,2,3,4,5],[1,9,3,0,5]]);assert q['S2']==2 and q['events'][:3]==[1,0,0] and q['risk'][:3]==[1,0,0]
 assert counts([[1,2],[1,3]])['E8'] is None
 assert interval([2,1])==[1,2]
 c={a:[{'dose':0,'S2':55},{'dose':1,'S2':79}] for a in ARMS};s,t=select(c,80);assert all(v==0 for v in s.values() if v!=1) and s['REFRAIN']==1
 assert decision({'x':False},{'x':1})=='FAILED_CONTROL' and decision({'x':True},{'x':.071})=='PILOT_STOP' and decision({'x':True},{'x':.07})=='PILOT_PASS'
 # Exhaustive two-stratum two-item sample pool: all 16 ordered paired draws.
 pool=[statistics.mean((a,b)) for a in [0,1] for b in [0,1]];assert sorted(pool)==[0,.5,.5,1]
 return 'PASS'
if __name__=='__main__':
 cmd=sys.argv[1]; start=time.monotonic()
 if cmd=='prepare':
  assert selftest()=='PASS'; rows=export(G/'pilot_preflight');t=tally(rows); subset=[x for x in t if (x['stage']=='dose0' and x['id'] in ('NAT','M0')) or (x['stage']=='pilot' and x['id'] in ('NAT','M0','PLANT_FULL'))];assert len(subset)==40
  for x in subset:assert len(x['risk'])==64
  write(O/'PRECHECK.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'selftest':'PASS','included_subset_records':len(subset),'projection_count':len(rows),'seconds':time.monotonic()-start,'forecast_twice_plus_1200':2*(time.monotonic()-start)+1200,'limits':'precheck does not yet compare saved counters or exercise complete reporting route'})
 elif cmd=='run':
  rows=export(G/'original');res=analyze(tally(rows));write(G/'numerical.json',res);write(O/'NUMERICAL_SEAL.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'projection':digest(G/'original'/'projection.jsonl'),'numerical':digest(G/'numerical.json'),'records':len(rows),'seconds':time.monotonic()-start})
 elif cmd=='rebuild':
  rows=export(G/'rebuild');res=analyze(tally(rows));write(G/'rebuilt.json',res);assert digest(G/'rebuilt.json')==digest(G/'numerical.json');print('empty rebuild PASS',len(rows))
 else:raise SystemExit('prepare | run | rebuild')
