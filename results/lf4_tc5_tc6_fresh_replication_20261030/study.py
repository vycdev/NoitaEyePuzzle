from common import *
from physical import verify
from collections import Counter
import random
C=load('canonical370',ROOT/'results/canonical_saved_card_census_20261029/counters.py')

def score(q):
 z=C.packet_score(q,q['H']);z.update({k:q[k] for k in ['id','trial','stage','control','language','book']})
 for k,v in zip(C.MARGINAL_NAMES,z.pop('marginals')):z[k]=v
 return clean(z)

def cell(ss):
 assert ss
 refs=read('REFERENCES.json');targets={**refs['v3_scalars'],**refs['v5_additions']}
 return dict(n=len(ss),languages=dict(Counter(s['language'] for s in ss)),six_floors={k:sum(s['hits'][k] for s in ss) for k in FLOORS},joint=sum(s['joint'] for s in ss),joint_rate=sum(s['joint'] for s in ss)/len(ss),doubles=sum(s['doubles'] for s in ss),S2=dist([s['S2'] for s in ss],66),E8=dist([s['E8'] for s in ss],.227),C6=dist([s['C6'] for s in ss],32.50913242009129),card={k:dist([s[k] for s in ss],v) for k,v in targets.items()},coverage=sum(dist([s[k] for s in ss],v)['inside'] for k,v in targets.items()))

def comparison(ss,arms):
 by={(s['id'],s['trial']):s for s in ss};out={}
 for a in arms:
  qs=[s for s in ss if s['id']==a];ref=[by['LF4',s['trial']] for s in qs]
  out[a]=dict(S2_lift=sign([s['S2']-r['S2'] for s,r in zip(qs,ref)]),floor_tests={k:sign([int(r['hits'][k])-int(s['hits'][k]) for s,r in zip(qs,ref)]) for k in FLOORS},floor_differences={k:sum(s['hits'][k]-r['hits'][k] for s,r in zip(qs,ref)) for k in FLOORS},joint_difference=sum(s['joint']-r['joint'] for s,r in zip(qs,ref)))
 hp=holm({a:out[a]['S2_lift']['p'] for a in arms})
 fp=holm({a+':'+k:out[a]['floor_tests'][k]['p'] for a in arms for k in FLOORS})
 for a in arms:
  out[a]['S2_lift']['Holm_p']=hp[a]
  for k in FLOORS:out[a]['floor_tests'][k]['Holm_p']=fp[a+':'+k]
  out[a]['no_detected_floor_worsening']=all(out[a]['floor_tests'][k]['Holm_p']>=.05 for k in FLOORS)
 return out

def finalizer(ss,arms,main=False):
 ss=json.loads(json.dumps(clean(ss),allow_nan=False));allarms=['LF4','K0','TC4',*arms]
 expected={(a+s,t) for a in allarms for s in ['', '_NULL'] for t in {s['trial'] for s in ss}}
 if len(ss)!=len(expected) or {(s['id'],s['trial']) for s in ss}!=expected:raise ValueError('missing/duplicate arm or null')
 cs={a:cell([s for s in ss if s['id']==a]) for a in [x for a in allarms for x in [a,a+'_NULL']]};comp=comparison(ss,arms)
 gates={a:dict(S2_band=55<=cs[a]['S2']['median']<=80,E8=cs[a]['E8']['missing']==0 and cs[a]['E8']['median'] is not None and cs[a]['E8']['median']<=.227,joint_floors=cs[a]['joint']>=math.ceil(.1*cs[a]['n']),floors_vs_LF4=comp[a]['no_detected_floor_worsening'],zero_doubles=cs[a]['doubles']==0) for a in arms}
 winners=[a for a in arms if all(gates[a].values())]
 lifted=[a for a in arms if cs[a]['S2']['median']>cs['LF4']['S2']['median']]
 verdict='CANDIDATE' if winners else 'PARTIAL' if any(a in lifted and gates[a]['S2_band'] and not all([gates[a]['E8'],gates[a]['joint_floors'],gates[a]['floors_vs_LF4']]) for a in arms) else 'NONE'
 frontier=[]
 for a in allarms:
  x=cs[a];v=(-abs(x['S2']['median']-66),-x['E8']['median'] if x['E8']['median'] is not None else -math.inf,x['joint_rate'],x['coverage']);dominators=[]
  for b in allarms:
   y=cs[b];w=(-abs(y['S2']['median']-66),-y['E8']['median'] if y['E8']['median'] is not None else -math.inf,y['joint_rate'],y['coverage'])
   if all(i<=j for i,j in zip(v,w)) and any(i<j for i,j in zip(v,w)):dominators.append(b)
  frontier.append(dict(id=a,S2=x['S2']['median'],E8=x['E8']['median'],joint_rate=x['joint_rate'],coverage=x['coverage'],pareto=not dominators,dominated_by=dominators))
 return dict(cells=cs,comparisons=comp,gates=gates,winners=winners,frontier=frontier,verdict=verdict,main=main,floor_test_interpretation='Exact one-sided paired discordance test for deterioration, Holm across six floors times all tested candidate arms, alpha .05. Passing means no detected worsening, not a zero-margin noninferiority proof.')

def verify_null(q,p):
 S,T,P=q['S'],p['S'],q['null_receipt']['P'];assert sorted(P)==list(range(83))
 for i in range(9):
  assert Counter(S[i])==Counter(T[i]) and S[i][:OPEN[i]+1]==T[i][:OPEN[i]+1] and all(a!=b for a,b in zip(S[i],S[i][1:]))
 for h in p['H']:
  for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert S[i][start:start+h['length']]==[P[a] for a in T[i][start:start+h['length']]]

def independent(q,s):
 x=C.independent_returns(q['S']);assert x['lag_counts']==s['lag_counts'] and x['opportunities']==s['opportunities']
 assert s['S2']==sum(x['lag_counts'][:32])
 e=sum(x['lag_counts'][:8])/s['S2'] if s['S2'] else None
 assert s['E8']==e
 for k,v in zip(MARGINAL_NAMES,x['marginals']):
  v=None if v is not None and not math.isfinite(v) else v
  assert v==s[k] or v is not None and s[k] is not None and abs(v-s[k])<1e-9
 assert abs(x['D66']-s['D66'])<1e-8

def validate(qs,ss,arms,trials):
 allarms=['LF4','K0','TC4',*arms]
 expected={(a+s,t) for a in allarms for s in ['', '_NULL'] for t in trials}
 assert len(qs)==len(ss)==len(expected) and {(q['id'],q['trial']) for q in qs}=={(s['id'],s['trial']) for s in ss}==expected
 by={(q['id'],q['trial']):q for q in qs};chars=0
 for q,s in zip(qs,ss):
  assert (q['id'],q['trial'])==(s['id'],s['trial'])
  independent(q,s)
  assert score(q)==s, 'canonical score mismatch'
  if q['control']:
   assert q['parent_id']==q['id'].removesuffix('_NULL'), 'wrong null parent'
   verify_null(q,by[q['parent_id'],q['trial']])
  else:chars+=verify(q)
 for t in trials:
  group=[by[a,t] for a in allarms]
  assert len({q['source_hash'] for q in group})==len({q['base_key_hash'] for q in group})==len({q['shared_core_hash'] for q in group})==1
  for attr in ['deck','S','read','regionF','regionN']:assert all(q['key'][attr]==group[0]['key'][attr] for q in group)
  assert by['LF4',t]['key']['actions']==by['K0',t]['key']['actions']
 for a in allarms:assert sum(q['id']==a and q['language']=='en' for q in qs)==len(trials)//2
 return chars

def checkpins():
 for z in read('STUDY_SEAL.json')['pins']:assert pin(z['path'])==z,z['path']

def node(jobs,name,directory=GEN):
 used=clock(name+' before worker');src=directory/(name+'_jobs.json');dst=directory/(name+'_packets.jsonl');src.write_text(json.dumps(jobs)+'\n');assert not dst.exists();seconds=min(3600,CAP-used-600)
 assert seconds>0
 with (directory/(name+'.log')).open('x') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),str(src),str(dst),str(time.time()+seconds)],cwd=ROOT,env=env(),stdout=f,stderr=f,check=True,timeout=seconds)
 return rows(dst)

def stage(name,base,n,arms,directory=GEN,receipts=True):
 checkpins();start=clock(name+' before draw');trials=balanced(base,n);allarms=['LF4','K0','TC4',*arms]
 jobs=[dict(id=a,trial=t,stage=name,control=False,make_null=True) for t in trials for a in allarms]
 if receipts:save(name.upper()+'_PROTOCOL.json',dict(trials=trials,n=n,arms=allarms,study_seal=pin(OUT/'STUDY_SEAL.json'),before_draw=True))
 qs=node(jobs,name,directory);ss=[score(q) for q in qs];p=directory/(name+'_scores.jsonl');p.write_text(''.join(json.dumps(s,separators=(',',':'),allow_nan=False)+'\n' for s in ss))
 if receipts:save(name.upper()+'_CLOSED_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),closed_before_aggregation=True,pins=[pin(directory/(name+'_packets.jsonl')),pin(p)]))
 chars=validate(qs,ss,arms,trials)
 z=finalizer(rows(p),arms,main=name=='main');(directory/(name+'_tables.json')).write_text(json.dumps(z,sort_keys=True,indent=2)+'\n')
 if receipts:
  save(name.upper()+'.json',z);save(name.upper()+'_VALIDATION.json',dict(status='PASS',groups=n,original_packets=len(qs)//2,null_packets=len(qs)//2,physical_characters=chars,independent_return_packets=len(qs),source_key_matching=True,baseline_historical_compatibility=True,seconds=clock(name+' checkpoint')-start,runtime_reads=json.loads((directory/(name+'_packets.jsonl.IO.json')).read_text())))
 return z,ss

def sign_power(win,lose,tie,n=32,alpha=.0125):
 total=win+lose+tie;power=0.
 for m in range(n+1):
  pm=math.comb(n,m)*((win+lose)/total)**m*(tie/total)**(n-m)
  if not pm or not win+lose:continue
  p=win/(win+lose)
  for k in range(m+1):
   tail=sum(math.comb(m,j) for j in range(k,m+1))/2**m
   if tail<alpha:power+=pm*math.comb(m,k)*p**k*(1-p)**(m-k)
 return power

def power_pilot(ss):
 tests=comparison(ss,CANDIDATES);out={}
 for a in CANDIDATES:
  t=tests[a]['S2_lift'];p=sign_power(t['positive'],t['negative'],t['ties']);out[a]=dict(**t,projected_power=p,separable=p>=.8 and t['positive']>t['negative'])
 # Artificial count fixture enters the SAME serialized main comparison/finalizer.
 templates=[s for s in ss if s['id']=='LF4'];rng=random.Random(370050000);detections=0;reps=2048
 for rep in range(reps):
  sample=[]
  for language in ['en','fi']:
   pool=[s for s in templates if s['language']==language]
   for j in range(16):
    s=json.loads(json.dumps(rng.choice(pool)));s['trial']=370050000+32*rep+len(sample)//4;s['stage']='artificial_plant';s['id']='LF4';s['control']=False
    # Four required records; nulls are labelled reporting fixtures, not cipher draws.
    r=json.loads(json.dumps(s));r['id']='LF4_NULL';r['control']=True
    a=json.loads(json.dumps(s));a['id']='PLANT';remaining=20
    for k in range(31,7,-1):
     add=min(remaining,a['opportunities'][k]-a['lag_counts'][k]);a['lag_counts'][k]+=add;remaining-=add
     if not remaining:break
    assert remaining==0;a['S2']=sum(a['lag_counts'][:32]);a['E8']=sum(a['lag_counts'][:8])/a['S2'];assert a['S2']==s['S2']+20
    a['counts']=[sum(a['lag_counts'][u:v]) for u,v in C.EDGES]
    for name,v in zip(MARGINAL_NAMES,C.marginals(a['counts'],a['bin_opportunities'])):a[name]=v
    a['D66']=C.deviance(a['counts'],a['bin_opportunities']);a.update(C.flags(a))
    an=json.loads(json.dumps(a));an['id']='PLANT_NULL';an['control']=True
    # K0 fixture simply supplies the same parent row for the production schema.
    k0=json.loads(json.dumps(s));k0['id']='K0';kn=json.loads(json.dumps(k0));kn['id']='K0_NULL';kn['control']=True
    sample.extend([s,r,a,an,k0,kn])
  # Repair fixture IDs from group positions, preserving duplicate bootstrap multiplicities.
  for i in range(32):
   for s in sample[i*6:(i+1)*6]:s['trial']=370050000+32*rep+i
  fixture=json.loads(json.dumps(sample,allow_nan=False));z=finalizer(fixture,['PLANT'],main=True)
  detections+=z['comparisons']['PLANT']['S2_lift']['p']<.0125
 from scipy.stats import beta
 lower=float(beta.ppf(.05,detections,reps-detections+1)) if detections else 0.
 save('POWER.json',dict(planned_groups=32,alpha_family=.05,conservative_per_arm_alpha=.0125,method='Exact plug-in multinomial projection of pilot whole-group sign outcomes; no guarantee against pilot uncertainty.',arms=out,plant=dict(shift=20,replicates=reps,detections=detections,projected_power=detections/reps,lower_one_sided95=lower,passes=lower>=.8,scope='Artificial S2 count fixture, not a realizable cipher. Balanced whole-group resampling; serialized production main finalizer used.')))
 return [a for a in CANDIDATES if out[a]['separable']] if lower>=.8 else []

if __name__=='__main__':raise SystemExit('Use run.py; main is frozen there.')
