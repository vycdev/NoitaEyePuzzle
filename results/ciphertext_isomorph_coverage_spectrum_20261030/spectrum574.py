#!/usr/bin/env python3
import os
os.environ['OPENBLAS_NUM_THREADS']='1';os.environ['OMP_NUM_THREADS']='1';os.environ['MKL_NUM_THREADS']='1'
import csv,datetime,hashlib,itertools,json,random,sys,time
from collections import defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; G=P/'generated';G.mkdir(exist_ok=True)
K0=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main');LF=Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030/generated');CACHE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json')
START=datetime.datetime.fromisoformat('2026-10-30T07:22:39+00:00'); TH=[16,24,32]; OPEN=[25,25,25,6,10,6,21,21,21]; LENS=[98,102,117,101,136,123,118,119,113]; NAMES=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
def clock(stage):
 t=datetime.datetime.now(datetime.timezone.utc);s=(t-START).total_seconds();assert s<9000
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':t.isoformat(),'elapsed_seconds':s})+'\n')
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(p):return [json.loads(x) for x in p.open()]
def opening(i,j):
 if i<3 and j<3:return 24
 if i>=3 and j>=3:
  if i in (6,7,8) and j in (6,7,8):return 20
  if i in (4,6,7,8) and j in (4,6,7,8):return 9
  return 5
 return 2
def pattern(w):
 d={};return tuple(d.setdefault(v,len(d)) for v in w)
def coverage(b,thresholds=TH,masked=True,protected=OPEN,iso=True):
 n=len(b);marks={L:[set() for _ in b] for L in thresholds}
 for L in thresholds:
  maps=[]
  for x in b:
   d=defaultdict(list)
   for i in range(len(x)-L+1):d[pattern(x[i:i+L]) if iso else tuple(x[i:i+L])].append(i)
   maps.append(d)
  for a,c in itertools.combinations(range(n),2):
   cut=opening(a,c) if masked else 0
   for key,ii in maps[a].items():
    jj=maps[c].get(key,()); ia=[i for i in ii if i>=cut];jb=[j for j in jj if j>=cut]
    if not ia or not jb:continue
    for i in ia:marks[L][a].update(range(i,i+L))
    for j in jb:marks[L][c].update(range(j,j+L))

 den=sum(len(x)-(protected[i] if protected else 0) for i,x in enumerate(b))
 return {str(L):sum(sum(j >= (protected[i] if protected else 0) for j in m) for i,m in enumerate(marks[L]))/den for L in thresholds}
def eye():
 raw=CACHE.read_bytes();assert sha(raw)=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d';cached=json.loads(raw)
 b={k:[] for k in NAMES}
 with (ROOT/'data/derived/trigrams.csv').open(newline='') as f:
  for row in csv.DictReader(f):b[row['message']].append(int(row['value']))
 direct=[b[n][1:] for n in NAMES];assert [len(x) for x in direct]==LENS and cached==direct
 return direct,cached
def fixtures():
 rng=random.Random(57424)
 # Random repeated-symbol bodies make accidental isomorphs unlikely; independently shuffle both backgrounds.
 a=[i%5 for i in range(80)];b=[i%5+10 for i in range(80)];rng.shuffle(a);rng.shuffle(b)
 # Find isolated plant using predetermined fixture seed and predeclared exact criterion, no observed data involved.
 for attempt in range(1,10001):
  x=a.copy();y=b.copy();frag=[rng.randrange(5) for _ in range(24)];x[30:54]=frag;y[30:54]=[z+10 for z in frag]
  if coverage([x,y],masked=False,protected=None)=={'16':.3,'24':.3,'32':0.}:break
 else:raise RuntimeError('could not construct isolated plant')
 # Shared opening test needs a nonisomorphic background and no cross-boundary isomorph.
 for attempt2 in range(1,10001):
  x=[rng.randrange(5) for _ in range(80)];y=[rng.randrange(5)+10 for _ in range(80)];y[:24]=x[:24]
  if coverage([x,y],masked=True,protected=None)=={'16':0.,'24':0.,'32':0.}:break
 else:raise RuntimeError('could not construct masked fixture')
 return a,b,frag,x,y,attempt,attempt2
def controls():
 a,b,frag,x,y,attempt,attempt2=fixtures();p=a.copy();q=b.copy();p[30:54]=frag;q[30:54]=[z+10 for z in frag]
 z=coverage([a,a],masked=False,protected=None);v=coverage([p,q],masked=False,protected=None);s=coverage([a,b],masked=False,protected=None);m=coverage([x,y],masked=True,protected=None)
 direct,cached=eye();ec=coverage(direct);cc=coverage(cached)
 tests={'identical_unmasked':{'expected':{'16':1.,'24':1.,'32':1.},'actual':z},'planted_24_unmasked':{'expected':{'16':.3,'24':.3,'32':0.},'actual':v},'independent_shuffled_unmasked':{'expected':{'16':0.,'24':0.,'32':0.},'actual':s},'shared_opening_pair_masked':{'expected':{'16':0.,'24':0.,'32':0.},'actual':m},'eye_direct_equals_cache':{'expected':True,'actual':ec==cc}}
 for t in tests.values():t['pass']=t['expected']==t['actual']
 result={'tests':tests,'eye':ec,'fixture_seed':57424,'plant_attempt':attempt,'opening_attempt':attempt2,'fixes':[],'status':'PASS' if all(z['pass'] for z in tests.values()) else 'FAILED_CONTROL'}
 return result
def load():
 raw=(K0/'raw.jsonl').read_bytes();assert sha(raw)=='98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5'; k=[json.loads(s) for s in raw.splitlines()];assert len(k)==384
 l=[x for x in rows(LF/'main_packets.jsonl') if x['id']=='TC6' and not x['control']];assert len(l)==32
 ks={x['trial']:x for x in rows(K0/'scores.jsonl')};ls={x['trial']:x for x in rows(LF/'main_scores.jsonl') if x['id']=='TC6' and not x['control']};assert len(ks)==384 and len(ls)==32
 return k,l,ks,ls
def make(x,score,family):
 assert [len(t) for t in x['S']]==LENS and [len(t) for t in x['pt']]==LENS
 assert sha(json.dumps(x['pt'],separators=(',',':'),ensure_ascii=False).encode())==x['source_hash']
 return {'family':family,'trial':x['trial'],'language':x['language'],'source_hash':x['source_hash'],'plaintext16':coverage(x['pt'],[16],True,None,False)['16'],'C':coverage(x['S']),'S2':score['S2'],'E8':score['E8']}
def rho(a,b):
 r=spearmanr(a,b);return None if not np.isfinite(r.statistic) else float(r.statistic)
def quant(v,ps=(.025,.5,.975)):return [float(x) for x in np.quantile(v,ps)]
def assemble(k,l,ks,ls):return [make(x,ks[x['trial']],'K0') for x in k]+[make(x,ls[x['trial']],'LF4-TC6') for x in l]
def main():
 clock('stage1 start');co=controls();save(P/'CONTROLS.json',co);clock('stage1 checkpoint');assert co['status']=='PASS'
 clock('stage2 start');k,l,ks,ls=load();allrows=assemble(k,l,ks,ls);save(G/'rows.json',allrows)
 rs={fam:[x for x in allrows if x['family']==fam] for fam in ('K0','LF4-TC6')};corr={fam:{str(L):rho([x['plaintext16'] for x in r],[x['C'][str(L)] for x in r]) for L in TH} for fam,r in rs.items()}
 med={f'{fam}/{lang}':float(np.median([x['plaintext16'] for x in r if x['language']==lang])) for fam,r in rs.items() for lang in ('en','fi')}
 # 567 LF4 reported all 40 main+pilot groups; calculate published medians on identical set independently.
 pilot=[x for x in rows(LF/'pilot_packets.jsonl') if x['id']=='TC6' and not x['control']];assert len(pilot)==8
 for lang in ('en','fi'):
  vals=[x['plaintext16'] for x in rs['LF4-TC6'] if x['language']==lang]+[coverage(x['pt'],[16],True,None,False)['16'] for x in pilot if x['language']==lang];med['LF4-TC6-40/'+lang]=float(np.median(vals))
 expected={'K0/en':.3330,'K0/fi':.3427,'LF4-TC6-40/en':.3389,'LF4-TC6-40/fi':.3544};checks={key:abs(med[key]-v)<=.005 for key,v in expected.items()};assert all(checks.values()),(med,checks)
 best=max((16,24),key=lambda z:(corr['K0'][str(z)],-z));passed=corr['K0'][str(best)]>=.30
 gate={'status':'PASS' if passed else 'PROXY_INVALID','plaintext_ciphertext_spearman':corr,'best_L':best,'plaintext_medians':med,'published_median_checks':checks,'eye':co['eye'],'n':{fam:len(r) for fam,r in rs.items()}}
 save(P/'GATE.json',gate);clock('stage2 checkpoint')
 clock('stage3 start' if passed else 'proxy invalid descriptive bands start');bands={}
 for fam,r in rs.items():
  bands[fam]={}
  for L in TH:
   key=str(L);v=[x['C'][key] for x in r];e=co['eye'][key]; q=quant(v);pct=(sum(t<e for t in v)+.5*sum(t==e for t in v))/len(v)
   bands[fam][key]={'band':q,'eye':e,'eye_percentile':pct,'spearman_S2':rho(v,[x['S2'] for x in r]),'spearman_E8':rho(v,[x['E8'] for x in r])}
  if passed:
   q=bands[fam][str(best)]['band'];e=co['eye'][str(best)];bands[fam]['verdict']='REFERENCE_OVERSHARES' if e<q[0] else 'REFERENCE_UNDERSHARES' if e>q[2] else 'SHARING_CALIBRATED'
  else:bands[fam]['verdict']='PROXY_INVALID'
 save(P/'BANDS.json',bands)
 matched={'status':'not performed: PROXY_INVALID'}
 if passed:
  quart=quant([x['C'][str(best)] for x in rs['K0']],(.25,.75));width=(quart[1]-quart[0])/2;matched={'best_L':best,'width':width,'families':{}}
  for fam,r in rs.items():
   sub=[x for x in r if abs(x['C'][str(best)]-co['eye'][str(best)])<=width+1e-15];n=len(sub);limit=20 if fam=='K0' else 6
   matched['families'][fam]={'n':n,'status':'adequate' if n>=limit else 'too few','S2':quant([x['S2'] for x in sub]) if n else None,'E8':quant([x['E8'] for x in sub]) if n else None}
 save(P/'MATCHED.json',matched);clock('stage3 checkpoint' if passed else 'proxy invalid bands checkpoint')
 clock('stage4 start');dest=G/'rebuild';dest.mkdir(exist_ok=False);reb={'controls':controls(),'eye':coverage(eye()[0]),'rows':assemble(k[::12],l[::4],ks,ls)};save(dest/'rebuild.json',reb)
 old={'controls':co,'eye':co['eye'],'rows':rs['K0'][::12]+rs['LF4-TC6'][::4]};eq=canon(old)==canon(json.loads((dest/'rebuild.json').read_text()));save(P/'REBUILD.json',{'empty_directory':True,'n_K0':32,'n_LF4':8,'controls_eye_and_rows_canonical_equal':eq,'status':'PASS' if eq else 'FAIL'});assert eq;clock('stage4 checkpoint')
if __name__=='__main__':main()
