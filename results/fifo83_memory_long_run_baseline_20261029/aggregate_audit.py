#!/usr/bin/env python3
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[v]='1'
import pathlib,json,collections,time,hashlib
from scipy.stats import beta
p=pathlib.Path(__file__).resolve().parent; data=collections.defaultdict(list)
with (p/'generated/main.jsonl').open() as f:
 for line in f:
  r=json.loads(line);data[f"{r['L']}/{r['k']}/{r['reg']}/{r['type']}"].append(r)
expected=json.loads((p/'TABLES.json').read_text()); discrepancies=[]; rebuilt={}
for key,rs in data.items():
 groups=len(rs); prefix=collections.Counter(); hist=collections.Counter(); lm=collections.Counter(); n4=collections.Counter();n8=collections.Counter();rf=collections.Counter();e8=collections.Counter(); num=[0]*64;den=[0]*64; eligible=event=fork=0
 for r in rs:
  a,b=r['a'],r['b']; fork+=int(a[r['L']]!=b[r['L']]);d=next((i for i in range(len(a)) if a[i]!=b[i]),None);prefix[str(d if d is not None else 'no mismatch')]+=1
  if d is None or d==0:continue
  eligible+=1; bits=[a[i]==b[i] for i in range(d+1,min(d+65,len(a)))]; lengths=[]; count=0
  for i,bit in enumerate(bits):
   den[i]+=1;num[i]+=int(bit)
   if bit:count+=1
   elif count:lengths.append(count);count=0
  if count:lengths.append(count)
  hist.update(lengths);lm[str(max(lengths,default=0))]+=1;n4[str(sum(x>=4 for x in lengths))]+=1;n8[str(sum(x>=8 for x in lengths))]+=1;event+=int(any(x>=13 for x in lengths))
  total=sum(lengths);rf[str(sum(x for x in lengths if x>=2)/total if total else None)]+=1
  if len(bits)>=8:e8[str(sum(bits[:8])/8)]+=1
 z={'groups':groups,'fork_mismatch':fork,'fork_collision':groups-fork,'eligible':eligible,'ineligible':groups-eligible,'shared_prefix_distribution':dict(prefix),'Lmax_distribution':dict(lm),'N4_distribution':dict(n4),'N8_distribution':dict(n8),'maximal_run_histogram':{str(k):v for k,v in hist.items()},'RF_group_distribution':dict(rf),'RF_pooled_numerator':sum(k*v for k,v in hist.items() if k>=2),'RF_pooled_denominator':sum(k*v for k,v in hist.items()),'any13':event,'any13_ci95':[0 if event==0 else float(beta.ppf(.025,event,groups-event+1)),1 if event==groups else float(beta.ppf(.975,event+1,groups-event))],'lag_equal':num,'lag_opportunities':den,'E8_group_distribution':dict(e8),'E8_undefined':groups-sum(e8.values())}
 rebuilt[key]=z
 if z!=expected[key]:discrepancies.append(key)
assert len(rebuilt)==120 and set(rebuilt)==set(expected) and not discrepancies
(p/'AGGREGATE_AUDIT.json').write_text(json.dumps({'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'cells':len(rebuilt),'all_fields':'PASS','discrepancies':discrepancies},indent=2,sort_keys=True)+'\n')
