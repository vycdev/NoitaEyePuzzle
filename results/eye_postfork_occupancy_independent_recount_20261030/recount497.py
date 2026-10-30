#!/usr/bin/env python3
import hashlib, itertools, json, os, shutil, sys, time
from pathlib import Path
from datetime import datetime, timezone
P=Path('results/eye_postfork_occupancy_independent_recount_20261030')
G=P/'generated'
SOURCE=Path('results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json')
PRIOR=Path('results/eye_first_hazard_schema_safe_recount_20261030/COUNTS.json')
N=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
L=[98,102,117,101,136,123,118,119,113]
GEOM=[24,24,24,5,9,5,20,20,20]
BINS=[(1,4),(5,8),(9,16),(17,32),(33,64)]
def utc(): return datetime.now(timezone.utc).isoformat()
def digest(b): return hashlib.sha256(b).hexdigest()
def encode(x): return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def put(p,x): p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(encode(x))
def adapt(raw, lengths=L):
 x=json.loads(raw); assert type(x)==list and len(x)==9
 for i,a in enumerate(x):
  assert type(a)==list and len(a)==lengths[i]
  assert all(type(v)==int and 0<=v<=82 for v in a)
 return x
def lcp(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def geometry(b):
 return [max(lcp(b[i],b[j]) for j in range(9) if j!=i) for i in range(9)]
def direct(a,b,ma=set(),mb=set()):
 d=lcp(a,b); eligible=0<d<min(len(a),len(b)); rows=[]; first=None; physical=None
 for k in range(1,65):
  p=d+k; exists=eligible and p<min(len(a),len(b)); obs=exists and p not in ma and p not in mb
  hit=obs and a[p]==b[p]; risk=obs and first is None
  if exists and a[p]==b[p] and physical is None:physical=k
  if hit and first is None:first=k
  rows.append([int(hit),int(obs),int(hit and risk),int(risk)])
 last=min(64,max(0,min(len(a),len(b))-1-d)) if eligible else 0
 return {'d':d,'eligible':eligible,'last_existing_lag':last,'first_observed':first,'first_physical':physical,'censor_endpoint':first if first is not None else last,'censor_reason':('first_event' if first is not None else ('lag64' if last==64 else ('body_end' if eligible else 'ineligible'))),'rows':rows}
def sets_counter(a,b,ma=set(),mb=set()):
 d=next((i for i in range(min(len(a),len(b))) if a[i]!=b[i]),min(len(a),len(b)))
 good=0<d<min(len(a),len(b)); physical={k for k in range(1,65) if good and d+k<min(len(a),len(b))}; opportunities={k for k in physical if d+k not in ma and d+k not in mb}; equal={k for k in physical if a[d+k]==b[d+k]}; hits=opportunities & equal
 first=min(hits,default=None); ph=min(equal,default=None); last=max(physical,default=0)
 risk={k for k in opportunities if first is None or k<=first}
 return {'d':d,'eligible':good,'last_existing_lag':last,'first_observed':first,'first_physical':ph,'censor_endpoint':first if first is not None else last,'censor_reason':('first_event' if first is not None else ('lag64' if last==64 else ('body_end' if good else 'ineligible'))),'rows':[[int(k in hits),int(k in opportunities),int(k in hits and k in risk),int(k in risk)] for k in range(1,65)]}
def calc(b):
 out={}
 for name,pairs in [('FULL',list(itertools.combinations(range(9),2))),('DROP_DYAD',[(i,j) for i,j in itertools.combinations(range(9),2) if (i,j)!=(0,1)]),('DROP_BODIES',list(itertools.combinations(range(2,9),2)))]:
  records={}
  for i,j in pairs:
   a=direct(b[i],b[j]); z=sets_counter(b[i],b[j]); assert a==z,(i,j)
   records[N[i]+'-'+N[j]]=a
  rows=[{'lag':k,'equalities':sum(v['rows'][k-1][0] for v in records.values()),'opportunities':sum(v['rows'][k-1][1] for v in records.values()),'first_events':sum(v['rows'][k-1][2] for v in records.values()),'first_risk':sum(v['rows'][k-1][3] for v in records.values())} for k in range(1,65)]
  def aggregate(lo,hi):return {key:sum(row[key] for row in rows[lo-1:hi]) for key in ('equalities','opportunities','first_events','first_risk')}
  out[name]={'pair_count':len(pairs),'dyads':records,'lags':rows,'bins':{f'{a}-{z}':aggregate(a,z) for a,z in BINS},'through32':aggregate(1,32),'through64':aggregate(1,64)}
 return out
def prose(c):
 lines=[]
 for name,v in c.items():
  bins=', '.join(f'{x["equalities"]}/{x["opportunities"]}' for x in v['bins'].values())
  t=v['through32'];lines.append(f'{name}: recurrent bins {bins}; through 32 {t["equalities"]}/{t["opportunities"]}; first-event bins '+', '.join(f'{x["first_events"]}/{x["first_risk"]}' for x in v['bins'].values())+'.')
 return '\n'.join(lines)+'\n'
def route(raw,dest,lengths=L):
 assert not dest.exists();dest.mkdir(parents=True)
 b=adapt(raw,lengths);c=calc(b);put(dest/'counts.json',c);(dest/'prose.txt').write_text(prose(c));return c
def compare_dirs(a,b):
 assert {p.name for p in a.iterdir()}=={p.name for p in b.iterdir()}
 assert all((a/p.name).read_bytes()==p.read_bytes() for p in b.iterdir())
def synthetic():
 start=time.monotonic(); G.mkdir(parents=True,exist_ok=True)
 # Exhaust all 256 equality x 256 observation patterns in 8 ticks; direct finite oracle.
 for e in range(256):
  for m in range(256):
   a=[7,0]+[1]*8;b=[7,2]+[1 if e>>i&1 else 3 for i in range(8)];mask={2+i for i in range(8) if not(m>>i&1)}
   x=direct(a,b,mask);assert x==sets_counter(a,b,mask)
   hits=[i+1 for i in range(8) if e>>i&1 and m>>i&1];first=min(hits,default=None)
   for i,row in enumerate(x['rows'][:8]):
    obs=(m>>i)&1;hit=obs and (e>>i)&1;risk=obs and (first is None or i+1<=first)
    assert row==[int(hit),obs,int(hit and risk),int(risk)]
 # Explicit masking replacement and endpoints, including short, zero-prefix, full-prefix.
 a=[1,0,9,9,9];b=[1,2,9,3,9];x=direct(a,b,{2});assert (x['first_physical'],x['first_observed'])==(1,3) and x['rows'][2]==[1,1,1,1]
 assert not direct([0,1],[2,1])['eligible'] and not direct([1,2],[1,2,3])['eligible']
 assert direct([1,0],[1,2])['last_existing_lag']==0
 for k in [1,4,5,8,9,16,17,32,33,64]:
  a=[1,0]+[4]*65;b=[1,2]+[3]*65;b[1+k]=4;x=direct(a,b);assert x['first_observed']==k and x==sets_counter(a,b)
 # Real serialized nine body route, with realistic lengths and deliberately diverse LCPs.
 b=[[0, i+1]+[20+i]* (n-2) for i,n in enumerate(L)]
 b[1][2]=b[0][2];b[1][5]=b[0][5]; b[1][34]=b[0][34]
 raw=encode(b)
 for p in ['pilot','pilot_rebuild','pilot_shift','pilot_endpoint']:
  shutil.rmtree(G/p,ignore_errors=True)
 c=route(raw,G/'pilot');route(raw,G/'pilot_rebuild');compare_dirs(G/'pilot',G/'pilot_rebuild')
 assert [c[k]['pair_count'] for k in c]==[36,35,21]
 shifted=json.loads(raw);shifted[1][2]=21;shifted[1][6]=20;cs=route(encode(shifted),G/'pilot_shift');assert c['FULL']['bins']['1-4']!=cs['FULL']['bins']['1-4'] and c['FULL']['bins']['5-8']!=cs['FULL']['bins']['5-8']
 # Shorter legal synthetic packet tests an endpoint opportunity disappearing at lag 64.
 shortened=[list(x) for x in b];shortened[1]=shortened[1][:65]; lengths=[len(x) for x in shortened];ce=route(encode(shortened),G/'pilot_endpoint',lengths);assert ce['FULL']['bins']['33-64']['opportunities']<c['FULL']['bins']['33-64']['opportunities']
 # Rehashed output mutations cannot pass source-derived semantic recomputation.
 failures=[]
 for typ in ['lag_origin','pair_deletion','endpoint','recurrence_as_first','count','denominator','prose']:
  bad=json.loads(json.dumps(c));text=prose(c)
  if typ=='lag_origin':bad['FULL']['dyads']['E1-W1']['d']+=1
  elif typ=='pair_deletion':del bad['FULL']['dyads']['E1-W1']
  elif typ=='endpoint':bad['FULL']['dyads']['E1-W1']['last_existing_lag']-=1
  elif typ=='recurrence_as_first':bad['FULL']['lags'][4]['first_events']+=1
  elif typ=='count':bad['FULL']['bins']['1-4']['equalities']+=1
  elif typ=='denominator':bad['FULL']['bins']['1-4']['opportunities']+=1
  else:text+='corruption\n'
  rehashed=digest(encode(bad)+text.encode());assert rehashed and (bad!=calc(adapt(raw)) or text!=prose(calc(adapt(raw))));failures.append(typ)
 elapsed=time.monotonic()-start
 put(P/'SYNTHETIC.json',{'utc':utc(),'exhaustive_patterns':65536,'boundary_lags':[1,4,5,8,9,16,17,32,33,64],'masked_physical_first':1,'observed_replacement':3,'semantic_corruptions_rejected':failures,'route_rebuild':'byte identical','shift_changes_bins':True,'endpoint_changes_opportunities':True,'pair_counts':[36,35,21],'elapsed_seconds':elapsed,'forecast_seconds_including_reserve':2*elapsed+1200})
 print('pilot',elapsed)
if __name__=='__main__':
 if sys.argv[1]=='synthetic':synthetic()
 elif sys.argv[1]=='target':
  raw=SOURCE.read_bytes();assert len(raw)==8165 and digest(raw)=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d'
  b=adapt(raw);assert geometry(b)==GEOM
  (G/'projection.json').write_bytes(raw)
  c=route(raw,G/'sealed');put(P/'SEAL.json',{'utc':utc(),'projection_sha256':digest(raw),'counts_sha256':digest((G/'sealed/counts.json').read_bytes()),'prose_sha256':digest((G/'sealed/prose.txt').read_bytes()),'geometry':geometry(b)})
 elif sys.argv[1]=='rebuild':
  raw=(G/'projection.json').read_bytes();assert digest(raw)=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d';route(raw,G/'rebuild');compare_dirs(G/'sealed',G/'rebuild');put(P/'REBUILD.json',{'utc':utc(),'status':'PASS','byte_equal':['counts.json','prose.txt']})
