#!/usr/bin/env python3
"""Step 537 continuation. Fixed inputs; one process and numerical thread."""
import os
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
import copy,csv,hashlib,json,math,time,itertools,sys
from pathlib import Path
from fractions import Fraction
import numpy as np
import audit537_corrected as a
ROOT=Path(__file__).resolve().parent
OLD=a.OLD
PRE=ROOT/'PRECHECK_FINAL.json'

def put(path,obj):a.save(path,obj)
def clock(label,**kw):a.stamp('final_'+label,**kw)
def sample_adapter():
 # Exercise exactly the published 522 column schema for the whole 48-cell index,
 # without opening its rows or numerical results before our seal.
 rows=[]
 for law in ('k1','natural'):
  for g in range(8):
   for fam in ('K0','WF11','COR38'):
    z=(g+1)/144;l=(g+2)/144
    x=dict(family=fam,law=law,group=str(g),language='en' if g<4 else 'fi',early_hits=str(g+1),late_hits=str(g+2),Z=str(z),late=str(l),D=str(l-z),expected_Z=str(z),expected_late=str(l),expected_D=str(l-z),expected_early_hits=str(g+1),expected_late_hits=str(g+2))
    y=a.historical_adapter(x);assert y['group']==g and abs(y['D']-(y['L']-y['Z']))<1e-15
    rows.append(y)
 assert len(rows)==len({(x['law'],x['group'],x['family']) for x in rows})==48
 return rows

def summarize(rows):
 assert len(rows)==48 and len({(r['law'],r['group'],r['family']) for r in rows})==48
 cells={}
 for fam in ('K0','WF11','COR38'):
  for law in ('k1','natural'):
   rs=sorted((r for r in rows if r['family']==fam and r['law']==law),key=lambda r:r['group']); assert [r['group'] for r in rs]==list(range(8))
   x=np.array([[r['Z'],r['L'],r['D']] for r in rs]);m=np.array([[r['expected_Z'],r['expected_L'],r['expected_L']-r['expected_Z']] for r in rs]);
   cells[fam+'_'+law]=dict(observed=x.mean(axis=0).tolist(),expectation=m.mean(axis=0).tolist(),language={lang:dict(observed=x[sl].mean(0).tolist(),expectation=m[sl].mean(0).tolist(),covariance=np.cov(x[sl],rowvar=False,ddof=1).tolist()) for lang,sl in [('en',slice(0,4)),('fi',slice(4,8))]},pooled_covariance=np.cov(x,rowvar=False,ddof=1).tolist(),within_strata_covariance=((np.cov(x[:4],rowvar=False,ddof=1)+np.cov(x[4:],rowvar=False,ddof=1))/2).tolist())
 gap=cells['K0_natural']['expectation'][0]-4/144
 return dict(cells=cells,gap=gap,threshold=4/144,even_n=a.required(gap),status='POSITIVE' if gap>0 else 'NO_POSITIVE_GAP')

def bound_table(gap):
 gaps=[.01,.02,.04,gap]
 return dict(alpha=.025,power=.8,precision={str(n):{'Z_L':a.bounds(n,1),'D':a.bounds(n,2)} for n in (8,16,32,64,128,256,512,1024)},gap_rows=[dict(gap=g,unit_range_n=a.required(g),D_range_n=a.required(g,2),status='POSITIVE' if g>0 else 'NO_POSITIVE_GAP') for g in gaps])

def numerical_report(m,b):
 c=m['cells']['K0_natural'];return 'K0-natural fixed-key empirical-plan early expectation %.15g, threshold %.15g, gap %.15g, sufficient even n %s.'%(c['expectation'][0],m['threshold'],m['gap'],m['even_n'] if m['even_n'] is not None else 'NO_POSITIVE_GAP')

def semantic_report(m,b,text):
 assert text==numerical_report(m,b);assert b==bound_table(m['gap'])
 assert 0<=m['cells']['K0_natural']['expectation'][0]<=1
 assert m['even_n']==a.required(m['gap'])

def preflight():
 stamp=time.monotonic();toy=a.toy();a.semantic_controls();adapter=sample_adapter()
 # Exercise summaries, real numerical-report pathway, and empty owned-store rebuild
 # using complete 48-row schema-compatible synthetic rows. No random data.
 mock=[]
 for x in adapter:
  mock.append(dict(**{k:x[k] for k in ('law','group','family','language','Z','L','D','expected_Z','expected_L')}))
 x=summarize(mock);b=bound_table(x['gap']);report=numerical_report(x,b);semantic_report(x,b,report)
 store=ROOT/'generated'/'empty_preflight';store.mkdir(parents=True,exist_ok=True)
 assert not any(store.iterdir()),'preflight rebuild storage must start empty'
 put(store/'rows.json',mock);put(store/'summary.json',x);put(store/'bounds.json',b);(store/'report.txt').write_text(report+'\n')
 rows2=a.load(store/'rows.json');x2=summarize(rows2);b2=bound_table(x2['gap']);assert x2==x and b2==b and numerical_report(x2,b2)==report
 for item in store.iterdir():item.unlink()
 store.rmdir()
 # A rehashed fault in a report or table must fail semantic validation.
 rejected=[]
 for name in ('n','range','report'):
  bb=copy.deepcopy(b);rr=report
  if name=='n':bb['gap_rows'][0]['unit_range_n']-=2
  if name=='range':bb['precision']['8']['Z_L']=2
  if name=='report':rr+=' fresh-key population'
  payload=json.dumps([x,bb,rr],sort_keys=True).encode(); digest=hashlib.sha256(payload).hexdigest();assert digest==hashlib.sha256(payload).hexdigest()
  try:semantic_report(x,bb,rr)
  except AssertionError:rejected.append(name)
 assert len(rejected)==3
 return dict(status='PASS',adapter_rows=len(adapter),empty_reconstruction='PASS',numerical_report=report,report_rehashed_faults=rejected,toy=toy,elapsed=time.monotonic()-stamp)

def source_verify(law,g,manifest):
 path=OLD/'generated'/f'{law}_{g}_source.json';m=manifest[str(path)];assert path.stat().st_size==m['bytes'] and a.sha(path)==m['sha256'];s=a.load(path);pt=s['pt'];E={t for d in a.SPLITS for t in range(d,d+int(s['K'][str(d)]))};assert sorted(E)==s['events']
 # Prefix-class equality follows the frozen split table. At event ticks each
 # live class receives a distinct letter; outside events every live body agrees.
 for t in range(max(a.LENS)):
  live=[i for i,L in enumerate(a.LENS) if t<L]
  for i,j in itertools.combinations(live,2):
   d=next(d for x,y,d in a.PAIRS if x==i and y==j)
   same=(t<d) or (t not in E)
   assert (pt[i][t]==pt[j][t])==same
 for d in a.SPLITS:
  k=int(s['K'][str(d)]);assert k>=1 and d in E and d+k-1 in E
  if d+k not in E:assert all(not (e<=d+k<e+int(s['K'][str(e)])) for e in a.SPLITS)
 return s

def run_row(law,g,fam,manifest,keys,direct=False):
 source_verify(law,g,manifest)
 return a.read_inputs(law,g,fam,manifest,keys,direct)

def replay(manifest,keys):
 return [run_row(law,g,fam,manifest,keys) for law in ('k1','natural') for g in range(8) for fam in ('K0','WF11','COR38')]

def historical(rows):
 # Detailed historical data are first opened here, after SEAL_FINAL.
 old=a.load(OLD/'PILOT_ROWS.json'); ours={(r['law'],r['group'],r['family']):r for r in rows};assert len(old)==len(ours)==48
 errors=[];maxerr=0;checks=0
 for h in old:
  ident=(h['law'],h['group'],h['family']);r=ours[ident]
  for name in ('language','K','events','counts'):
   checks+=1
   if r[name]!=h[name]:errors.append([ident,name])
  assert len(r['expected_occ'])==len(h['expected_occ'])==32
  e=max(abs(x-y) for x,y in zip(r['expected_occ'],h['expected_occ']));maxerr=max(maxerr,e)
  if e>1e-11:errors.append([ident,'expected_occ',e])
 p=Path('results/duration_pilot_whole_group_sample_bounds_20261030');csvrows=list(csv.DictReader((p/'ROWS.csv').open()));assert len(csvrows)==48;max522=0
 for h in csvrows:
  v=a.historical_adapter(h);ident=(v['law'],v['group'],v['family']);r=ours[ident]
  for name in ('language','early','late','Z','L','D','expected_Z','expected_L'):
   if isinstance(v[name],str):good=v[name]==r[name]
   else:
    dif=abs(v[name]-r[name]);max522=max(max522,dif);good=dif<1e-11
   if not good:errors.append([ident,'522:'+name])
  for name,val in [('expected_D',r['expected_L']-r['expected_Z']),('expected_early',sum(r['expected_occ'][:4])),('expected_late',sum(r['expected_occ'][4:8]))]:
   dif=abs(v[name]-val);max522=max(max522,dif)
   if dif>1e-11:errors.append([ident,'522:'+name,dif])
  # 522 moment_max_error refers to its comparison with 490; validate its claim
  # with our own per-row maximum, allowing floating roundoff.
  if abs(float(h['moment_max_error']))>1e-11:errors.append([ident,'522:moment_max_error',h['moment_max_error']])
 result=a.load(p/'RESULT.json');toy=a.load(p/'TOY.json')
 return dict(rows490=len(old),rows522=len(csvrows),checks490=checks,max_moment_error=maxerr,max_522_numeric_error=max522,errors=errors,result522=result,toy522=toy)

def main():
 clock('preflight_start');pre=preflight();put(PRE,pre);clock('preflight_end',status=pre['status']);
 pins={str(x.name):a.sha(x) for x in (ROOT/'audit537_corrected.py',ROOT/'final537.py')};put(ROOT/'FREEZE_FINAL.json',dict(utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),pins=pins,preflight_sha256=a.sha(PRE),scope='original 48 carriers only; no new keys, plans or groups; no historical rows before own seal'))
 manifest={x['path']:x for x in a.load(OLD/'GENERATED_MANIFEST.json')['files']};keys=a.load(OLD/'KEYS.json')['keys'];clock('pilot_start');t=time.monotonic()
 pilot=[run_row('natural',g,'K0',manifest,keys,True) for g in (0,4)];put(ROOT/'PILOT_FINAL.json',pilot);fault=a.pilot_faults(pilot[0],next(k for k in keys if k['family']=='K0' and k['language']=='en'));put(ROOT/'FAULTS_FINAL.json',fault)
 elapsed=time.monotonic()-t; forecast=elapsed*48
 clock('pilot_end',seconds=elapsed,doubled_census_forecast_seconds=forecast)
 if forecast>9000:clock('TIME_LIMIT');return
 assert all(a.sha(ROOT/name)==h for name,h in pins.items())
 clock('census_start');rows=replay(manifest,keys);summ=summarize(rows);bounds=bound_table(summ['gap']);report=numerical_report(summ,bounds);semantic_report(summ,bounds,report)
 put(ROOT/'ROWS_FINAL.json',rows);put(ROOT/'SUMMARY_FINAL.json',summ);put(ROOT/'BOUNDS_FINAL.json',bounds);(ROOT/'NUMERICAL_FINAL.txt').write_text(report+'\n')
 files=['ROWS_FINAL.json','SUMMARY_FINAL.json','BOUNDS_FINAL.json','NUMERICAL_FINAL.txt','PRECHECK_FINAL.json','FREEZE_FINAL.json','PILOT_FINAL.json','FAULTS_FINAL.json']
 put(ROOT/'SEAL_FINAL.json',dict(utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),pins={f:a.sha(ROOT/f) for f in files},rows=len(rows)));clock('census_sealed',rows=len(rows))
 clock('historical_start');hist=historical(rows);put(ROOT/'HISTORICAL_FINAL.json',hist);clock('historical_end',errors=len(hist['errors']),maxerr=hist['max_moment_error'])
 clock('rebuild_start');again=replay(manifest,keys);m2=summarize(again);b2=bound_table(m2['gap']);r2=numerical_report(m2,b2);h2=historical(again);assert again==rows and m2==summ and b2==bounds and r2==report and h2==hist
 # Full regeneration of toy and preflight moments, covariance and convolutions.
 assert a.toy()==pre['toy'];
 store=ROOT/'generated'/'empty_final';store.mkdir(parents=True,exist_ok=True);assert not any(store.iterdir())
 for name,obj in [('rows.json',again),('summary.json',m2),('bounds.json',b2),('historical.json',h2),('toy.json',a.toy())]:put(store/name,obj)
 (store/'numerical.txt').write_text(r2+'\n')
 assert a.load(store/'rows.json')==rows and a.load(store/'summary.json')==summ and a.load(store/'bounds.json')==bounds and a.load(store/'historical.json')==hist and a.load(store/'toy.json')==pre['toy'] and (store/'numerical.txt').read_text()==report+'\n'
 for item in store.iterdir():item.unlink()
 store.rmdir()
 put(ROOT/'REBUILD_FINAL.json',dict(status='PASS',rows=len(again),carrier_rows=True,summary=True,bounds=True,report=True,historical=True,legal_toy=True));clock('rebuild_end')
if __name__=='__main__':main()
