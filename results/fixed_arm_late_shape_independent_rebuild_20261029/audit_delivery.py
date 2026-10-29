#!/usr/bin/env python3
import json,csv,math,statistics,time
from fractions import Fraction
from pathlib import Path
import rebuild as r
P=r.P;G=r.G;old=Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/fixed_arm_late_shape_replication_20261029');scores=r.read(G/'main_scores.jsonl');summary=json.loads((G/'main_delivery/SUMMARY.json').read_text());historical=json.loads((old/'SUMMARY.json').read_text())
bad,schema=r.compare(scores,r.read(old/'generated/main_scores.jsonl'));bs,ss=r.compare(summary,historical)
with (old/'CASES.csv').open() as f: rows=list(csv.DictReader(f))
errors=[]
for a,b in zip(scores,rows):
 for k,v in b.items():
  v=None if not v else v
  if k in r.NAMES and v not in (None,'+inf','-inf'):v=float(v)
  if k=='trial':v=int(v)
  dif,_=r.compare(a[k],v,k);errors+=dif
assert len(rows)==len(scores)
# Independently recompute every cell's median and rank endpoints and lag/bin sums.
checks=0;missing=[]
for arm in r.ARMS:
 for lang in ('all','en','fi'):
  selected=[v for v in scores if v['id']==arm and (lang=='all' or v['language']==lang)];cell=summary['cells'][arm][lang]
  for field in r.NAMES:
   vals=sorted(r.decode(q[field]) for q in selected if q[field] is not None);n=len(vals);z=cell[field]
   if n:
    median=vals[n//2] if n%2 else (vals[n//2-1]+vals[n//2])/2
    ranks=[math.ceil(n/40),math.ceil(39*n/40)];target=[vals[ranks[0]-1],vals[ranks[1]-1]]
    assert z['n']==n and z['missing']==len(selected)-n and z['ranks']==ranks and r.decode(z['median'])==median and [r.decode(x) for x in z['central95']]==target
   else:assert z['median'] is None
   missing.append([arm,lang,field,z['missing'],z.get('infinite',0)]);checks+=1
  for i in range(64):
   assert cell['lag_counts'][i]==sum(q['lag_counts'][i] for q in selected);assert cell['lag_opportunities'][i]==sum(q['opportunities'][i] for q in selected);checks+=2
  for i,(lo,hi) in enumerate(r.EDGES):
   assert cell['pooled_counts'][i]==sum(cell['lag_counts'][lo:hi]);assert cell['pooled_opportunities'][i]==sum(cell['lag_opportunities'][lo:hi]);checks+=2
by={(x['trial'],x['id']):x for x in scores};ids=sorted({x['trial'] for x in scores});tails={}
for arm in r.ARMS[1:]:
 ds=[]
 for i in ids:
  a=by[i,'TB3']['E8_fraction'];b=by[i,arm]['E8_fraction'];ds.append(Fraction(a[0],a[1])-Fraction(b[0],b[1]))
 pos=sum(x>0 for x in ds);neg=sum(x<0 for x in ds);n=pos+neg
 # Pascal recurrence independent of aggregate's binomial-combination summation.
 coeff=1;num=0
 for k in range(n+1):
  if k>=pos:num+=coeff
  if k<n:coeff=coeff*(n-k)//(k+1)
 z=summary['directional'][arm];assert (pos,neg,len(ds)-n,num,2**n)==(z['positive'],z['negative'],z['ties'],z['numerator'],z['denominator']);tails[arm]=[num,2**n]
 for lang in ('all','en','fi'):
  group=[i for i in ids if lang=='all' or by[i,'TB3']['language']==lang]
  for field in r.NAMES:
   vals=[]
   for i in group:
    a=r.decode(by[i,'TB3'][field]);b=r.decode(by[i,arm][field])
    if a is not None and b is not None:
     d=a-b
     if not math.isnan(d):vals.append(d)
   vals.sort();z=summary['paired_TB3_minus_arm'][arm][lang][field];n=len(vals)
   if n:
    m=vals[n//2] if n%2 else (vals[n//2-1]+vals[n//2])/2;lo=math.ceil(n/40);hi=math.ceil(39*n/40);assert z['median']==r.encode(m) and z['central95']==r.encode([vals[lo-1],vals[hi-1]]) and z['ranks']==[lo,hi]
   checks+=1
# Check Holm order independently from exact fractions.
ordered=sorted(r.ARMS[1:],key=lambda a:(Fraction(*tails[a]),a));last=Fraction(0)
for i,a in enumerate(ordered):
 last=max(last,min(Fraction(1),(2-i)*Fraction(*tails[a])));assert math.isclose(float(last),summary['directional'][a]['holm_p'],abs_tol=1e-20,rel_tol=1e-14)
identity={fn:(G/'main_scores.jsonl' if fn=='scores.jsonl' else G/'main_delivery'/fn.removeprefix('delivery/')).read_bytes()==(G/'clean_main'/fn).read_bytes() for fn in ('scores.jsonl','delivery/SUMMARY.json','delivery/CASES.csv','delivery/REPORT.md')}
result={'status':'PASS' if not bad and not bs and not errors and all(identity.values()) else 'DISCREPANCY','score_discrepancies':bad,'score_schema':schema,'summary_discrepancies':bs,'summary_schema':ss,'case_discrepancies':errors,'clean_identity':identity,'independent_checks':checks,'sign_fractions':tails,'holm_order':ordered,'missing_and_infinite':missing,'delivery_correction':'First receipt writer could not serialize a CSV infinity mismatch: it converted +inf to a float while closed JSON uses the +inf string. This audit normalizes CSV +inf correctly; no measurement or sealed code changed.'}
r.dump(P/'AUDIT.json',result)
with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'independent audit checkpoint','utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'elapsed':time.time()-1793306904})+'\n')
assert result['status']=='PASS'
