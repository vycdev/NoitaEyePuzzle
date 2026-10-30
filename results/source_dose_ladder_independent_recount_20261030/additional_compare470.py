#!/Users/vycdev/eyeloop/venv/bin/python
"""Post-seal comparisons, shared floor flags, independent no-double and measurement controls."""
import hashlib,json,pathlib,statistics
from scipy.stats import beta,binomtest
import recount as R
p=R.P;g=R.G
assert (R.O/'NUMERICAL_SEAL.json').exists()
rows=[json.loads(x) for x in (g/'original'/'projection.jsonl').open()];data=R.tally(rows)
lookup={(r['stage'],r['id'],r['trial']):r for r in data};source={(r['stage'],r['id'],r['trial']):r for r in rows};comp=0

def equal(a,b):
 global comp
 comp+=1
 if isinstance(a,(int,float)) and not isinstance(a,bool) and isinstance(b,(int,float)) and not isinstance(b,bool):assert abs(a-b)<1e-9,(a,b)
 elif isinstance(a,list):
  assert len(a)==len(b)
  for x,y in zip(a,b):equal(x,y)
 elif isinstance(a,dict):
  assert set(a)==set(b),(set(a)^set(b))
  for k in a:equal(a[k],b[k])
 else:assert a==b,(a,b)

no_double=0;floors=0;corners=0
for st in R.STAGES:
 by={}
 for line in (p/'generated'/st/'scores.jsonl').open():
  s=json.loads(line);key=(st,s['id'],s['trial']);r=lookup[key];S=source[key]['S']
  doubles=sum(a==b for msg in S for a,b in zip(msg,msg[1:]));equal(doubles,s['doubles']);no_double+=1
  by.setdefault(s['id'],[]).append(r)
 table=json.loads((p/'generated'/st/'tables.json').read_text())
 for arm,group in by.items():
  c=table['cells'][arm];n=len(group);j=sum(x['joint'] is True for x in group)
  ci=[0 if j==0 else float(beta.ppf(.025,j,n-j+1)),1 if j==n else float(beta.ppf(.975,j+1,n-j))];equal(ci,c['joint95_CP'])
  keys=group[0]['hits']
  for k in keys:
   equal(sum(x['hits'][k] is True for x in group),c['floors'][k]);equal(sum(x['hits'][k] is None for x in group),c['unknowns'][k]);floors+=1
  corner=sum(x['E8'] is not None and x['E8']<=.227 and 55<=x['S2']<=80 and x['joint'] is True for x in group)
  equal(corner,c['corner']);corners+=1

numerical=json.loads((g/'numerical.json').read_text());final=json.loads((p/'PILOT_FINALIZED.json').read_text());matched=list(numerical['chosen']);tests={}
for a in matched:
 vals=[r['E8'] for r in data if r['stage']=='pilot' and r['id']==a]
 n=sum(v!=.227 for v in vals)
 for direction in ('above','below'):
  k=sum((v>.227 if direction=='above' else v<.227) for v in vals)
  tests[a+':'+direction]=float(binomtest(k,n,.5,alternative='greater').pvalue) if n else 1.
order=sorted(tests,key=lambda k:(tests[k],k));last=0;holm={}
for i,k in enumerate(order):last=max(last,min(1.,tests[k]*(len(order)-i)));holm[k]={'raw_p':tests[k],'holm_p':last}
equal(holm,final['holm_E8_tests'])
cells=final['cells'];best=min(matched,key=lambda a:(-cells[a]['corner'],cells[a]['E8']['median'],abs(cells[a]['S2']['median']-67),a));equal(best,final['best'])
initial=json.loads((p/'PILOT.json').read_text());verdict=json.loads((p/'VERDICT.json').read_text())
equal(initial['verdict'],'PILOT_PASS');equal(final['verdict'],'FAILED_CONTROL');equal(verdict['verdict'],'FAILED_CONTROL');equal(verdict['main_groups'],0)
manifest={x['path']:x for x in json.loads((p/'GENERATED_MANIFEST.json').read_text())['files']};f=p/'generated/measurement_plant/scores.jsonl';raw=f.read_bytes();item=manifest[str(f.relative_to(p))];equal(len(raw),item['bytes']);equal(hashlib.sha256(raw).hexdigest(),item['sha256'])
trial_order=[]
for r in rows:
 if r['stage']=='pilot' and r['id']=='NAT' and r['trial'] not in trial_order:trial_order.append(r['trial'])
measurement=0
for line in raw.splitlines():
 s=json.loads(line);j=trial_order.index(s['trial']);a=s['id'].removesuffix('_NULL');assert a in ('NAT','PLANT')
 e=(.4 if a=='NAT' else .3)+j/100;early=round(e*100);v=[0]*64
 for i in range(early):v[i%8]+=1
 for i in range(100-early):v[8+i%24]+=1
 equal(v,s['lag_counts']);equal(s['S2'],100);equal(s['E8'],early/100);measurement+=1
assert measurement==32
R.write(R.O/'ADDITIONAL_COMPARISON.json',{'status':'PASS','scalar_comparisons':comp,'independent_no_double_records':no_double,'shared_floor_cells':floors,'corner_cells':corners,'pilot_holm_tests':len(holm),'best':best,'measurement_records':measurement,'initial':'PILOT_PASS','final':'FAILED_CONTROL','main_groups':0,'scope':'No-double counted from S. Joint and floor flags are shared, not graph certification. Physical encryption/source/null construction remain unverified.'})
print('PASS',comp,'comparisons',no_double,'no-double records',measurement,'serialized measurement records')
