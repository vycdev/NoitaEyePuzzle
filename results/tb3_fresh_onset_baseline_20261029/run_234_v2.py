import os,sys,time,json,hashlib,copy,math,statistics,subprocess,datetime
from pathlib import Path
from fractions import Fraction
import pipeline_234_v2 as P
import prep_234_v2 as Prep
from scipy.stats import beta
O=P.O;G=P.G;C=P.C

def verify_pins():
 for x in json.loads((O/'INPUT_CLOSURE.json').read_text())['files']:
  assert P.pin(x['path'])==x, x['path']
def seal(name,files):
 z=[P.pin(x) for x in files];P.dump(O/(name+'.json'),dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),files=z));return z
def verify_seal(name):
 for x in json.loads((O/(name+'.json')).read_text())['files']:assert P.pin(x['path'])==x,x['path']
def jobs(stage,base,n):
 result=[]
 for i,t in enumerate(P.balanced(base,n)):
  offset=i if stage=='pilot_v2' else 32+i
  source_trial=234400000-(234400000%9)+9*offset+t%9
  key_trial=234500000+offset
  assert source_trial%9==t%9 and source_trial!=key_trial
  for arm in ['T0','TB3']:result.append(dict(id=arm,trial=t,source_trial=source_trial,key_trial=key_trial,m=16,level=3,c=.015673386,stage=stage))
 return result

def audit_pairs(qs):
 for a,b in zip(qs[::2],qs[1::2]):
  assert a['id']=='T0' and b['id']=='TB3' and a['trial']==b['trial']
  assert a['source_trial']==b['source_trial'] and a['key_trial']==b['key_trial'] and a['key']==b['key'] and a['key']['trial']==a['key_trial']
  assert a['source_hash']==b['baseline_source_hash'] and a['book']==b['book'] and a['language']==b['language']
  assert len(b['rejected_plans'])==b['rejections']['opening_tree']==b['structural_attempts']-1
  for plan in b['rejected_plans']+[{'edits':b['edits']}]:
   pt=copy.deepcopy(a['pt'])
   for e in plan['edits']:
    for body in e['members']:pt[body][e['at']:e['at']+e['L']]=e['tokens']
   tree=tuple(C.lcp(x,y) for x,y in __import__('itertools').combinations(pt,2))
   if 'reason' in plan:assert plan['reason']=='opening_tree' and tree!=C.PREFIX
   else:assert pt==b['pt'] and tree==C.PREFIX
 return len(qs)//2
def scores(qs,name):
 out=[]
 with (G/(name+'_scores.jsonl')).open('x') as f:
  for q in qs:
   z=P.score(q);out.append(z);f.write(json.dumps(z,allow_nan=True)+'\n')
 return out
def roundtrip(q):
 # Independently scatter physical positions forward and emit at each read site.
 k=q['key'];outs=[]
 for pt,ct in zip(q['pt'],q['S']):
  pos=[0]*83
  for site,label in enumerate(k['deck']):pos[label]=site
  actual=[];last=None
  for a in pt:
   site=k['read'][a]; label=pos.index(site)
   if last is not None:assert pos[last] not in k['read']
   actual.append(label);pull=k['actions'][a];inv=[0]*83
   for dst,src in enumerate(pull):inv[src]=dst
   pos=[inv[p] for p in pos];last=label
  assert actual==ct;outs.append(actual)
 assert P.ind.decode(q)==q['pt'];assert sum(map(len,outs))==1027
 assert all(x!=y for body in outs for x,y in zip(body,body[1:]));assert all(z['guards']==0 for z in q['trace'])
 assert tuple(P.C.lcp(a,b) for a,b in __import__('itertools').combinations(outs,2))==P.C.PREFIX
 return True
def validate(qs,ss,count,structures,name):
 assert len(qs)==len(ss);by={(s['id'],s['trial']):s for s in ss}
 for q in qs:roundtrip(q)
 for q in qs[:count*2]:
  s=by[q['id'],q['trial']];v=C.independent_returns(q['S']);assert v['lag_counts']==s['lag_counts'] and v['opportunities']==s['opportunities']
  for a,b in zip(v['marginals'],s['marginals']):assert a==b or (a is not None and b is not None and abs(a-b)<1e-9)
  m=P.ind.measure(q,C.OPEN)
  for k in ['flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8']:
   assert m[k]==s[k] or (m[k] is not None and s[k] is not None and abs(m[k]-s[k])<1e-9),(k,m[k],s[k])
 selected=qs[:structures*2];det=P.detect(selected,name+'_verify')
 for q,d in zip(selected,det):
  assert d['H']==q['H'];v=C.structure_count(q['S'],d['H']);s=by[q['id'],q['trial']]
  for k in ['passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','hits']:assert v[k]==s[k],(k,v[k],s[k])
 return dict(packets=len(qs),characters=len(qs)*1027,independent_pair_recounts=count,independent_structure_pairs=structures,status='PASS')
def interval(x,n):return [0 if x==0 else beta.ppf(.025,x,n-x+1),1 if x==n else beta.ppf(.975,x+1,n-x)]
def summarize(ss):
 z={}
 for name,sel in [('pooled',ss),('en',[x for x in ss if x['language']=='en']),('fi',[x for x in ss if x['language']=='fi'])]:
  a=P.aggregate(sel);a['binomial']={k:dict(count=v,n=len(sel),proportion=v/len(sel),clopper_pearson_95=interval(v,len(sel))) for k,v in a['counts'].items()};z[name]=a
 return z
def independent_check(a,z):
 n=len(a);assert n==z['n']
 for k in ['corner','triple','onset']:assert sum(bool(x[k]) for x in a)==z['counts'][k]
 for k,ref in list(C.SCALARS.items())+[('S2',66),('E8',.227)]:
  v=sorted(x[k] for x in a if x[k] is not None);m=len(v);target=z['scalars'][k] if k in C.SCALARS else z[k]
  if m:assert target['interval']==[v[(m+39)//40-1],v[(39*m+39)//40-1]] and target['n']==m and target['le']==len([x for x in v if x<=ref]) and target['ge']==len([x for x in v if x>=ref])
 for i,k in enumerate(C.MARGINAL_NAMES):
  v=sorted(x['marginals'][i] for x in a if x['marginals'][i] is not None);m=len(v);x=z['marginals'][k];assert x['n']==m and (not m or x['interval']==[v[(m+39)//40-1],v[(39*m+39)//40-1]])
 for k in C.FLOORS:assert z['structure'][k]['hits']==len([x for x in a if x['hits'][k] is True])
 return True

def main():
 P.clock('freeze before');verify_pins();assert json.loads((O/'REPLAY.json').read_text())['status']=='PASS';assert json.loads((O/'PREPARATION_V2.json').read_text())['status']=='PASS'
 # Freeze all group identities, program, inputs and fixtures before the pilot.
 protocol=dict(namespace=234000000,pilot_trials=P.balanced(234300000,32),main_trials=P.balanced(234310000,256),pilot_jobs=jobs('pilot_v2',234300000,32),main_jobs=jobs('main_v2',234310000,256),law='unchanged TC-m16-L3, BE(3), historical source and key salts; paired T0/TB3',key_baseline_source='purpose-tagged distinct source_trial and key_trial, paired within group; unchanged source/key adapters and historical salts; source trial retains group book modulo9',edit='SHA256 [234000000,source,TB3,trial], historical Mulberry32',conditioning='whole edit plans rejected only for opening tree (cap 100000); retain all accepted and rejected plans',predicate='b>=110.904 and S2<=66 and C6>=32.5091324 and defined E8 with early*1000<=227*S2',card='172 current primary and cohort-v5; historical v3 separately uses 15/66',ranks='one-based ceil(n/40),ceil(39n/40), missing excluded per variable; infinity retained',score_rejection=False,verification='all physical roundtrip; first32 pairs recount; first8 pairs independent structure; first8 seed replay')
 P.dump(O/'PROTOCOL_V2.json',protocol)
 files=[O/x for x in ['INPUT_CLOSURE.json','worker_234_v2.cjs','detector_234.cjs','pipeline_234_v2.py','run_234_v2.py','prep_234_v2.py','PROTOCOL_V2.json','PREPARATION_V2.json','REPLAY.json']];seal('PIPELINE_SEAL_V2',files);P.clock('freeze checkpoint')
 P.clock('pilot before');start=time.monotonic();qs=P.node(jobs('pilot_v2',234300000,32),'pilot_v2');ss=scores(qs,'pilot_v2');assert audit_pairs(qs)==32;v=validate(qs,ss,32,8,'pilot_v2');assert Prep.export([x for x in ss if x['id']=='TB3'],G/'pilot_v2_finalizer.json',32)=='PASS';elapsed=time.monotonic()-start
 estimate=elapsed*8+900;remaining=10800-P.clock('pilot runtime check');assert estimate<remaining-1200,(estimate,remaining)
 seal('PILOT_SEAL_V2',[G/'pilot_v2_packets.jsonl',G/'pilot_v2_scores.jsonl',G/'pilot_v2_jobs.json']);P.dump(O/'PILOT_V2.json',dict(**v,elapsed_seconds=elapsed,forecast_main_and_verification_seconds=estimate,remaining_seconds=remaining,finalizer='PASS',late_return_fixture=json.loads((O/'PREPARATION_V2.json').read_text())['full_packet_injection']['after']));P.clock('pilot checkpoint')
 P.clock('main before');verify_seal('PIPELINE_SEAL_V2');qs=P.node(jobs('main_v2',234310000,256),'main_v2');assert len(qs)==512;ss=scores(qs,'main_v2');assert len(ss)==512
 # Writers closed; seal the packets including rejected/accepted plans and the scores before aggregation.
 seal('CLOSED_OUTPUT_SEAL_V2',[G/'main_v2_jobs.json',G/'main_v2_packets.jsonl',G/'main_v2_scores.jsonl']);P.clock('main closed output checkpoint')
 P.clock('validation before');verify_seal('CLOSED_OUTPUT_SEAL_V2');assert audit_pairs(qs)==256;v=validate(qs,ss,32,8,'main_v2');selected=qs[:16];replayed=P.node([{k:q[k] for k in ['id','trial','source_trial','key_trial','m','level','c','stage']} for q in selected],'seed_replay_v2');assert selected==replayed
 tb=[x for x in ss if x['id']=='TB3'];t0=[x for x in ss if x['id']=='T0'];assert len(tb)==len(t0)==256;z=summarize(tb);z0=summarize(t0)
 for subset,key in [(tb,'pooled'),([x for x in tb if x['language']=='en'],'en'),([x for x in tb if x['language']=='fi'],'fi')]:independent_check(subset,z[key])
 for subset,key in [(t0,'pooled'),([x for x in t0 if x['language']=='en'],'en'),([x for x in t0 if x['language']=='fi'],'fi')]:independent_check(subset,z0[key])
 pairs=[(a,b) for a,b in zip(t0,tb) if a['trial']==b['trial']];assert len(pairs)==256
 changes={k:P.stats([b[k]-a[k] if b[k] is not None and a[k] is not None else None for a,b in pairs]) for k in ['b','C6','S2','E8']}
 from collections import Counter
 result=dict(tb3=z,t0=z0,paired_changes=changes,books=dict(Counter(str(x['book']['id']) for x in tb)),accepted_plans=256,rejected_plans=sum(q['rejections']['opening_tree'] for q in qs if q['id']=='TB3'),S2_zero=sum(x['S2']==0 for x in tb),validation=v,seed_replayed_groups=8,independent_aggregates='PASS')
 P.dump(O/'RESULT_V2.json',result);assert Prep.export(tb,G/'main_v2_finalizer.json',256)=='PASS';verify_seal('CLOSED_OUTPUT_SEAL_V2');verify_seal('PIPELINE_SEAL_V2');verify_pins();P.dump(O/'VALIDATION_V2.json',dict(**v,seed_replayed_groups=8,independent_aggregation='PASS',pins_preserved=True));P.clock('validation checkpoint')
if __name__=='__main__':main()
