#!/usr/bin/env python3
import hashlib, itertools, json, math, sys, time
from pathlib import Path
from datetime import datetime, timezone
P=Path('results/eye_runs_shape_cache_independent_recount_20261030'); G=P/'generated'
N=['E1','W1','E2','W2','E3','W3','E4','W4','E5']; L=[98,102,117,101,136,123,118,119,113]
SETS=['FULL','DROP_PAIR_E1_W1','DROP_BOTH_BODIES_E1_W1']; EDGES=[(1,4),(5,8),(9,16),(17,32),(33,64)]
def utc(): return datetime.now(timezone.utc).isoformat()
def enc(x): return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def sha(x): return hashlib.sha256(x).hexdigest()
def put(p,x): p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(enc(x))
def adapt(raw,lengths=L):
 b=json.loads(raw); assert type(b)==list and len(b)==9
 for a,n in zip(b,lengths): assert type(a)==list and len(a)==n and all(type(x)==int and 0<=x<=82 for x in a)
 return b
def lcp(a,b):
 n=min(len(a),len(b)); return next((i for i in range(n) if a[i]!=b[i]),n)
def runs_scan(rows):
 out=[]; start=None
 for k,(h,o,*_) in enumerate(rows+[[0,0,0,0]],1):
  if h and o:
   if start is None: start=k
  elif start is not None: out.append([start,k-1]); start=None
 return out
def scanner(a,b):
 d=lcp(a,b); valid=0<d<min(len(a),len(b)); rows=[]; seen=False
 for k in range(1,65):
  o=valid and d+k<min(len(a),len(b)); h=o and a[d+k]==b[d+k]; risk=o and not seen
  rows.append([int(h),int(o),int(h and risk),int(risk)])
  if h: seen=True
 return {'d':d,'rows':rows,'runs':runs_scan(rows)}
def segments(a,b):
 n=min(len(a),len(b)); d=next((i for i in range(n) if a[i]!=b[i]),n)
 available=set(range(1,min(64,n-d-1)+1)) if 0<d<n else set()
 equal={k for k in available if a[d+k]==b[d+k]}; first=min(equal,default=65)
 rows=[[int(k in equal),int(k in available),int(k==first),int(k in available and k<=first)] for k in range(1,65)]
 starts=sorted(k for k in equal if k-1 not in equal); ends=sorted(k for k in equal if k+1 not in equal)
 return {'d':d,'rows':rows,'runs':[list(x) for x in zip(starts,ends)]}
def frac(a,b):
 if not b: return None
 from math import gcd
 g=gcd(a,b); return [a//g,b//g]
def stats(c,o):
 total=sum(c[:4])
 if not total or not all(o[:4]): return [None]*4
 x=[2.5,6.5,12.5,24.5]; weights=o[:4]; sw=sum(weights)
 y=[math.log((v+.5)/w) for v,w in zip(c[:4],weights)]
 xm=sum(t*w for t,w in zip(x,weights))/sw; ym=sum(t*w for t,w in zip(y,weights))/sw
 slope=sum(w*(t-xm)*(v-ym) for t,v,w in zip(x,y,weights))/sum(w*(t-xm)**2 for t,w in zip(x,weights))
 plateau=sum(c[1:4])/sum(o[1:4]); near=sum(c[1:3])/sum(o[1:3])
 early=(c[0]/o[0])/plateau if plateau else None; flat=(c[3]/o[3])/near if near else None
 ratio=early/flat if early is not None and flat else ('inf' if early and flat==0 else None)
 return [frac(c[0],total),frac(c[3],total),slope,ratio]
def calc(b):
 records={}
 for i,j in itertools.combinations(range(9),2):
  a=scanner(b[i],b[j]); z=segments(b[i],b[j]); assert a==z,(i,j); records[N[i]+'-'+N[j]]=a
 out={}
 for setting in SETS:
  names=[N[i]+'-'+N[j] for i,j in itertools.combinations(range(9),2) if (setting!='DROP_PAIR_E1_W1' or (i,j)!=(0,1)) and (setting!='DROP_BOTH_BODIES_E1_W1' or i>=2)]
  rec={n:records[n] for n in names}; rows=[{'lag':k,'recurrent':sum(v['rows'][k-1][0] for v in rec.values()),'opportunities':sum(v['rows'][k-1][1] for v in rec.values()),'events':sum(v['rows'][k-1][2] for v in rec.values()),'risk':sum(v['rows'][k-1][3] for v in rec.values())} for k in range(1,65)]
  bins=[{key:sum(r[key] for r in rows[lo-1:hi]) for key in ['recurrent','opportunities','events','risk']} for lo,hi in EDGES]
  lengths=[end-start+1 for r in rec.values() for start,end in r['runs']]; hist={str(k):lengths.count(k) for k in sorted(set(lengths))}; count=sum(r['recurrent'] for r in rows); rf=sum(k for k in lengths if k>=2)
  c=[z['recurrent'] for z in bins]; o=[z['opportunities'] for z in bins]
  out[setting]={'pair_count':len(names),'dyads':rec,'lags':rows,'bins':bins,'histogram':hist,'Lmax':max(lengths,default=0),'N4':sum(k>=4 for k in lengths),'N8':sum(k>=8 for k in lengths),'RF':frac(rf,count),'S2':sum(c[:4]),'E8':frac(sum(c[:2]),sum(c[:4])),'P8':frac(sum(o[:2]),sum(o[:4])),'marginals':stats(c,o)}
 return out
def render(c):
 return '\n'.join(f"{name}: pairs {v['pair_count']}; bins "+', '.join(f"{x['recurrent']}/{x['opportunities']}" for x in v['bins'])+f"; S2 {v['S2']}; E8 {v['E8']}; P8 {v['P8']}; runs {v['histogram']}, Lmax {v['Lmax']}, N4 {v['N4']}, N8 {v['N8']}, RF {v['RF']}; marginals {v['marginals']}." for name,v in c.items())+'\n'
def mock_prior(c):
 return [{'setting':s+'/none','lags':v['lags'], 'bins':[dict(x) for x in v['bins']]} for s,v in c.items()]
def compare(c,prior,check_bins=False):
 result={}
 for setting in SETS:
  found=[x for x in prior if x['setting']==setting+'/none']; assert len(found)==1,setting
  old=found[0]; assert len(old['lags'])==64
  for k,(a,b) in enumerate(zip(c[setting]['lags'],old['lags']),1):
   assert a['lag']==b['lag']==k,(setting,k,'lag')
   for key in ('recurrent','opportunities','events','risk'): assert a[key]==b[key],(setting,k,key,a[key],b[key])
  if check_bins: assert old['bins']==c[setting]['bins'],(setting,'bins')
  result[setting]='64 rows agree'
 return result
def route(raw,dest,lengths=L):
 assert not dest.exists(); dest.mkdir(parents=True); c=calc(adapt(raw,lengths)); put(dest/'counts.json',c); (dest/'report.txt').write_text(render(c)); return c
def same(a,b):
 assert sorted(p.name for p in a.iterdir())==sorted(p.name for p in b.iterdir()); assert all(p.read_bytes()==(a/p.name).read_bytes() for p in a.iterdir())
def synthetic():
 t=time.monotonic(); count=0
 for n in range(9):
  for hit in range(1<<n):
   for opp in range(1<<n):
    rows=[[int(hit>>i&1 and opp>>i&1),int(opp>>i&1),0,0] for i in range(n)]
    observed={i+1 for i in range(n) if hit>>i&1 and opp>>i&1}
    oracle=[[i,j] for i in range(1,n+1) for j in range(i,n+1) if all(k in observed for k in range(i,j+1)) and i-1 not in observed and j+1 not in observed]
    assert runs_scan(rows)==oracle; count+=1
 for k in [1,4,5,8,9,16,17,32,33,64,65]:
  a=[1,0]+[4]*65;b=[1,2]+[3]*65;b[1+k]=4; r=scanner(a,b); assert r==segments(a,b); assert sum(z[0] for z in r['rows'])==(k<=64)
 assert not any(x[1] for x in scanner([1,0],[1,2])['rows']); assert not any(x[1] for x in scanner([0,1],[2,1])['rows']); assert not any(x[1] for x in scanner([1,2],[1,2])['rows'])
 assert stats([0]*5,[1]*5)==[None]*4 and stats([1,1,0,0,0],[1]*5)[3]=='inf' and stats([1,0,0,0,0],[1]*5)[3] is None
 assert runs_scan([[1,1],[1,1],[0,0],[1,1]])==[[1,2],[4,4]]
 r=scanner([1,0,7,7,7,7],[1,2,7,3,7,3]); assert [sum(x[i] for x in r['rows']) for i in range(4)]==[2,4,1,1]
 assert stats([1,1,1,1,0],[1,1,1,1,1])[0:2]==[[1,4],[1,4]]
 for bad in (b'[]',enc([[0]*n for n in L[:-1]]),enc([[0]*L[1],[0]*L[0]]+[[0]*n for n in L[2:]])):
  try: adapt(bad)
  except AssertionError: pass
  else: raise AssertionError('adapter identity/length')
 b=[[0,i+1]+[20+i]*(n-2) for i,n in enumerate(L)];b[1][5]=20;b[1][8]=20;b[1][9]=20
 raw=enc(b); c=route(raw,G/'pilot'); rebuilt=route(raw,G/'pilot_rebuild'); same(G/'pilot',G/'pilot_rebuild'); prior=mock_prior(c); assert compare(c,prior,True)
 shifted=json.loads(raw);shifted[1][5]=21;shifted[1][6]=20; cs=calc(shifted);assert c['FULL']['bins'][:2]!=cs['FULL']['bins'][:2] and c['FULL']['marginals']!=cs['FULL']['marginals']
 a=[[1,1]]*4+[[0,1]]*4; z=[[1,1],[0,1]]*4;assert sum(x[0] for x in a)==sum(x[0] for x in z) and runs_scan(a)!=runs_scan(z)
 rejected=[]
 for typ in ['missing','duplicate','swapped','count','denominator','bin_order','slope','report']:
  bad=json.loads(enc(prior)); altered=json.loads(enc(c)); report=render(c)
  if typ=='missing': bad.pop(0)
  elif typ=='duplicate': bad.append(bad[0])
  elif typ=='swapped': bad[0]['setting'],bad[1]['setting']=bad[1]['setting'],bad[0]['setting']
  elif typ=='count': bad[0]['lags'][0]['recurrent']+=1
  elif typ=='denominator': bad[0]['lags'][0]['opportunities']+=1
  elif typ=='bin_order': bad[0]['bins'][0],bad[0]['bins'][1]=bad[0]['bins'][1],bad[0]['bins'][0]
  elif typ=='slope': altered['FULL']['marginals'][2]+=1
  else: report+='bad\n'
  assert sha(enc(bad)+enc(altered)+report.encode())
  try:
   compare(c,bad,True); assert altered==calc(adapt(raw)) and report==render(calc(adapt(raw)))
  except AssertionError: rejected.append(typ)
  else: raise AssertionError(typ)
 elapsed=time.monotonic()-t; put(P/'SYNTHETIC.json',{'utc':utc(),'patterns':count,'boundary_lags':[1,4,5,8,9,16,17,32,33,64,65],'semantic_corruptions_rejected':rejected,'one_tick_shift':'PASS','cluster_vs_isolated':'PASS','actual_adapter_comparator_renderer_rebuild':'PASS','elapsed_seconds':elapsed,'forecast_seconds':2*elapsed+1200})
 print('controls',elapsed,count)
if __name__=='__main__':
 if sys.argv[1]=='synthetic': synthetic()
 elif sys.argv[1]=='target':
  p=Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json');raw=p.read_bytes();assert len(raw)==8165 and sha(raw)=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d'; b=adapt(raw); assert [max(lcp(b[i],b[j]) for j in range(9) if i!=j) for i in range(9)]==[24,24,24,5,9,5,20,20,20];(G/'projection.json').write_bytes(raw);route(raw,G/'sealed');put(P/'SEAL.json',{'utc':utc(),'projection_sha256':sha(raw),'counts_sha256':sha((G/'sealed/counts.json').read_bytes()),'report_sha256':sha((G/'sealed/report.txt').read_bytes())})
 elif sys.argv[1]=='rebuild':
  raw=(G/'projection.json').read_bytes(); assert sha(raw)=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d';route(raw,G/'rebuild');same(G/'sealed',G/'rebuild');put(P/'REBUILD.json',{'utc':utc(),'status':'PASS','byte_identical':['counts.json','report.txt']})
