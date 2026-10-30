"""Step474, one-worker synthetic two-lever experiment. All science is task-local."""
import metrics474 as L
B=L.B
from inherited474 import *
import numpy as np
from scipy.stats import beta
O=OUT;P=load('physical474',O/'physical419.py')
KEYS=['K0','OR4','OR3','OR2','OR1','OR0'];CANDIDATES=KEYS[1:]
oldvalidate=B.validate

def validate(qs,ss,arms,trials):
 z=oldvalidate(qs,ss,arms,trials)
 for q in qs:
  if not q.get('artificial') and not q['control']:assert P.verify(q)==1027
 return z
B.validate=validate

def fixture(e8,s2=60,joint=True,doubles=0):
 counts=[0]*64;early=round(e8*s2)
 for j in range(early):counts[j%8]+=1
 for j in range(s2-early):counts[8+j%24]+=1
 v=dict(lag_counts=counts,opportunities=[360]*64,S2=s2,E8=early/s2,doubles=doubles,triangle_failures=0,closure_status='EXACT',b=1.,Q=None,**B.FLOORS)
 if not joint:v['passages']=0
 v['hits'],v['joint']=B.G.reduce(v,B.G.BASE)
 for k in B.MARG:v[k]=0.
 v['first_returns']=dict(events=[1]*4+[0]*60,risk=[36]*64)
 return v

def rehearse():
 B.clock('Stage0 before verdict rehearsal');receipts=[]
 branches=['FAILED_CONTROL','NULL_REACHES','NO_TWO_LEVER_ESCAPE','TWO_LEVER_ESCAPE','TWO_LEVER_PARTIAL','PILOT_STOP','S2_UNREACHABLE','SUF_INERT']
 for branch in branches:
  trials=B.balanced(474000000,32);raw=[]
  for j,t in enumerate(trials):
   for a in ['NAT','TEST','NAT_NULL','TEST_NULL']:
    orig=a=='TEST';null=a=='TEST_NULL';e=.5
    if branch=='TWO_LEVER_ESCAPE' and orig:e=.1
    if branch=='NULL_REACHES' and (orig or null):e=.1
    if branch=='NO_TWO_LEVER_ESCAPE' and orig and j<3:e=.1
    if branch=='TWO_LEVER_PARTIAL' and orig:e=.1 if j<3 else .2 if j<16 else .3
    raw.append(dict(id=a,trial=t,language='en' if t%9<3 else 'fi',stage='rehearsal',control=a.endswith('_NULL'),artificial=True,measurements=fixture(e,doubles=int(branch=='FAILED_CONTROL' and orig and j==0))))
  L.CTX.update(phase='main',matched=['TEST'],controls=True,stop=branch if branch in branches[-3:] else None)
  prepared=L.finalizer([L.score(q) for q in raw],['NAT','TEST']);assert prepared['verdict']==branch,(branch,prepared['verdict'])
  z,ss=B.export_finalize(raw,['NAT','TEST'],trials,GEN/('rehearsal_'+branch))
  zz,_=B.export_finalize(raw,['NAT','TEST'],trials,GEN/('rebuild_'+branch))
  assert z==zz==prepared
  assert (GEN/('rehearsal_'+branch)/'report.md').read_bytes()==(GEN/('rebuild_'+branch)/'report.md').read_bytes()
  for fault in ['missing','duplicate','score']:
   qs=copy.deepcopy(raw);ts=copy.deepcopy(ss)
   if fault=='missing':qs.pop()
   if fault=='duplicate':qs.append(qs[0]);ts.append(ts[0])
   if fault=='score':ts[0]['S2']+=1
   try:validate(qs,ts,['NAT','TEST'],trials)
   except (AssertionError,KeyError):pass
   else:raise AssertionError('accepted '+fault)
  receipts.append(dict(branch=branch,status='PASS',original_corner=z['cells']['TEST']['corner'],null_corner=z['cells']['TEST_NULL']['corner'],qualifiers=z['qualifiers']))
 # Explicitly verify the revised 0/0-null convention reaches PARTIAL, not NULL_REACHES.
 assert next(x for x in receipts if x['branch']=='TWO_LEVER_PARTIAL')['null_corner']==0
 B.save(O/'REHEARSAL.json',dict(status='PASS',branches=receipts,identical_empty_rebuilds=8,rejected_corruptions=24,repairs=["Preparation validator key-equality loop now skips artificial measurement rows; first failed rehearsal retained in generated/preparation_failed_validator. No scientific draw occurred."]))
 B.clock('Stage0 rehearsal checkpoint')

def freeze():
 B.clock('Stage0 before freeze')
 source_ratio=20.5/79.5
 pred={k:(1-67/s)/(1-source_ratio) for k,s in [('OR2',255.5),('OR3',175.5)]}
 protocol=dict(task=474,key_order=KEYS,source_paths=['SUF','FULL'],optional_AIM='omitted to prioritize complete requested grid and fresh validation',
 source_definition='SUF constructs the exact462 LATE nested event list, then omits the entire atomic prefix/fork donor bundle and applies floor(d*M) of the remaining M suffix swaps to NAT. Suffix swaps never touch t<=OPEN. FULL uses exact462 LATE path unchanged. Source and key factories unchanged; wrappers only.',
 predictions_before_any_draw=dict(model='multiplicative linear full-dose attenuation20.5/79.5 from462 applied to419 S2 levels; ignores atomic prefix discontinuity; optimistic SUF extrapolation',doses=pred),
 stage1=dict(trials=B.balanced(474001000,8),keys=['K0','OR4','OR2','OR0'],settings=[['SUF',0],['SUF',.25],['SUF',.5],['SUF',1],['FULL',1]],power='paired full462PLANT vs K0-NAT: median E8 shift<=-.10 and language-stratified bootstrap95 mean-shift upper<0; serialized exact.10 E8 shift in8/8; failure PILOT_STOP',inert='all four SUF dose1-minus0 median S2 changes have magnitude<10: SUF_INERT qualifier, continue FULL only',lever='report each SUF endpoint change and OR0-minusK0 change at each source setting; expected signs negative/positive; sign reversal recorded without inventing a stop',unreachable='no positive-dose cell S2 median in[45,95]: S2_UNREACHABLE stop'),
 calibration=dict(candidate_order=[[k,p] for k in CANDIDATES for p in ['SUF','FULL']],groups='16 separate development groups per candidate,8EN8FI, seed474010000+3000*i; same16 reused for its doses',levels='at most5 positive doses:1 then four bisection midpoints; initial[0,1]; after midpoint if medianS2>67 increase lower bound else decrease upper; zero never sampled or selected',selection='within[55,80], closest medianS2 to67 then lower dose; both temporal halves of8 must have medians in[45,95]; at most3 cells in fixed key order, SUF before FULL within key; E8 never enters choice',no_match='S2_UNREACHABLE'),
 pilot=dict(trials=B.balanced(474050000,8),controls='K0-NAT median E8 in[.33,.60]; every retained S2 median in[45,95]; seed replay, physical, no-double, all-score and null checks; any failure FAILED_CONTROL',forecast='max observed stage seconds/original carrier * planned main originals *1.5; reserve900s; drop cells from end of fixed order until fits'),
 main=dict(trials=B.balanced(474100000,32),nulls='each original own unchanged462 isomorph-block null including cell id and dose in RNG;2048 conditioned proposals; no mixing/uniformity claim',corner='E8<=.227,S2 in[55,80],all six floors true',best='largest group corner count; lower E8 median; abs(S2median-67); fixed candidate order',verdict_order=['FAILED_CONTROL','NULL_REACHES','NO_TWO_LEVER_ESCAPE','TWO_LEVER_ESCAPE','TWO_LEVER_PARTIAL'],null_kill='best original corner>=1 AND its null corner>=original corner',no_escape='every retained E8 bootstrap95 median lower bound>.227',escape='some retained medianE8<=.227,medianS2 in[55,80],joint floors>=10/32',holm='exact directional E8 sign tests,2m comparisons over retained cells, Holm across full family; reported with requested literal median/CI verdicts, no unrequested p-value escape gate',hazard='first return pooled events/risk in1-4,5-8; H=h5-8/h1-4; escaping H<=1 qualifies HAZARD_SHAPE_MISMATCH; Eye supplied .0286/.0403 H1.4091'),
 intervals='4000 language-stratified whole-group bootstrap median95; joint exact Clopper-Pearson95; all group-level distributions retained',floors=B.FLOORS,closure='cap70 UNKNOWN never passes',safety='synthetic only; no Eye input read/hash/fit, no recovery-gate credit, one worker, owned paths only',rehearsal=B.read(O/'REHEARSAL.json'),preparation_repairs=["Preparation validator key-equality loop now skips artificial measurement rows; first failed rehearsal retained in generated/preparation_failed_validator. No scientific draw occurred."])
 B.save(O/'PROTOCOL.json',protocol)
 pins=[B.pin(p) for p in sorted(list(O.glob('*.py'))+list(O.glob('*.cjs'))+[O/'INPUTS.json',O/'PROTOCOL.json'])]
 B.save(O/'FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_any_scientific_draw=True,pins=pins))
 B.clock('Stage0 freeze checkpoint')

def check_freeze():
 for x in B.read(O/'FREEZE.json')['pins']:assert B.pin(x['path'])==x
 for x in B.read(O/'INPUTS.json')['paths']:assert B.pin(x['path'])==x

def spec(key,path,dose):return dict(key_level=key,source_path=path,dose=dose)
def cellid(k,p,d):return f'{k}_{p}_{d:g}'
def run(name,trials,settings,phase='calibration'):
 B.clock(name+' before draw');check_freeze();begin=time.monotonic()
 jobs=[dict(id=a,trial=t,stage=name,**v) for t in trials for a,v in settings.items()]
 src=GEN/(name+'_jobs.json');raw=GEN/(name+'_raw.jsonl');B.save(src,jobs)
 env=B.environment();env['TASK_DEADLINE']=str(time.time()+B.CAP-B.clock(name+' worker budget')-900)
 with (GEN/(name+'.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker474.cjs'),str(src),str(raw)],env=env,cwd=ROOT,stdout=f,stderr=f,check=True)
 L.CTX.update(phase=phase,matched=[a for a in settings if a!='NAT' and a!='PLANT_FULL'],controls=True,stop=None)
 z,ss=B.export_finalize(B.rows(raw),list(settings),trials,GEN/name)
 B.save(O/(name.upper()+'.json'),z);B.save(O/(name.upper()+'_VALIDATION.json'),B.read(GEN/name/'validation.json'))
 elapsed=time.monotonic()-begin;B.save(O/(name.upper()+'_RUNTIME.json'),dict(seconds=elapsed,originals=len(jobs),seconds_per_original=elapsed/len(jobs)))
 B.clock(name+' checkpoint');print(json.dumps(dict(stage=name,S2={a:c['S2']['median'] for a,c in z['cells'].items() if not a.endswith('_NULL')})),flush=True)
 return z,ss

def power(ss):
 nat={s['trial']:s for s in ss if s['id']==cellid('K0','SUF',0)};plant={s['trial']:s for s in ss if s['id']=='PLANT_FULL'}
 shifts={t:plant[t]['E8']-nat[t]['E8'] for t in nat};rng=np.random.default_rng(474009000)
 pools=[[shifts[t] for t in nat if nat[t]['language']==l] for l in ('en','fi')]
 bs=np.mean(np.concatenate([rng.choice(p,(4000,len(p)),replace=True) for p in pools],axis=1),axis=1)
 physical=dict(median_shift=statistics.median(shifts.values()),mean_shift=statistics.mean(shifts.values()),bootstrap95_mean_shift=L.interval(bs.tolist()),paired_shifts=shifts)
 raw=[]
 for j,t in enumerate(nat):
  for a,e in [('NAT',.4+j/100),('TEST',.3+j/100)]:
   for suffix in ['', '_NULL']:raw.append(dict(id=a+suffix,trial=t,stage='measurement',language=nat[t]['language'],control=bool(suffix),artificial=True,measurements=fixture(e,100)))
 L.CTX.update(phase='pilot',matched=['TEST'],controls=True,stop=None)
 _,ps=B.export_finalize(raw,['NAT','TEST'],list(nat),GEN/'measurement_plant')
 ds=[next(s['E8'] for s in ps if s['id']=='TEST' and s['trial']==t)-next(s['E8'] for s in ps if s['id']=='NAT' and s['trial']==t) for t in nat]
 checks=dict(full_PLANT_drop=physical['median_shift']<=-.1 and physical['bootstrap95_mean_shift'][1]<0,serialized_point10=all(abs(d+.1)<1e-12 for d in ds))
 z=dict(pass_=all(checks.values()),checks=checks,physical=physical,measurement_shifts=ds)
 B.save(O/'POWER.json',z);return z

def coarse():
 settings={cellid(k,p,d):spec(k,p,d) for k in ['K0','OR4','OR2','OR0'] for p,d in [('SUF',0),('SUF',.25),('SUF',.5),('SUF',1),('FULL',1)]}
 settings['PLANT_FULL']=spec('K0','PLANT',1)
 z,ss=run('coarse',B.balanced(474001000,8),settings);p=power(ss)
 c=z['cells'];effects={k:c[cellid(k,'SUF',1)]['S2']['median']-c[cellid(k,'SUF',0)]['S2']['median'] for k in ['K0','OR4','OR2','OR0']}
 or_effects={f'{s}_{d}':c[cellid('OR0',s,d)]['S2']['median']-c[cellid('K0',s,d)]['S2']['median'] for s,d in [('SUF',0),('SUF',.25),('SUF',.5),('SUF',1),('FULL',1)]}
 inert=all(abs(v)<10 for v in effects.values());reachable=any(45<=c[a]['S2']['median']<=95 for a,v in settings.items() if v['dose']>0 and a!='PLANT_FULL')
 verdict='PILOT_STOP' if not p['pass_'] else 'S2_UNREACHABLE' if not reachable else 'CONTINUE'
 B.save(O/'STAGE1.json',dict(verdict=verdict,SUF_inert=inert,SUF_endpoint_S2_effects=effects,OR0_minus_K0_S2_effects=or_effects,lever_expected_signs=dict(SUF_negative=all(v<0 for v in effects.values()),OR_positive=all(v>0 for v in or_effects.values())),positive_cell_reachable=reachable,power=p))
 B.clock('Stage1 checkpoint');return verdict

def calibrate():
 gate=B.read(O/'STAGE1.json');assert gate['verdict']=='CONTINUE';paths=['FULL'] if gate['SUF_inert'] else ['SUF','FULL'];curves={};eligible=[]
 for i,(k,p) in enumerate(( (k,p) for k in CANDIDATES for p in ['SUF','FULL'])):
  if p not in paths:continue
  trials=B.balanced(474010000+3000*i,16);lo=0.;hi=1.;curve=[]
  for j in range(5):
   d=1. if j==0 else (lo+hi)/2;a=cellid(k,p,d);z,ss=run(f'cal_{i}_{j}',trials,{a:spec(k,p,d)});c=z['cells'][a]
   halves=[statistics.median(s['S2'] for s in ss if s['id']==a and s['trial'] in half) for half in [trials[:8],trials[8:]]]
   curve.append(dict(id=a,key=k,path=p,dose=d,S2=c['S2']['median'],S2_interval=c['S2']['bootstrap95'],half_medians=halves))
   if j>0:
    if c['S2']['median']>67:lo=d
    else:hi=d
   B.save(O/'CALIBRATION_S2_ONLY.json',dict(curves={**curves,f'{k}_{p}':curve},selection_fields=['S2','dose','half_medians']))
  curves[f'{k}_{p}']=curve
  valid=[x for x in curve if 55<=x['S2']<=80]
  if valid:
   chosen=min(valid,key=lambda x:(abs(x['S2']-67),x['dose']))
   chosen['transfer_pass']=all(45<=x<=95 for x in chosen['half_medians'])
   if chosen['transfer_pass']:eligible.append(chosen)
 # Fixed order: candidates above already traversed by key then path.
 selected=eligible[:3]
 B.save(O/'SELECTION.json',dict(selected=selected,eligible=eligible,verdict='CONTINUE' if selected else 'S2_UNREACHABLE',rule='S2 only; fixed key order then SUF,FULL; positive doses only'))
 B.clock('Stage2 checkpoint');return selected

def replay(name):
 B.clock(name+' before seed replay');src=GEN/(name+'_jobs.json');dest=GEN/(name+'_replay.jsonl');env=B.environment();env['TASK_DEADLINE']=str(time.time()+600)
 with (GEN/(name+'_replay.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'worker474.cjs'),str(src),str(dest)],env=env,cwd=ROOT,stdout=f,stderr=f,check=True)
 assert (GEN/(name+'_raw.jsonl')).read_bytes()==dest.read_bytes()
 B.save(O/(name.upper()+'_REPLAY.json'),dict(status='PASS',raw_pin=B.pin(dest),byte_identical=True));B.clock(name+' replay checkpoint')

def pilot():
 selected=B.read(O/'SELECTION.json')['selected'];assert selected
 settings={'NAT':spec('K0','NAT',0),**{v['id']:spec(v['key'],v['path'],v['dose']) for v in selected}}
 z,ss=run('pilot',B.balanced(474050000,8),settings,'pilot');replay('pilot')
 checks=dict(K0_NAT_E8=.33<=z['cells']['NAT']['E8']['median']<=.60,kept_S2=all(45<=z['cells'][a]['S2']['median']<=95 for a in settings if a!='NAT'),all_replay_physical_nodouble=True)
 rates=[B.read(p)['seconds_per_original'] for p in O.glob('*_RUNTIME.json')];rate=max(rates);remaining=B.CAP-B.clock('Stage3 runtime forecast')-900;keep=selected[:];drops=[]
 while keep and 1.5*rate*32*(len(keep)+1)>remaining:drops.append(keep.pop())
 verdict='FAILED_CONTROL' if not all(checks.values()) else 'TIME_LIMIT' if not keep else 'PILOT_PASS'
 B.save(O/'PILOT_CONTROL.json',dict(verdict=verdict,checks=checks,S2={a:z['cells'][a]['S2']['median'] for a in settings},NAT_E8=z['cells']['NAT']['E8']['median'],forecast_seconds=1.5*rate*32*(len(keep)+1),remaining_science_seconds=remaining,rate_seconds_per_original=rate,retained=keep,dropped_from_end=drops))
 B.clock('Stage3 checkpoint');return verdict

def main():
 p=B.read(O/'PILOT_CONTROL.json');assert p['verdict']=='PILOT_PASS';keep=p['retained'];settings={'NAT':spec('K0','NAT',0),**{v['id']:spec(v['key'],v['path'],v['dose']) for v in keep}}
 z,ss=run('main',B.balanced(474100000,32),settings,'main');replay('main');B.save(O/'VERDICT.json',dict(verdict=z['verdict'],stage=4,qualifiers=z['qualifiers']));B.clock('Stage4 checkpoint')

if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='prepare':rehearse();freeze()
 elif cmd=='coarse':coarse()
 elif cmd=='calibrate':calibrate()
 elif cmd=='pilot':pilot()
 elif cmd=='main':main()
