from common import *
from physical import verify
from triangle import triangle_audit
from collections import Counter
import copy, csv, random
C=load('canonical386',ROOT/'results/canonical_saved_card_census_20261029/counters.py')

def score(q):
 z=C.packet_score(q,q['H']);z.update({k:q[k] for k in ['id','trial','stage','control','language','book']})
 for k,v in zip(C.MARGINAL_NAMES,z.pop('marginals')):z[k]=v
 t=triangle_audit(q)
 assert t['best']==z['triangle_agreements'] and t['bad']*6==z['triangle_failures']
 z.update(geometric_triangles=len(t['triangles']),max_triangle_overlap=max((a['overlap_length'] for a in t['triangles']),default=0))
 return clean(z)

def median(xs):return statistics.median(xs) if xs and all(x is not None for x in xs) else None

def cell(ss):
 return dict(n=len(ss),languages=dict(Counter(s['language'] for s in ss)),six_floors={k:sum(s['hits'][k] for s in ss) for k in FLOORS},joint=sum(s['joint'] for s in ss),doubles=sum(s['doubles'] for s in ss),S2=median([s['S2'] for s in ss]),E8=median([s['E8'] for s in ss]),triangle_support=median([s['triangle_agreements'] for s in ss]),triangle_conflicts=sum(s['triangle_failures'] for s in ss),max_triangle_overlap=median([s['max_triangle_overlap'] for s in ss]))

def gate(c):
 return dict(E8=c['E8'] is not None and c['E8']<=.227,S2=55<=c['S2']<=80,joint=c['joint']>=12,triangle=c['six_floors']['triangle_agreements']>=12,zero_doubles=c['doubles']==0)

def decision(cs,arms):
 gates={a:gate(cs[a]) for a in arms};winners=[a for a in arms if all(gates[a].values())]
 partial=[a for a in arms if (gates[a]['E8'] and gates[a]['joint'] and not gates[a]['S2']) or (gates[a]['E8'] and gates[a]['S2'] and 8<=cs[a]['joint']<=11)]
 return dict(verdict='SIGNAL' if winners else 'PARTIAL' if partial else 'NONE',winners=winners,partial=partial,gates=gates)

def finalizer(ss,arms,main=False):
 ss=json.loads(json.dumps(clean(ss),allow_nan=False));trials=sorted({s['trial'] for s in ss});aa=BASELINES+arms
 expected={(a+suffix,t) for a in aa for suffix in ('','_NULL') for t in trials}
 assert len(ss)==len(expected) and {(s['id'],s['trial']) for s in ss}==expected,'missing/duplicate arm or null'
 for s in ss:
  assert s['S2']==sum(s['lag_counts'][:32])
  assert s['E8']==(sum(s['lag_counts'][:8])/s['S2'] if s['S2'] else None)
  assert s['hits']=={k:s[k]>=v and not(k=='triangle_agreements' and s['triangle_failures']) and not(k=='closures' and s['closure_status']=='UNKNOWN') for k,v in FLOORS.items()}
  assert s['joint']==all(s['hits'].values())
 if main:assert len(trials)==32 and all(sum(s['id']==a and s['language']==lang for s in ss)==16 for a in aa for lang in ('en','fi'))
 cs={a:cell([s for s in ss if s['id']==a]) for a in [b+s for b in aa for s in ('','_NULL')]}
 by={(s['id'],s['trial']):s for s in ss}
 tests={a:{'S2_vs_'+b:sign([by[a,t]['S2']-by[b,t]['S2'] for t in trials]) for b in BASELINES} for a in arms}
 result=dict(cells=cs,arms=arms,groups=len(trials),main=main,effect_tests=tests)
 if main:result.update(decision(cs,arms))
 return result

def independent(q,s):
 z=C.independent_returns(q['S']);assert z['lag_counts']==s['lag_counts'] and z['opportunities']==s['opportunities'];assert s['S2']==sum(z['lag_counts'][:32])
 assert s['E8']==(sum(z['lag_counts'][:8])/s['S2'] if s['S2'] else None)
 t=triangle_audit(q);assert t['best']==s['triangle_agreements'] and t['bad']*6==s['triangle_failures']

def verify_null(q,p):
 S,T,P=q['S'],p['S'],q['null_receipt']['P'];assert sorted(P)==list(range(83))
 for i in range(9):
  assert Counter(S[i])==Counter(T[i]) and S[i][:OPEN[i]+1]==T[i][:OPEN[i]+1] and all(a!=b for a,b in zip(S[i],S[i][1:]))
 inherited=[]
 for h in p['H']:
  for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert S[i][start:start+h['length']]==[P[a] for a in T[i][start:start+h['length']]]
  hh=copy.deepcopy(h);hh['arrows']=sorted([[P[x],P[y]] for x,y in h['arrows']]);inherited.append(hh)
 old=triangle_audit(p);kept=triangle_audit(dict(S=S,H=inherited));assert kept['best']==old['best'] and kept['bad']==old['bad'] and len(kept['triangles'])==len(old['triangles'])
 return dict(trial=q['trial'],id=q['id'],original_support=old['best'],inherited_support=kept['best'],redetected_support=triangle_audit(q)['best'],accepted=q['null_receipt']['accepted'],changed=q['null_receipt']['changed'])

def validate(qs,ss,arms,trials):
 expected={(a+suffix,t) for a in BASELINES+arms for suffix in ('','_NULL') for t in trials}
 assert len(qs)==len(ss)==len(expected) and {(q['id'],q['trial']) for q in qs}=={(s['id'],s['trial']) for s in ss}==expected
 by={(q['id'],q['trial']):q for q in qs};chars=0;nulls=[]
 for q,s in zip(qs,ss):
  assert (q['id'],q['trial'])==(s['id'],s['trial']);independent(q,s)
  if q['control']:nulls.append(verify_null(q,by[q['parent_id'],q['trial']]))
  else:chars+=verify(q)
 for t in trials:
  group=[by[a,t] for a in BASELINES+arms]
  for attr in ['source_hash','base_key_hash','shared_core_hash']:assert len({q[attr] for q in group})==1
  for attr in ['deck','S','read','regionF','regionN','actions','tapes']:assert all(q['key'][attr]==group[0]['key'][attr] for q in group)
  for q in group:
   assert q['source_hash']==__import__('hashlib').sha256(json.dumps(q['pt'],separators=(',',':')).encode()).hexdigest()
 for a in BASELINES+arms:assert sum(q['id']==a and q['language']=='en' for q in qs)==len(trials)//2
 return dict(status='PASS',groups=len(trials),originals=len(qs)//2,nulls=len(qs)//2,physical_characters=chars,independent_returns_and_380_support_packets=len(qs),null_invariants=True,inherited_triangle_support_unchanged=True,source_and_core_matching=True,baseline_295_compatibility=True,null_provenance=nulls)

def table(z,title):
 lines=[title,'','|Arm|S2|E8|Six floor hits|Joint|Median triangle support|Triangle hits|Doubles|','|---|---:|---:|---|---:|---:|---:|---:|']
 for a,c in z['cells'].items():
  fmt=lambda x:'undefined' if x is None else f'{x:.6g}'
  lines.append(f"|{a}|{fmt(c['S2'])}|{fmt(c['E8'])}|{'/'.join(str(c['six_floors'][k]) for k in FLOORS)}|{c['joint']}/{c['n']}|{fmt(c['triangle_support'])}|{c['six_floors']['triangle_agreements']}/{c['n']}|{c['doubles']}|")
 return '\n'.join(lines)+'\n'

def stage(name,base,n,arms,directory=GEN):
 checkpins();start=clock(name+' before physical draw');directory.mkdir(parents=True,exist_ok=True);trials=balanced(base,n)
 jobs=[dict(id=a,trial=t,stage=name,control=False,make_null=True) for t in trials for a in BASELINES+arms]
 src=directory/(name+'_jobs.json');dst=directory/(name+'_packets.jsonl');assert not dst.exists();src.write_text(json.dumps(jobs)+'\n')
 save(name.upper()+'_PROTOCOL.json',dict(before_draw=True,trials=trials,arms=BASELINES+arms,n=n,seal=pin(OUT/'STUDY_SEAL.json')))
 node('worker.cjs',[src,dst,time.time()+1800],directory/(name+'.log'))
 qs=rows(dst);ss=[score(q) for q in qs];sp=directory/(name+'_scores.jsonl');stream(sp,ss)
 save(name.upper()+'_CLOSED_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_aggregation=True,pins=[pin(dst),pin(sp)]))
 val=validate(qs,ss,arms,trials);node('detector_audit.cjs',[dst,directory/(name+'_detector.json')],directory/(name+'_detector.log'))
 val.update(detector= json.loads((directory/(name+'_detector.json')).read_text()),seconds=clock(name+' physical and support checkpoint')-start)
 save(name.upper()+'_VALIDATION.json',val)
 z=finalizer(rows(sp),arms,main=name=='main');save(name.upper()+'.json',z)
 (directory/(name+'_table.md')).write_text(table(z,name.title()))
 fields=['id','trial','language','control','S2','E8',*FLOORS,'triangle_failures','max_triangle_overlap','joint','doubles']
 with (directory/(name+'_cases.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(ss)
 return z,ss,qs

def set_counts(s,total,early):
 s['lag_counts']=[0]*64
 for lo,hi,amount in [(0,8,early),(8,32,total-early)]:
  for j in range(lo,hi):
   add=min(amount,s['opportunities'][j]);s['lag_counts'][j]=add;amount-=add
  assert not amount
 s['S2']=sum(s['lag_counts'][:32]);s['E8']=sum(s['lag_counts'][:8])/s['S2'] if s['S2'] else None
 s['counts']=[sum(s['lag_counts'][lo:hi]) for lo,hi in C.EDGES]
 return s

def power(ss):
 clock('Stage3 before production-finalizer power check')
 by={(s['id'],s['trial']):s for s in ss};trials=sorted({s['trial'] for s in ss})
 diffs=[by['K0',t]['E8']-by['LF4',t]['E8'] for t in trials];sep=sign(diffs)
 fixtures=copy.deepcopy([s for s in ss if s['id'] in ['K0','LF4','K0_NULL','LF4_NULL']])
 for t in trials:
  s=copy.deepcopy(by['K0',t]);s.update(id='PLANT',stage='artificial_S2_count_fixture');remain=20
  for j in range(31,7,-1):
   add=min(remain,s['opportunities'][j]-s['lag_counts'][j]);s['lag_counts'][j]+=add;remain-=add
   if not remain:break
  assert not remain;s['S2']=sum(s['lag_counts'][:32]);s['E8']=sum(s['lag_counts'][:8])/s['S2'];s['counts']=[sum(s['lag_counts'][lo:hi]) for lo,hi in C.EDGES]
  assert s['S2']==by['K0',t]['S2']+20
  fixtures.append(s);sn=copy.deepcopy(s);sn.update(id='PLANT_NULL',control=True);fixtures.append(sn)
 p=GEN/'power_fixture_scores.jsonl';stream(p,fixtures);z=finalizer(rows(p),['PLANT']);save('POWER_FINALIZER.json',z)
 test=z['effect_tests']['PLANT']['S2_vs_K0'];detected=test['positive']==8 and test['p']<=.05 and z['cells']['PLANT']['S2']-z['cells']['K0']['S2']==20
 result=dict(status='PASS' if sep['positive']>=7 and detected else 'FAIL',LF4_lower_E8=sep,required_positive=7,plant=dict(shift=20,groups=8,detected=detected,test=test,production_finalizer=True,scope='Artificial count fixture on these same eight groups, not physical cipher data or mechanism-variance power.',fixture=pin(p)),passes=sep['positive']>=7 and detected)
 save('POWER.json',result);clock('Stage3 power checkpoint');return result

def bootstrap(ss,arms):
 import numpy as np
 clock('Stage4 before 2000 language-stratified bootstraps')
 trials=sorted({s['trial'] for s in ss});by={(s['trial'],s['id']):s for s in ss}
 en=np.array([i for i,t in enumerate(trials) if by[t,'K0']['language']=='en']);fi=np.array([i for i,t in enumerate(trials) if by[t,'K0']['language']=='fi']);assert len(en)==len(fi)==16
 rng=np.random.default_rng(386300000);idx=np.concatenate([rng.choice(en,(2000,16),replace=True),rng.choice(fi,(2000,16),replace=True)],axis=1)
 path=GEN/'bootstrap_indices.json';path.write_text(json.dumps(idx.tolist())+'\n');metrics={};samples={}
 for a in [x+s for x in BASELINES+arms for s in ('','_NULL')]:
  z=[by[t,a] for t in trials];metrics[a]={};samples[a]={}
  vals={k:[s[k] for s in z] for k in ['S2','E8','triangle_agreements','max_triangle_overlap','joint','doubles',*list(FLOORS)[:-1]]}
  vals.update({'floor_'+k:[s['hits'][k] for s in z] for k in FLOORS})
  for k,vs in vals.items():
   fun=np.sum if k in ['joint','doubles'] or k.startswith('floor_') else np.median
   if any(v is None for v in vs):metrics[a][k]=dict(estimate=None,bootstrap95=None);continue
   v=np.array(vs,dtype=float);reps=fun(v[idx],axis=1);samples[a][k]=reps
   metrics[a][k]=dict(estimate=float(fun(v)),bootstrap95=[float(x) for x in np.quantile(reps,[.025,.975])],statistic='sum' if fun==np.sum else 'median')
 paired={}
 for a,b in [(a,b) for a in arms for b in BASELINES]+[(a+'_NULL',a) for a in BASELINES+arms]:
  paired[a+'_minus_'+b]={k:dict(estimate=metrics[a][k]['estimate']-metrics[b][k]['estimate'],bootstrap95=[float(x) for x in np.quantile(samples[a][k]-samples[b][k],[.025,.975])]) for k in samples[a] if k in samples[b]}
 save('BOOTSTRAP.json',dict(replicates=2000,seed=386300000,unit='Whole matched group, stratified 16EN/16FI; shared indices across arms, nulls and metrics',method='Percentile95 descriptive intervals, conditional on frozen books/source/key prior; not independent body/label resampling.',indices=pin(path),metrics=metrics,paired_differences=paired))
 clock('Stage4 bootstrap checkpoint')
