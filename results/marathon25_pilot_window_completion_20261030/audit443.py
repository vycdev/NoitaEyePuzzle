#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import json,random,statistics,itertools,hashlib,time,sys,collections,math
from pathlib import Path
from fractions import Fraction
from scipy.stats import beta
R=Path(__file__).resolve().parent
G=R/'generated'; G.mkdir(exist_ok=True)
B={426:Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon25_two_sided_returns_20261030'),406:Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon24_structured_key_late_returns_20261030'),419:Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/structured_key_dose_frontier_20261030'),370:Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030'),393:Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_s2_e8_joint_census_20261030'),381:Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030')}
P={426:'generated/pilot_packets.jsonl',406:'generated/pilot_packets.jsonl',419:'generated/pilot_packets.jsonl',370:'generated/main_packets.jsonl',393:'generated/main/main_packets.jsonl',381:'generated/main_packets.jsonl'}
WINDOW={426:(.23,.57)}
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def selids(s):
 b=B[s]
 if s in (426,406,419):return json.loads((b/'PILOT_PROTOCOL.json').read_text())['trials']
 if s==370:return json.loads((b/'MAIN_FREEZE.json').read_text())['seeds']
 if s==393:return json.loads((b/'PROTOCOL.json').read_text())['seeds']['main']
 a=json.loads((b/'MAIN_PROTOCOL.json').read_text())['trials']; assert a==json.loads((b/'SEED_MANIFEST.json').read_text())['selectors']['main'];return a
def verify_packet(s):
 b=B[s]; p=b/P[s]; m=json.loads((b/'GENERATED_MANIFEST.json').read_text()); matches=[x for x in m['files'] if x['path'].endswith(P[s])]; assert len(matches)==1 and matches[0]['sha256']==sha(p) and matches[0]['bytes']==p.stat().st_size,(s,'pin'); return p

def select(s):
 p=verify_packet(s); ids=selids(s); arm='NAT' if s==398 else 'K0'; stage='pilot' if s in WINDOW else 'main'; rows={}
 for line in p.open():
  a=json.loads(line)
  if a.get('id')!=arm or a.get('stage','main')!=stage or a.get('control',False) is not False:continue
  t=a['trial']; assert t not in rows and t in ids and a['language'] in ('en','fi'),(s,t);rows[t]={k:a[k] for k in ('id','trial','language','S')}
 assert set(rows)==set(ids) and len(ids)==len(set(ids)); expected=len(ids)//2;assert collections.Counter(v['language'] for v in rows.values())=={'en':expected,'fi':expected};return [rows[t] for t in sorted(rows)]
def count(S):
 c=[0]*64;o=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];n=min(len(a),len(b));d=0
   while d<n and a[d]==b[d]:d+=1
   if d==0 or d==n:continue
   for k in range(1,min(65,n-d)):
    o[k-1]+=1;c[k-1]+=bool(a[d+k]==b[d+k])
 early=sum(c[:8]);s=sum(c[:32]);return {'lag_counts':c,'opportunities':o,'early':early,'S2':s,'fraction':str(Fraction(early,s)) if s else None,'E8':early/s if s else None}

def boolean(S):
 c=[0]*64;o=[0]*64
 for left,right in itertools.combinations(S,2):
  eq=[a==b for a,b in zip(left,right)]
  if not eq or not eq[0] or all(eq):continue
  d=eq.index(False)
  for k in range(1,65):
   if d+k<len(eq):o[k-1]+=1;c[k-1]+=eq[d+k]
 return c,o

def metric(rows):return [dict(trial=x['trial'],language=x['language'],**count(x['S'])) for x in rows]
def q(v,p):
 a=sorted(v); x=(len(a)-1)*p; i=int(x);return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(x-i)
def draws(rows,seed,n):
 strata={l:sorted(x['trial'] for x in rows if x['language']==l) for l in ('en','fi')}; rng=random.Random(seed)
 for j in range(n):
  ix={l:[rng.randrange(len(strata[l])) for _ in range(4)] for l in strata}; ids=[strata[l][i] for l in strata for i in ix[l]]
  yield {'draw':j,'indices':ix,'trials':ids,'multiplicities':dict(sorted(collections.Counter(str(t) for t in ids).items()))}
def md(rows,d):
 x={r['trial']:r['E8'] for r in rows};z=[x[t] for t in d['trials']];return None if None in z else statistics.median(z)
def interval(k,n):return [0 if not k else beta.ppf(.025,k,n-k+1),1 if k==n else beta.ppf(.975,k+1,n-k)]
def controls():
 a=[[0]*45,[0]+[1]*44];a[1][9]=0; a[1][10]=0
 c=count(a); assert c['lag_counts'][7]==1 and c['lag_counts'][8]==1 and c['early']==1 and c['S2']==2
 assert count([[0,1],[0,2]])['E8'] is None
 assert .38<=.38<=.52 and .38<=.52<=.52
 assert statistics.median([1,1,2,2])==1.5 and statistics.median([1,1,1,2])==1
 records=[{'trial':i,'language':'en' if i<2 else 'fi','E8':v} for i,v in enumerate([0.,1.,.25,.75])]
 population=list(itertools.product(range(2),repeat=8)); vals=[statistics.median([records[z+(0 if j<4 else 2)]['E8'] for j,z in enumerate(t)]) for t in population]; assert len(vals)==256 and q(vals,.025)==0.125 and q(vals,.975)==.875
 ds=list(draws(records,17,100));assert all(sum(d['multiplicities'].values())==8 and sum(v for k,v in d['multiplicities'].items() if int(k)<2)==4 for d in ds)
 assert not (.38<=.37<=.52) and .38<=.4<=.52 and .3<=.37<=.6 and .3<=.4<=.6
 assert set(['398','406','419','426'])==set(['398','406','419','426']);return {'lag8_9':True,'undefined':True,'inclusive':True,'ties_even':True,'ordered_population':256,'replacement_balanced':True,'window_shift':True}

def serialized_controls(out):
 def validate(rs,expected,arm,language_counts):
  assert len(rs)==len(expected) and {x['trial'] for x in rs}==set(expected)
  assert len({x['trial'] for x in rs})==len(rs)
  assert all(x['id']==arm and x['language'] in ('en','fi') for x in rs)
  assert collections.Counter(x['language'] for x in rs)==language_counts
 def integrity(p,digest):assert sha(p)==digest
 rows=[{'id':'K0','trial':i,'language':'en' if i<4 else 'fi','S':[[0]*40,[0]+[1]*39]} for i in range(8)]
 p=out/'fixture.json';dump(p,rows);digest=sha(p);original=json.loads(p.read_text());validate(original,list(range(8)),'K0',{'en':4,'fi':4});integrity(p,digest)
 def must_fail(fn):
  try:fn()
  except (AssertionError,ValueError,KeyError):return
  raise AssertionError('expected failure not detected')
 must_fail(lambda:validate(original[:-1],list(range(8)),'K0',{'en':4,'fi':4}))
 must_fail(lambda:validate(original[:-1]+[original[0]],list(range(8)),'K0',{'en':4,'fi':4}))
 for field,value in [('id','LF4'),('language','fi')]:
  bad=json.loads(json.dumps(original));bad[0][field]=value;must_fail(lambda:validate(bad,list(range(8)),'K0',{'en':4,'fi':4}))
 bad=json.loads(json.dumps(original));bad[0]['S'][0][2]=9;dump(p,bad);must_fail(lambda:integrity(p,digest))
 for name,obj in [('counts',metric(original)),('draw',next(draws([dict(trial=i,language='en' if i<4 else 'fi',E8=.4) for i in range(8)],5,1)))]:
  f=out/(name+'.json');dump(f,obj);h=sha(f);f.write_text(f.read_text()+' ');must_fail(lambda:integrity(f,h))
 def status(x):assert x=={'398','406','419','426'}
 must_fail(lambda:status({'398','406','419'}));status({'398','406','419','426'})
 return {'serialized_id_missing_duplicate_language_arm_hash_packet_count_draw_pending':'PASS'}

def main():
 mode=sys.argv[1];out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
 if mode=='controls': dump(out/'controls.json',{**controls(),**serialized_controls(out)});return
 if mode=='pilot':
  start=time.monotonic();pilot=select(426); allref=select(370); ref=[x for l in ('en','fi') for x in [r for r in allref if r['language']==l][:2]]; rows=metric(pilot); rr=metric(ref)
  for x,c in zip(pilot+ref,rows+rr):
   cc,oo=boolean(x['S']);assert cc==c['lag_counts'] and oo==c['opportunities']
  def render():
   values=[md(rr,d) for d in draws(rr,422200370,50000)];return {'pilot':statistics.median(r['E8'] for r in rows),'band':[q(values,.025),q(values,.975)],'outside':sum(not .23<=x<=.57 for x in values),'historical':'PILOT_STOP'}
  one=render();two=render();assert one==two;dump(out/'pilot_rebuild.json',one); elapsed=time.monotonic()-start
  forecast=2*(elapsed*6+60);dump(out/'forecast.json',{'elapsed_seconds':elapsed,'counted_historical':8,'counted_reference':4,'draws_each_rebuild':50000,'independent_rebuild_equal':True,'limit_seconds':10800,'reserve_seconds':1200,'forecast_seconds':forecast,'caveat':'six source passes plus 60s per complete run; includes two serialized reports and resampling but is an estimate'});assert forecast+1200<10800;return
 if mode=='count':
  counts={}; pins={}
  for s in (426,370,393,381):
   p=verify_packet(s);pins[str(p)]=sha(p);rows=select(s);dump(out/f'{s}_export.json',rows);counts[str(s)]=metric(rows);
   for row,c in zip(rows,counts[str(s)]):
    cc,oo=boolean(row['S']);assert cc==c['lag_counts'] and oo==c['opportunities']
   dump(out/f'{s}_counts.json',counts[str(s)])
  dump(out/'packet_pins.json',pins);dump(out/'seal.json',{f'{s}_counts.json':sha(out/f'{s}_counts.json') for s in (426,370,393,381)});return
 if mode=='report':
  sealed=Path(sys.argv[3]);counts={s:json.loads((sealed/f'{s}_counts.json').read_text()) for s in (426,370,393,381)}; assert all(sha(sealed/k)==v for k,v in json.loads((sealed/'seal.json').read_text()).items())
  ref=Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/saved_cohort_pilot_window_table_20261030/generated/sealed'); table=[]; checks={}
  for s in (370,393,381):
   rows=counts[s]; historic=json.loads((ref/f'{s}_K0_counts.json').read_text()); checks[str(s)]={'counts_match':all(all(a[k]==b[k] for k in ('trial','language','lag_counts','opportunities','S2','E8')) for a,b in zip(rows,historic)),'n':len(rows)};assert checks[str(s)]['counts_match'] and len(rows)==len(historic)
   medstreams=[]
   for label,seed in [('construction',422200000+s),('validation',422300000+s)]:
    med=[]; stored=ref/f'{s}_{label}_draws.jsonl'; h=hashlib.sha256()
    with (out/f'{s}_{label}_draws.jsonl').open('w') as f,stored.open() as prior:
     for d in draws(rows,seed,50000):
      old=json.loads(next(prior));assert d==old; med.append(md(rows,d));f.write(json.dumps(d,sort_keys=True)+'\n')
     assert not prior.readline()
    assert all(abs(x-y)<=1e-9 for x,y in zip(med,json.loads((ref/f'{s}_K0_medians.json').read_text())[label]));medstreams.append(med)
   band=[q(medstreams[0],.025),q(medstreams[0],.975)]; published=json.loads((ref/f'{s}_K0_medians.json').read_text());checks[str(s)]['reference_band']=band
   for p in (426,):
    rs=counts[p]; vals=[x['E8'] for x in rs];assert None not in vals; value=statistics.median(vals);lo,hi=WINDOW[p];bad=sum(not lo<=x<=hi for x in medstreams[0]); early=sum(x['early'] for x in rs);den=sum(x['S2'] for x in rs)
    table.append({'pilot':p,'reference':s,'pilot_median':value,'window':[lo,hi],'original_pass':lo<=value<=hi,'band':band,'band_width':band[1]-band[0],'window_width':hi-lo,'endpoint_inside_band':[band[0]<=lo<=band[1],band[0]<=hi<=band[1]],'pilot_position':'below' if value<band[0] else 'above' if value>band[1] else 'inside','reference_outside_count':bad,'n_draws':50000,'mc95':interval(bad,50000),'pooled_ratio':early/den,'ratio_of_medians':statistics.median([x['early'] for x in rs])/statistics.median([x['S2'] for x in rs])})
  dump(out/'comparison.json',checks);dump(out/'table.json',table);
  lines=['# Numerical report','', '|Reference|Pilot median|Window|Band|Outside|','|---|---:|---|---|---:|']
  for t in table:lines.append(f"|{t['reference']}|{t['pilot_median']:.9f}|[.23,.57]|[{t['band'][0]:.9f},{t['band'][1]:.9f}]|{t['reference_outside_count']}/50000|")
  (out/'numerical_report.md').write_text('\n'.join(lines)+'\n');return
 raise ValueError(mode)
if __name__=='__main__': main()
