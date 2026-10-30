#!/usr/bin/env python3
import json, hashlib, itertools, sys, time
from pathlib import Path
from fractions import Fraction
P=Path('results/eye_first_hazard_independent_recount_20261030'); G=P/'generated'
N=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; CUT=[24,24,24,5,9,5,20,20,20]
SETS=['FULL','DROP_PAIR_E1_W1','DROP_BOTH_BODIES_E1_W1']; MODES=['none','b','bc']
def dump(p,x): p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def sha(b): return hashlib.sha256(b).hexdigest()
def project(obj):
 mapping=obj['messages'];assert isinstance(mapping,dict)
 result=[]
 for name in N:
  values=mapping[name]['values'];assert isinstance(values,list) and len(values)>1 and all(type(v)==int for v in values);result.append(values[1:])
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
 return {'early_events':v[0][0],'early_risk':v[0][1],'h1_4':frac(*v[0]),'late_events':v[1][0],'late_risk':v[1][1],'h5_8':frac(*v[1]),'H':h,'H_undefined_reason':None if h is not None else ('zero early hazard or empty denominator')}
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

def fixtures():
 # Nine aligned bodies and predetermined event lags against E1, with a fork at 1.
 base=[0]+[1000+k for k in range(81)]; bodies=[base]
 for lag in [1,4,5,8,9,32,33,64]:
  x=[0]+[2000+100*i+len(bodies) for i in range(81)];x[1+lag]=base[1+lag];x[70]=base[70];bodies.append(x)
 passages=[];out=build(bodies,passages);full=out[0]; rec=full['pairs'][:8]
 assert [x['first_lag'] for x in rec]==[1,4,5,8,9,32,33,64]
 assert sum(x['events'] for x in full['lags'])==8 and sum(x['recurrent'] for x in full['lags'])>=8
 assert len(out[3]['pair_set'])==35 and len(out[6]['pair_set'])==21
 # Independently enumerated E1 pair risk/event bins: the eight E1 pairs contribute early risk 29 and late risk 21; the other 28 pairs contribute 112 to each.
 e=compute(bodies,[set() for _ in N],'direct')[0]
 assert e['summary']['h1_4']=='2/141' and e['summary']['h5_8']=='2/133' and e['summary']['H']=='141/133'
 # Mask a physical first hit after prefix cutoff, then retain a later hit.
 longb=[[7]*25+[100+i]*81 for i in range(9)]
 longb[1][26]=longb[0][26];longb[1][30]=longb[0][30]
 z=[set() for _ in N];z[0].add(26)
 masked=compute(longb,z,'list')[2];assert masked['pairs'][0]['physical_first_masked'] and masked['pairs'][0]['first_lag']==5 and masked['pairs'][0]['later_replacement']
 complete=[set(range(len(t))) for t in bodies];assert all(q['risk']==0 for q in compute(bodies,complete,'direct')[2]['lags'])
 special=[[0,1],[0,1],[9,2],[0,3],[0],[0,4,7],[0,5,8],[0,6,9],[0,7,10]]
 specialout=build(special,[])[0];assert specialout['pairs'][0]['censor_reason']=='no_fork_before_endpoint' and specialout['pairs'][1]['censor_reason']=='zero_lcp' and specialout['pairs'][2]['censor_reason']=='endpoint'
 # fixed endpoint remains after its partner is deleted
 p={'i':0,'j':2,'start':2,'end':3,'other_start':2,'other_end':3,'length':1,'offset':0}
 ep=masks(bodies,[p]);assert 2 in ep[2] and 2 in compute(bodies,ep,'list')[8]['masks'][2]
 # Serialized complete route, empty rebuild, and semantic tampering.
 fixture={'messages':{name:{'values':[472000000+i]+bodies[i]} for i,name in enumerate(N)}};dump(G/'fixture.json',fixture);f={'bodies':project(json.loads((G/'fixture.json').read_text())),'passages':[]};result=build(f['bodies'],f['passages']);prose=report(result);dump(G/'fixture_result.json',result);(G/'fixture_report.md').write_text(prose)
 validate(f['bodies'],f['passages'],json.loads((G/'fixture_result.json').read_text()),(G/'fixture_report.md').read_text()); rebuilt=compute(project(json.loads((G/'fixture.json').read_text())),[set() for _ in N],'list'); assert rebuilt==result and report(rebuilt)==prose
 import copy
 rejected=[]
 for name in ['identity','mask','risk','event','censor','H','report','missing','duplicate']:
  a=copy.deepcopy(result);r=prose
  if name=='identity':a[0]['pairs'][0]['pair'][0]='W1'
  if name=='mask':a[0]['masks'][0].append(1)
  if name=='risk':a[0]['lags'][0]['risk']+=1
  if name=='event':a[0]['lags'][0]['events']+=1
  if name=='censor':a[0]['pairs'][0]['censor_reason']='endpoint'
  if name=='H':a[0]['summary']['H']='999'
  if name=='report':r+='changed\n'
  if name=='missing':a.pop()
  if name=='duplicate':a[-1]=copy.deepcopy(a[0])
  # Simulate rehash by digesting altered serialized result; hash alone does not validate semantics.
  digest=sha(json.dumps(a,sort_keys=True).encode())
  try:validate(f['bodies'],f['passages'],a,r)
  except AssertionError: rejected.append({'mutation':name,'rehash':digest})
  else:raise AssertionError(name)
 # Planned-size change: move first hit 1 to 5; both bin hazards must change.
 altered=copy.deepcopy(bodies);altered[1][2]=99999;altered[1][6]=base[6]
 changed=build(altered,[])[0]['summary'];original=result[0]['summary'];assert changed['h1_4']!=original['h1_4'] and changed['h5_8']!=original['h5_8']
 dump(P/'SYNTHETIC.json',{'original_summary':original,'changed_summary':changed,'first_lags':[1,4,5,8,9,32,33,64], 'mutations_rejected':rejected,'fixture_bytes':(G/'fixture.json').stat().st_size,'status':'pass'})
if __name__=='__main__':
 if sys.argv[1]=='fixtures':fixtures()

def target():
 import datetime
 def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
 marker=G/'READ_ONCE.marker'
 with marker.open('x') as f:f.write(now()+' read_count=0; next operation is sole target read\n')
 dump(P/'PARTIAL.json',{'marker':str(marker),'read_count':0,'stage':'marker before target read','utc':now()})
 raw=Path('data/derived/messages.json').read_bytes()
 dump(P/'PARTIAL.json',{'read_count':1,'bytes':len(raw),'sha256':sha(raw),'utc':now(),'stage':'bytes read, authentication pending'})
 assert sha(raw)=='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
 bodies=project(json.loads(raw))
 dump(G/'projection.json',bodies)
 p=json.loads(Path('results/eye_leave_one_message_out_20261029/PASSAGES.json').read_text()); assert len(p)==18 and len({q['id'] for q in p})==18
 ep=masks(bodies,p,True)
 frozen=json.loads(Path('results/eye_leave_one_message_out_20261029/MASKS.json').read_text())[0]
 assert frozen['selector']=='full'
 assert all(sorted(ep[i])==frozen['original_endpoint_mask'][str(i)] for i in range(9))
 a=build(bodies,p,True);dump(P/'COUNTS.json',a);(P/'TABLE.md').write_text(report(a))
 digest=sha((P/'COUNTS.json').read_bytes());dump(P/'SEAL.json',{'utc':now(),'counts_sha256':digest,'report_sha256':sha((P/'TABLE.md').read_bytes()),'read_count':1,'witnesses_validated':18,'endpoint_masks_equal_published':True,'lengths':[len(x) for x in bodies]})
 dump(P/'PARTIAL.json',{'read_count':1,'stage':'sealed','utc':now(),'target_sha256':sha(raw)})
def rebuild():
 bodies=json.loads((G/'projection.json').read_text());p=json.loads(Path('results/eye_leave_one_message_out_20261029/PASSAGES.json').read_text())
 # Separate endpoint reconstruction, event-list counter; no serialized masks or counters used.
 ep=[set() for _ in N]
 for q in p:
  ep[q['i']].update(range(q['start'],q['end']));ep[q['j']].update(range(q['other_start'],q['other_end']))
 fresh=compute(bodies,ep,'list'); prose=report(fresh)
 assert fresh==json.loads((P/'COUNTS.json').read_text()) and prose==(P/'TABLE.md').read_text()
 dump(P/'REBUILD.json',{'result':'pass','source':'cached nine-body projection and pinned passage witnesses only','all_nine_tables_and_prose_equal':True,'counts_sha256':sha(json.dumps(fresh,indent=2,sort_keys=True).encode()+b'\n')})
if __name__=='__main__':
 if sys.argv[1]=='target':target()
 if sys.argv[1]=='rebuild':rebuild()
