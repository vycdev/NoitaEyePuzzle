#!/usr/bin/env python3
import json, hashlib, itertools, sys, time
from pathlib import Path
from fractions import Fraction
P=Path('results/eye_first_hazard_schema_safe_recount_20261030'); G=P/'generated'
N=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; CUT=[24,24,24,5,9,5,20,20,20]
SETS=['FULL','DROP_PAIR_E1_W1','DROP_BOTH_BODIES_E1_W1']; MODES=['none','b','bc']
def dump(p,x): p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def sha(b): return hashlib.sha256(b).hexdigest()
LONG=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
LENGTHS=[98,102,117,101,136,123,118,119,113]
def project(obj, lengths=LENGTHS):
 mapping=obj['messages'];assert isinstance(mapping,dict) and set(mapping)==set(LONG)
 result=[]
 for i,name in enumerate(LONG):
  item=mapping[name];assert isinstance(item,dict) and type(item['engine_id']) is int and item['engine_id']==i
  assert item['side']==('east' if name.startswith('east') else 'west') and type(item['ordinal']) is int and item['ordinal']==int(name[-1])
  for field in ('id','name','message','label'):
   if field in item: assert item[field] in (name,N[i])
  values=item['values'];assert isinstance(values,list) and len(values)==lengths[i]+1 and all(type(v)==int and 0<=v<=82 for v in values)
  result.append(values[1:])
 return result

def masks(bodies,passages,check=False):
 m=[set() for _ in N]
 for p in passages:
  i,j=p['i'],p['j']; a,z=p['start'],p['end']; b,y=p['other_start'],p['other_end']
  assert 0<=i<j<9 and 0<=a<z<=len(bodies[i]) and 0<=b<y<=len(bodies[j]) and z-a==y-b==p['length'] and b-a==p['offset']
  pairs=list(zip(bodies[i][a:z],bodies[j][b:y])); arrows=sorted(set(pairs))
  assert len({x for x,y in arrows})==len(arrows)==len({y for x,y in arrows})
  if check:
   assert [list(q) for q in arrows]==p['arrows'] and len(arrows)==p['distinct'] and sum(x==y for x,y in pairs)==p['literal_equalities']
  m[i].update(range(a,z));m[j].update(range(b,y))
 return m
def pairset(s):
 return [(i,j) for i,j in itertools.combinations(range(9),2) if not(s==SETS[1] and (i,j)==(0,1)) and not(s==SETS[2] and (i in (0,1) or j in (0,1)))]
def frac(n,d): return str(Fraction(n,d)) if d else None
def summary(rows):
 v=[]
 for lo,hi in [(1,4),(5,8)]:
  e=sum(rows[k-1]['events'] for k in range(lo,hi+1)); r=sum(rows[k-1]['risk'] for k in range(lo,hi+1));v.append((e,r))
 h=frac(v[1][0]*v[0][1],v[1][1]*v[0][0])
 return {'early_events':v[0][0],'early_risk':v[0][1],'h1_4':frac(*v[0]),'late_events':v[1][0],'late_risk':v[1][1],'h5_8':frac(*v[1]),'H':h,'H_undefined_reason':None if h is not None else ('zero early risk' if not v[0][1] else 'zero late risk' if not v[1][1] else 'zero early hazard')}
def compute(bodies, endpoint, kind):
 allres=[]
 for s in SETS:
  for mode in MODES:
   ms=[set() if mode=='none' else set(range(min(CUT[i],len(bodies[i])))) | (endpoint[i] if mode=='bc' else set()) for i in range(9)]
   rows=[dict(lag=k,opportunities=0,risk=0,events=0,recurrent=0) for k in range(1,65)]; records=[]
   for i,j in pairset(s):
    x,y=bodies[i],bodies[j]; n=min(len(x),len(y));d=0
    while d<n and x[d]==y[d]: d+=1
    eligible=0<d<n
    record={'pair':[N[i],N[j]],'lcp':d,'lengths':[len(x),len(y)],'eligible':eligible,'first_lag':None,'physical_first_lag':None,'physical_first_masked':False,'later_replacement':False,'censor_reason':None}
    if eligible:
     end=min(64,n-d-1)
     # Independent routes: direct state machine versus equality list plus risk membership.
     if kind=='direct':
      alive=True; physical=None; obs=None
      for k in range(1,end+1):
       pos=d+k; eq=x[pos]==y[pos]; retained=pos not in ms[i] and pos not in ms[j]
       if eq and physical is None: physical=k
       if retained:
        row=rows[k-1];row['opportunities']+=1;row['recurrent']+=int(eq)
        if alive:
         row['risk']+=1
         if eq: row['events']+=1;alive=False;obs=k
     else:
      available=list(range(1,end+1)); physical_hits=[k for k in available if x[d+k]==y[d+k]]
      retained=[k for k in available if d+k not in ms[i] and d+k not in ms[j]]
      hits=[k for k in retained if x[d+k]==y[d+k]];physical=next(iter(physical_hits),None);obs=next(iter(hits),None)
      for k in retained:
       row=rows[k-1];row['opportunities']+=1;row['recurrent']+=int(k in hits)
       if obs is None or k<=obs: row['risk']+=1;row['events']+=int(k==obs)
     record['observed_lags']=[k for k in range(1,end+1) if d+k not in ms[i] and d+k not in ms[j]]
     record['risk_lags']=[k for k in record['observed_lags'] if obs is None or k<=obs]
     record['event_lags']=[] if obs is None else [obs]
     record['recurrent_lags']=[k for k in record['observed_lags'] if x[d+k]==y[d+k]]
     record.update(first_lag=obs,physical_first_lag=physical,physical_first_masked=physical is not None and (d+physical in ms[i] or d+physical in ms[j]),later_replacement=physical is not None and obs is not None and obs>physical,censor_reason=('event' if obs is not None else ('lag64' if end==64 else 'endpoint')))
    else: record['censor_reason']='zero_lcp' if d==0 else 'no_fork_before_endpoint'
    records.append(record)
   allres.append({'setting':s+'/'+mode,'pair_set':[[N[i],N[j]] for i,j in pairset(s)],'masks':[sorted(x) for x in ms], 'pairs':records,'lags':rows,'summary':summary(rows),'physical_first_masked':sum(r['physical_first_masked'] for r in records),'later_replacement':sum(r['later_replacement'] for r in records)})
 return allres
def report(a):
 lines=['# First-return hazards','', 'Masked settings count first observed returns; masked ticks are skipped at their original lag. Fractions are exact.','', '| Setting | h1–4 (events/risk) | h5–8 (events/risk) | H | physical first masked | later replacement |','|---|---:|---:|---:|---:|---:|']
 for t in a:
  q=t['summary'];lines.append(f"| {t['setting']} | {q['h1_4']} ({q['early_events']}/{q['early_risk']}) | {q['h5_8']} ({q['late_events']}/{q['late_risk']}) | {q['H']} | {t['physical_first_masked']} | {t['later_replacement']} |")
 return '\n'.join(lines)+'\n'
def build(bodies,passages,check=False):
 ep=masks(bodies,passages,check); a=compute(bodies,ep,'direct'); b=compute(bodies,ep,'list'); assert a==b
 return a
def validate(bodies, passages, result, prose):
 expected=build(bodies,passages);assert result==expected and prose==report(expected)
 assert len(result)==9 and len({x['setting'] for x in result})==9
