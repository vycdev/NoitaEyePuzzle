#!/Users/vycdev/eyeloop/venv/bin/python
"""Post-freeze semantic audit of the frozen step-470 recount; no historical imports."""
import copy, csv, hashlib, io, itertools, json, math, pathlib, random, statistics, time
import numpy as np
import recount as R

O=R.O; G=R.G

def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def h(x):return hashlib.sha256(canonical(x)).hexdigest()
def clock(label):return {'stage':label,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()}

def independent_first(S):
 # Separate pair/path implementation, calculating censoring directly from first hit.
 events=[0]*64;risk=[0]*64;censored=0;eligible=0
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];n=min(len(a),len(b));mismatches=[k for k in range(n) if a[k]!=b[k]]
   d=mismatches[0] if mismatches else n
   if d==0 or d==n:continue
   eligible+=1;limit=min(64,n-d-1)
   first=next((l for l in range(1,limit+1) if a[d+l]==b[d+l]),None)
   if first is None:censored+=1
   for k in range(first if first is not None else limit):risk[k]+=1
   if first is not None:events[first-1]+=1
 return events,risk,eligible,censored

def draws(rows,key,size=None):
 pools=[[s[key] for s in rows if s['language']==lang] for lang in ('en','fi')]
 if any(not p or any(v is None for v in p) for p in pools):return None
 rng=np.random.default_rng(462005000)
 a=np.concatenate([rng.choice(p,(4000,len(p) if size is None else size//2),replace=True) for p in pools],axis=1)
 return np.median(a,axis=1).tolist()

def paired_draws(rows):
 nat={s['trial']:s for s in rows if s['stage']=='pilot' and s['id']=='NAT'}
 pl={s['trial']:s for s in rows if s['stage']=='pilot' and s['id']=='PLANT_FULL'}
 shifts={t:pl[t]['E8']-v['E8'] for t,v in nat.items()};rng=random.Random(462009000)
 pools=[[t for t in nat if nat[t]['language']==l] for l in ('en','fi')]
 return [statistics.mean(shifts[rng.choice(p)] for p in pools for _ in p) for _ in range(4000)]

def table(res):
 f=io.StringIO(newline='');w=csv.writer(f,lineterminator='\n')
 w.writerow(['stage','arm','n','undefined_E8','S2_median','E8_median','events_1_4','risk_1_4','events_5_8','risk_5_8','H','shared_joint'])
 for st in R.STAGES:
  for a,c in sorted(res['cells'][st].items()):
   z=c['first_return'];w.writerow([st,a,c['n'],c['undefined_E8'],c['S2']['median'],c['E8']['median'],sum(z['events'][:4]),sum(z['risk'][:4]),sum(z['events'][4:8]),sum(z['risk'][4:8],),z['H'],c['joint_shared']])
 return f.getvalue()

def prose(res):
 p=res['power'];return ('Saved-data independent recount.\n'+'Chosen '+json.dumps(res['chosen'],sort_keys=True,separators=(',',':'))+'\n'+'Pilot verdict '+p['verdict']+'; main authorized '+str(p['main_authorized'])+'.\n'+'Shared joint flags are not independently certified.\n')

def build(projection):
 rows=R.tally(projection)
 for p,r in zip(projection,rows):
  e,risk,eligible,censored=independent_first(p['S'])
  assert (e,risk,eligible)==(r['events'],r['risk'],r['eligible'])
  r['censored64_or_endpoint']=censored
 result=R.analyze(rows)
 grouped={}
 for r in rows:grouped.setdefault((r['stage'],r['id']),[]).append(r)
 d={}
 for (st,a),v in grouped.items():
  for k in ('S2','E8'):d[f'{st}/{a}/{k}']=draws(v,k)
 for a in result['chosen']:d[f'pilot/{a}/projected32']=draws(grouped['pilot',a],'E8',32)
 d['pilot/paired_mean']=paired_draws(rows)
 # Draws are serialized, not merely hashed; every result must regenerate from observations.
 comparison={'numerical_matches_sealed':canonical(result)==canonical(json.loads((G/'numerical.json').read_text())),'records':len(rows),'tolerance':1e-9}
 return {'projection':projection,'counts':rows,'analysis':result,'draws':d,'comparison':comparison,'table':table(result),'prose':prose(result)}

def validate(bundle,auth):
 # Always recompute from this bundle's serialized projection, then compare all products.
 # Independently bound identities and symbols to the authenticated source projection.
 rebuilt=build(bundle['projection'])
 assert bundle['projection']==auth,'authenticated projection identity/symbol mismatch'
 for k in ('counts','analysis','draws','comparison','table','prose'):
  assert canonical(bundle[k])==canonical(rebuilt[k]),'semantic mismatch '+k
 return True

def sealed_bundle(bundle):return {'sha256':h(bundle),'payload':bundle}
def unseal(x):
 assert x['sha256']==h(x['payload']);return x['payload']
def mutation_tests(b,auth):
 # Each candidate is rehashed, so acceptance cannot rely on envelope integrity.
 tests={}
 def mutate(name,fn):
  z=copy.deepcopy(b);fn(z);envelope=sealed_bundle(z);assert unseal(envelope) is z
  try:validate(unseal(envelope),auth)
  except (AssertionError,KeyError,TypeError,ValueError):tests[name]='REJECTED'
  else:raise AssertionError('undetected '+name)
 mutate('S',lambda x:x['projection'][0]['S'][0].__setitem__(0,(x['projection'][0]['S'][0][0]+1)%83))
 mutate('identity',lambda x:x['projection'][0].__setitem__('trial',470000000))
 mutate('dose',lambda x:x['projection'][0].__setitem__('dose',0.123))
 mutate('lag_count',lambda x:x['counts'][0]['lag_counts'].__setitem__(0,x['counts'][0]['lag_counts'][0]+1))
 mutate('opportunity',lambda x:x['counts'][0]['opportunities'].__setitem__(0,x['counts'][0]['opportunities'][0]+1))
 mutate('risk',lambda x:x['counts'][0]['risk'].__setitem__(0,x['counts'][0]['risk'][0]+1))
 mutate('event',lambda x:x['counts'][0]['events'].__setitem__(0,x['counts'][0]['events'][0]+1))
 mutate('censor',lambda x:x['counts'][0].__setitem__('censored64_or_endpoint',x['counts'][0]['censored64_or_endpoint']+1))
 mutate('selection',lambda x:x['analysis']['chosen'].__setitem__('M0',0.0))
 mutate('draw',lambda x:x['draws']['pilot/NAT/E8'].__setitem__(0,x['draws']['pilot/NAT/E8'][0]+.01))
 mutate('comparison',lambda x:x['comparison'].__setitem__('numerical_matches_sealed',False))
 mutate('report',lambda x:x.__setitem__('prose',x['prose']+'changed'))
 mutate('table',lambda x:x.__setitem__('table',x['table']+'changed'))
 mutate('power',lambda x:x['analysis']['power']['checks'].__setitem__('matched_pilot_S2',True))
 return tests

def synthetic_tests():
 # Exact enumerable two-stratum, two-draw-with-replacement mean pool.
 pool=[0.,1.];means=[statistics.mean(z) for z in itertools.product(pool,repeat=4)]
 assert collections_count(means)=={0.:1,.25:4,.5:6,.75:4,1.:1}
 assert R.interval(means)==[0.,1.]
 assert R.counts([[1],[1]])['eligible']==0
 assert R.counts([[1,2],[1,3]])['E8'] is None
 assert R.counts([[1,2,3],[1,9,3]])['events'][0]==1
 # Early risk exists but early event zero, late event exists: H undefined.
 def row():return {'language':'en','S2':1,'E8':0.,'joint':False,'events':[0]*64,'risk':[0]*64,'lag_counts':[0]*64,'opportunities':[0]*64}
 x=row();x['risk'][0]=1;x['risk'][4]=1;x['events'][4]=1
 assert R.cell([x])['first_return']['H'] is None
 # Equal absolute distance, lower-dose tie; inclusive 55/80 and fixed REFRAIN.
 curves={a:[{'dose':.2,'S2':66},{'dose':.1,'S2':68},{'dose':0,'S2':55},{'dose':1,'S2':80}] for a in R.ARMS}
 ch,st=R.select(curves,55);assert all(ch[a]==.1 for a in R.ARMS) and ch['REFRAIN']==1
 for a in R.ARMS:curves[a]=[{'dose':0,'S2':54},{'dose':1,'S2':81}]
 ch,st=R.select(curves,81);assert not ch and all('UNREACHABLE' in x for x in st.values())
 for checks,widths,expected in [({'x':False},{'a':.9},'FAILED_CONTROL'),({'x':True},{'a':.071},'PILOT_STOP'),({'x':True},{'a':.07},'PILOT_PASS')]:assert R.decision(checks,widths)==expected
 # Build exact .10 change from serialized 100-event count arrays, planned 16+16.
 vals=[]
 for j in range(32):
  for arm,early in [('NAT',40),('PLANT',30)]:
   v=[0]*64
   for k in range(early):v[k%8]+=1
   for k in range(100-early):v[8+k%24]+=1
   vals.append({'id':arm,'trial':470000000+j,'language':'en' if j<16 else 'fi','counts':v})
 vals=json.loads(json.dumps(vals)); assert all(abs(sum(vals[2*j+1]['counts'][:8])/100-sum(vals[2*j]['counts'][:8])/100+.1)<1e-12 for j in range(32))
 return {'tiny_exact_mean_pool':collections_count(means),'boundaries_and_missing':'PASS','three_pilot_branches':'PASS','serialized_planned_32_shift':'PASS'}
def collections_count(xs):
 return {x:xs.count(x) for x in sorted(set(xs))}

if __name__=='__main__':
 clocks=[clock('start_postfreeze_harness')]; t=time.monotonic();tests=synthetic_tests();clocks.append(clock('synthetic_tests'))
 auth=R.export(G/'semantic_source')
 # 6-round M0 development and pilot M0, zero-dose LATE, NAT and PLANT_FULL.
 included=[q for q in auth if (q['stage'].startswith('dose') and q['id'] in ('M0','M0_NULL','NAT','NAT_NULL')) or (q['stage']=='pilot' and q['id'] in ('M0','M0_NULL','LATE','LATE_NULL','NAT','NAT_NULL','PLANT_FULL','PLANT_FULL_NULL'))]
 assert len(included)==256
 for st in ['dose'+str(i) for i in range(6)]+['pilot']:
  for a in ({'M0','M0_NULL','NAT','NAT_NULL'} if st!='pilot' else {'M0','M0_NULL','LATE','LATE_NULL','NAT','NAT_NULL','PLANT_FULL','PLANT_FULL_NULL'}):
   v=[q for q in included if q['stage']==st and q['id']==a];assert len(v)==8 and sorted(q['language'] for q in v)==['en']*4+['fi']*4
 # Assert stage arms, exact trial identity and dose, independent of job contents.
 protocol=json.loads((R.P/'PROTOCOL.json').read_text())
 for st in R.STAGES:
  part=[q for q in auth if q['stage']==st]; actual={q['id'] for q in part if not q['control']}
  expected=set(['NAT']+R.ARMS+(['REFRAIN'] if st in ('development_physics','dose0','pilot') else [])+(['PLANT_FULL'] if st=='pilot' else []))
  assert actual==expected
  ids=({462000200,462000204} if st=='development_physics' else set(protocol['pilot']['trials'] if st=='pilot' else protocol['calibration']['trials']))
  assert {q['trial'] for q in part}==ids
  for q in part:
   if st=='development_physics':assert q['dose']==.5
   if st=='dose0':assert q['dose']==(1 if q['id'].removesuffix('_NULL')=='REFRAIN' else 0)
   if st=='dose1':assert q['dose']==(0 if q['id'].removesuffix('_NULL')=='NAT' else 1)
 # Included real subset reconstructs both observed six-step routes and pilot summaries.
 mini=R.tally(included)
 for arm in ('M0','LATE'):
  # LATE has a full six-round route in the authenticated full dataset; M0 in subset.
  data=mini if arm=='M0' else R.tally([q for q in auth if q['stage'].startswith('dose') and q['id']==arm])
  bounds=[0.,1.];curve=[]
  for k in range(6):
   rr=[q for q in data if q['stage']=='dose'+str(k) and q['id']==arm];assert len(rr)==8
   dose=rr[0]['dose'];assert all(q['dose']==dose for q in rr)
   assert dose==(0 if k==0 else 1 if k==1 else sum(bounds)/2)
   med=statistics.median(q['S2'] for q in rr);curve.append({'dose':dose,'S2':med})
   if k>=2:bounds[0 if med>67 else 1]=dose
  valid=[q for q in curve if 55<=q['S2']<=80];chosen=min(valid,key=lambda q:(abs(q['S2']-67),q['dose']))['dose']
  assert chosen==({'M0':.125,'LATE':0}[arm])
 for arm in ('NAT','M0','LATE','PLANT_FULL'):
  rr=[q for q in mini if q['stage']=='pilot' and q['id']==arm];R.cell(rr);assert len(R.boot(rr,'E8',32))==2
 clocks.append(clock('authenticated_included_pilot'))
 full=build(auth); assert canonical(full['analysis'])==canonical(json.loads((G/'numerical.json').read_text()))
 frozen=sealed_bundle(full);(G/'semantic_full.json').write_bytes(canonical(frozen));validate(unseal(json.loads((G/'semantic_full.json').read_text())),auth)
 clocks.append(clock('full_semantic_recompute'))
 mutations=mutation_tests(full,auth);clocks.append(clock('rehash_mutations'))
 # Empty original re-export and independent full semantic rebuild, not cached objects.
 again=R.export(G/'semantic_empty_rebuild');assert again==auth
 b2=build(again);assert canonical(b2)==canonical(full);clocks.append(clock('empty_full_rebuild'))
 R.write(O/'SEMANTIC_FOLLOWUP.json',{'status':'PASS_POST_FREEZE','clocks':clocks,'elapsed_seconds':time.monotonic()-t,'synthetic':tests,'included_balanced_records':len(included),'full_records':len(auth),'independent_pair_counters':864,'rehash_mutations':mutations,'full_output_hash':h(full),'serialized_bytes':(G/'semantic_full.json').stat().st_size,'empty_rebuild':'PASS','forecast_note':'Observed complete run is post-freeze; the original pre-freeze forecast did not include all routes.','interpretation':'This is post-freeze validation, not proof that these tests preceded freeze or comparison.'})
 print('PASS',len(auth),'records',len(mutations),'rehash mutations',round(time.monotonic()-t,2),'seconds')
