import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import collections, datetime, hashlib, itertools, json, math, random, statistics, time, bisect, sys
from pathlib import Path
from scipy.special import ndtri
from scipy.stats import beta
P=Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
START=datetime.datetime(2026,10,29,17,21,13,tzinfo=datetime.timezone.utc); ANCHOR=time.monotonic()
C=['tc_late_onset|confirm|TB3|none','tc_be3_redteam|confirm|TB3|none','tb3_fresh_shape_marginals|fresh|TB3|none','marathon13|screen|Q4|original','aux155|O3']; N=['b','S2','C6','E8']; D=[1,-1,1,-1]
def dump(name,x): (P/name).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def clock(s):
 t=datetime.datetime.now(datetime.timezone.utc); elapsed=max((t-START).total_seconds(),time.monotonic()-ANCHOR); assert elapsed<10800
 with (P/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(dict(stage=s,utc=t.isoformat(),charged_seconds=elapsed))+'\n')
def auth(p,expected):
 b=Path(p).read_bytes(); h=hashlib.sha256(b).hexdigest(); assert len(b)==expected['bytes'] and h==expected['sha256'],p
 return b
def digest(obj): return hashlib.sha256(json.dumps(obj,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def recount(S):
 opening=(24,24,24,5,9,5,20,20,20); cs=[collections.Counter(s[o:]) for s,o in zip(S,opening)]; ns=[sum(c.values()) for c in cs]; n=sum(ns); allc=sum(cs,collections.Counter()); b=(83*sum(v*v for v in allc.values())-n*n)/n
 # Algebraically distinct from summing centered cross-products.
 cross=sum(sum(cs[i][x]*cs[j][x] for x in set(cs[i])|set(cs[j]))-ns[i]*ns[j]/83 for i,j in itertools.combinations(range(9),2)); c6=166*cross/n
 hit=[0]*32
 for a,z in itertools.combinations(S,2):
  lim=min(len(a),len(z)); dif=next((i for i in range(lim) if a[i]!=z[i]),lim)
  if 0<dif<lim:
   for k in range(1,33):
    if dif+k<lim and a[dif+k]==z[dif+k]: hit[k-1]+=1
 s=sum(hit); return [b,s,c6,sum(hit[:8])/s if s else None]
def prep():
 clock('before authentication and recount')
 inp=json.loads(Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/tc_joint_tail_depth_v2_20261029/INPUTS.json').read_text()); pins=json.loads(Path('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/canonical_saved_card_census_20261029/INPUT_PINS.json').read_text());
 for x in [inp['cached_vectors'],inp['canonical'],*inp['metadata_pins']]: auth(x['path'],x)
 srcs=[('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl','TB3'),('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/generated/confirm_packets.jsonl','TB3'),('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/tb3_fresh_shape_marginals_20261029/generated/main_packets.jsonl','TB3'),('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon13_20261029/generated/screen_packets.jsonl','Q4'),('/Users/vycdev/code/NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl','O3')]
 vectors={}; canon={}
 for line in open(inp['cached_vectors']['path']):
  x=json.loads(line)
  if x['cohort'] in C: vectors[(x['cohort'],x['trial'])]=x
 for line in open(inp['canonical']['path']):
  x=json.loads(line)
  if x['cohort'] in C: canon[(x['cohort'],x['trial'])]=x
 rows=[]; receipts=[]; missing=[]; samples=[]
 for ix,(path,ident) in enumerate(srcs):
  pin=next((x for x in (inp['old_source_pins'] if ix==4 else pins) if x['path']==path),None); assert pin; data=auth(path,pin); receipts.append(pin)
  packets=[]
  for line in data.splitlines():
   x=json.loads(line)
   if x['id']!=ident or (ix==3 and x.get('control') is not False): continue
   k=(C[ix],x['trial']); assert k in vectors,k
   v=vectors[k]; vals=[v.get(z) for z in N]
   if ix<4:
    y=canon[k]; assert all(v[z]==y[z] for z in N)
   packets.append((x,v,vals))
  assert len(packets)==[256,256,256,128,256][ix],(ix,len(packets))
  for lang in ('en','fi'):
   chosen=sorted((x for x in packets if x[0]['language']==lang), key=lambda x:x[0]['trial'])[:8]; assert len(chosen)==8
   for x,v,vals in chosen:
    got=recount(x['S']); assert all((a is None and b is None) or (a is not None and b is not None and abs(a-b)<1e-10) for a,b in zip(vals,got)),(ix,x['trial'],vals,got)
    samples.append(dict(cohort=C[ix],trial=x['trial'],language=lang,expected=vals,recount=got))
  for x,v,vals in packets:
   if not all(isinstance(a,(int,float)) and math.isfinite(a) for a in vals): missing.append([C[ix],x['trial']]); continue
   rows.append(dict(uid=C[ix]+'|'+str(x['trial']),cohort=C[ix],trial=x['trial'],language=x['language'],book=x['book'],values=vals,key_hash=x['key_hash'],plaintext_hash=digest(x['pt'])))
 assert len(rows)+len(missing)==1152
 # Union shared semantic key or plaintext; groups across strata stay together.
 tb=[r for r in rows if r['cohort'] in C[:3]]; parent=list(range(len(tb)))
 def root(i):
  while parent[i]!=i: parent[i]=parent[parent[i]]; i=parent[i]
  return i
 seen={}
 for i,r in enumerate(tb):
  for field in ('key_hash','plaintext_hash'):
   key=(field,r[field]);
   if key in seen: parent[root(i)]=root(seen[key])
   else: seen[key]=i
 groups=collections.defaultdict(list)
 for i,r in enumerate(tb): groups[root(i)].append(r)
 strata=collections.defaultdict(list)
 for gr in groups.values():
  key=min((r['cohort'],r['language'],str(r['book'])) for r in gr); strata[key].append(gr)
 rng=random.Random(215000001); split={'train':[],'calibration':[],'query':[]}
 # Approximate one third of each stratum. Global tie rotation maintains balance.
 for key in sorted(strata):
  grs=strata[key]; rng.shuffle(grs); local=collections.Counter()
  for gr in grs:
   dest=min(split,key=lambda z:(local[z],len(split[z]),('train','calibration','query').index(z))); split[dest].extend(r['uid'] for r in gr); local[dest]+=len(gr)
 assert len(split['calibration'])>=200 and len(split['query'])>=128
 dump('INPUTS.json',dict(cache=inp['cached_vectors'],canonical=inp['canonical'],sources=receipts,counts=dict(collections.Counter(r['cohort'] for r in rows)),missing=missing,recount_n=len(samples)))
 dump('RECOUNT.json',samples); dump('SPLITS.json',split)
 with (G/'selected.jsonl').open('w') as f:
  for r in rows: f.write(json.dumps(r,separators=(',',':'))+'\n')
 clock('authentication recount and split checkpoint')

def fit(rows):
 out=[]
 for j in range(4):
  a=sorted(r['values'][j] for r in rows); uniq=sorted(set(a)); n=len(a)
  probs=[(bisect.bisect_left(a,x)+bisect.bisect_right(a,x))/(2*n) for x in uniq]; out.append((uniq,probs,n))
 return out
def trans(x,model):
 z=[]
 for v,(u,p,n) in zip(x,model):
  if len(u)==1: z.append(0.); continue
  i=bisect.bisect_left(u,v)
  if i==0: q=p[0]
  elif i==len(u): q=p[-1]
  elif u[i]==v:q=p[i]
  else:q=p[i-1]+(p[i]-p[i-1])*(v-u[i-1])/(u[i]-u[i-1])
  z.append(float(ndtri(min(1-.5/(n+1),max(.5/(n+1),q)))))
 return sum(a*b for a,b in zip(D,z))
def independent(x,model):
 from statistics import NormalDist
 total=0.
 for j,(vals,probs,n) in enumerate(model):
  if len(vals)==1: continue
  v=x[j]; pos=bisect.bisect_right(vals,v)
  if pos==0:q=probs[0]
  elif pos==len(vals):q=probs[-1]
  else:
   lo=pos-1; frac=(v-vals[lo])/(vals[pos]-vals[lo]); q=(1-frac)*probs[lo]+frac*probs[pos]
  q=max(.5/(n+1),min(1-.5/(n+1),q)); total+=D[j]*NormalDist().inv_cdf(q)
 return total
def numerator(s,cal):return 1+sum(v>=s for v in cal)
def finalize(status,results=None):
 if status!='PASS': assert results is None; return {'status':status,'main':'NOT_RUN'}
 assert results is not None; return {'status':status,'main':results}
def intervals(k,n): return [0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1 if k==n else float(beta.ppf(.975,k+1,n-k))]
def main():
 prep(); clock('before capability preparation')
 rows=[json.loads(l) for l in (G/'selected.jsonl').open()]; by={r['uid']:r for r in rows}; split=json.loads((P/'SPLITS.json').read_text()); train=[by[i] for i in split['train']]; calrows=[by[i] for i in split['calibration']]; model=fit(train); cal=[trans(r['values'],model) for r in calrows]; m=len(cal)
 best=[max(u) if d==1 else min(u) for (u,p,n),d in zip(model,D)]; mx=trans(best,model); actual=numerator(mx,cal)/(m+1); arithmetic=1/(m+1)
 assert actual<.01 and arithmetic<.01
 # Scorer, verifier and finalizer fixtures, including intentional corruptions.
 toy=[{'values':[x,2,2*x,0.5]} for x in (0,0,1,2)]; tm=fit(toy)
 assert trans([-1,99,0,.5],tm)==trans([0,2,0,.5],tm)
 assert abs(trans([.5,2,1,.5],tm)-independent([.5,2,1,.5],tm))<1e-12
 assert numerator(1,[1,1,0])==3 and 1/100<=.01 and 2/100>.01
 assert finalize('STOP')['main']=='NOT_RUN' and finalize('PASS',{'ok':True})['main']['ok']
 def verify(record,source,score,nums):
  assert record['uid']==source['uid'] and record['values']==source['values'] and record['direction']==D
  assert abs(record['score']-score)<1e-12 and record['numerator']==nums
 fixture=dict(uid='fixture',values=[1,2,3,4],direction=D,score=1.,numerator=2); source=dict(uid='fixture',values=[1,2,3,4]); verify(fixture,source,1.,2)
 for field,val in [('uid','corrupt'),('values',[9,2,3,4]),('direction',[-1,-1,1,-1]),('numerator',3)]:
  bad=dict(fixture); bad[field]=val
  try: verify(bad,source,1.,2); raise RuntimeError('corruption accepted')
  except AssertionError: pass
 for stat in ('CAPABILITY_STOP','DISCREPANCY','MISSING_INPUT'):
  assert finalize(stat)=={'status':stat,'main':'NOT_RUN'}
 # Same-law and large-shift synthetic held-out fixtures, independent of scientific pilot.
 rr=random.Random(215001); fake=[{'values':[rr.gauss(0,1) for _ in range(4)]} for _ in range(768)]; fm=fit(fake[:256]); fc=[trans(r['values'],fm) for r in fake[256:512]]; own=sum(numerator(trans(r['values'],fm),fc)/(257)<=.01 for r in fake[512:]); shifted=sum(numerator(trans([v+10*d for v,d in zip(r['values'],D)],fm),fc)/257<=.01 for r in fake[512:]); assert own<=12 and shifted>=250
 # Seal complete design and code before scientific pilot.
 tests=dict(arithmetic_floor=arithmetic,actual_floor=actual,feasible_max=mx,cal_at_max=numerator(mx,cal)-1,fixtures={'constant_tied_interpolation_missing_exact_alpha_allpass_stop_discrepancy':True,'corrupt_identity_coordinate_direction_numerator_rejected':True,'same_law_rejections':own,'same_law_n':256,'large_shift_detections':shifted,'large_shift_n':256})
 dump('PREPARATION.json',tests)
 pins={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [P/'run.py',P/'protocol.md',P/'INPUTS.json',P/'SPLITS.json',P/'RECOUNT.json',P/'PREPARATION.json',G/'selected.jsonl']}; dump('FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sha256=pins,delivery=['PILOT.json','INDEPENDENT.json','STATUS.json','generated/scored.jsonl']))
 clock('preparation sealed; before scientific pilot')
 rng=random.Random(215000002)
 def pick(rs):
  result=[]
  for lang in ('en','fi'):
   a=sorted((r for r in rs if r['language']==lang),key=lambda r:r['uid']); rng.shuffle(a); assert len(a)>=32; result+=a[:32]
  return result
 choices={'TB3':pick([by[x] for x in split['query']]),'Q4':pick([r for r in rows if r['cohort']==C[3]]),'O3':pick([r for r in rows if r['cohort']==C[4]])}; sd=[statistics.stdev(r['values'][j] for r in train) for j in range(4)]
 scored=[]; ambiguities=[]
 # Every primary and independent calibration score retained.
 for r,s in zip(calrows,cal):
  si=independent(r['values'],model); assert abs(s-si)<1e-12; scored.append(dict(kind='calibration',uid=r['uid'],values=r['values'],score=s,independent_score=si))
 ical=[x['independent_score'] for x in scored]
 def score(kind,r,values):
  s=trans(values,model); si=independent(values,model); assert abs(s-si)<1e-12
  a=numerator(s,cal); b=numerator(si,ical)
  if a!=b: ambiguities.append(dict(kind=kind,uid=r['uid'],primary=a,independent=b,decision_changes=(a/(m+1)<=.01)!=(b/(m+1)<=.01)))
  scored.append(dict(kind=kind,uid=r['uid'],values=values,score=s,independent_score=si,numerator=a,independent_numerator=b,denominator=m+1)); return a/(m+1)<=.01
 count={}
 for kind in ('TB3','Q4','O3'):
  count[kind]=sum(score('pilot_'+kind,r,r['values']) for r in choices[kind])
 count['shift']=0
 for r in choices['TB3']:
  v=[x+2*d*s for x,d,s in zip(r['values'],D,sd)];v[1]=max(0,v[1]);v[3]=min(1,max(0,v[3]));count['shift']+=score('pilot_shift',r,v)
 passed=count['TB3']==0 and count['shift']>=52 and count['Q4']>=52 and not any(a['decision_changes'] for a in ambiguities)
 pilot=dict(counts=count,n=64,intervals={k:intervals(v,64) for k,v in count.items()},passed=passed,sd=sd,selected={k:[r['uid'] for r in v] for k,v in choices.items()},forecast='At most 768 additional score evaluations; serial runtime under minutes on this machine.')
 dump('PILOT.json',pilot); clock('binding pilot checkpoint')
 mainresults=None
 if passed:
  mainresults={}
  for kind,rs in [('TB3',[by[x] for x in split['query']]),('Q4',[r for r in rows if r['cohort']==C[3]]),('O3',[r for r in rows if r['cohort']==C[4]])]:
   used={r['uid'] for r in choices[kind]}; rest=[r for r in rs if r['uid'] not in used]; k=sum(score('main_'+kind,r,r['values']) for r in rest); mainresults[kind]=dict(n=len(rest),rejections=k,interval=intervals(k,len(rest)))
  countshift=0
  for r in [by[x] for x in split['query'] if x not in {z['uid'] for z in choices['TB3']}]:
   v=[x+2*d*s for x,d,s in zip(r['values'],D,sd)];v[1]=max(0,v[1]);v[3]=min(1,max(0,v[3]));countshift+=score('main_shift',r,v)
  mainresults['shift']=dict(n=mainresults['TB3']['n'],rejections=countshift,interval=intervals(countshift,mainresults['TB3']['n']))
  if any(a['decision_changes'] for a in ambiguities):passed=False;mainresults=None
 with (G/'scored.jsonl').open('w') as f:
  for r in scored:f.write(json.dumps(r,separators=(',',':'))+'\n')
 dump('INDEPENDENT.json',dict(scored_n=len(scored),calibration_n=m,max_score_abs_error=max(abs(x['score']-x['independent_score']) for x in scored),numerator_discrepancies=ambiguities,decision_changing=sum(a['decision_changes'] for a in ambiguities)))
 dump('STATUS.json',dict(pilot=pilot['passed'],main=mainresults if passed else 'NOT_RUN',eye='NOT_EVALUATED',readable='NONE',split_sizes={k:len(v) for k,v in split.items()},floor=actual,calibration_ties=len(cal)-len(set(cal))))
 clock('verification and results checkpoint')
if __name__=='__main__': main()
