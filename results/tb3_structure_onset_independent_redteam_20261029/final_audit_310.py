"""Post-seal audit: direct onset recount and exact historical test receipts."""
import hashlib,json,datetime,math,time
from fractions import Fraction
from pathlib import Path
from math import comb
from collections import Counter
from production_310 import inputs,FIELDS
from rebuild_310 import direct
from inference_310 import ranks
from audit_tails_310 import tail
P=Path(__file__).parent; D=P/'generated'; t=time.monotonic();rows=[json.loads(x) for x in (D/'informed/rows.jsonl').read_text().splitlines()];a=json.loads((D/'informed/aggregate.json').read_text()); old=[json.loads(x) for x in (D/'closed/rows.jsonl').read_text().splitlines()];historical=Path('results/tb3_structure_onset_association_20261029');hist=[json.loads(x) for x in (historical/'generated/census.jsonl').read_text().splitlines()]; res=json.loads((historical/'RESULT_257.json').read_text());agg=json.loads((historical/'generated/aggregate.json').read_text());assert res==agg
qby={q['trial']:q for q in inputs()};byhist={q['trial']:q for q in hist};byold={q['trial']:q for q in old};changes=Counter();trials=[];characters=passages=certificates=0
for r in rows:
 q=qby[r['trial']];b,c=direct(q['S']);count=early=0
 for i in range(9):
  for j in range(i):
   u,v=q['S'][i],q['S'][j];end=min(len(u),len(v));first=next((k for k in range(end) if u[k]!=v[k]),end)
   if first==0 or first==end:continue
   for pos in range(first+1,min(end,first+33)):
    if u[pos]==v[pos]:
     count+=1
     if pos-first<=8:early+=1
 pred=b>=Fraction(110904,1000) and c>=Fraction(325091324,10000000) and 0<count<=66 and 1000*early<=227*count
 assert (b,c,count,early,pred)==(Fraction(r['b']),Fraction(r['C6']),r['S2'],r['early'],r['onset'])
 assert pred==byhist[r['trial']]['onset']
 for f in FIELDS[:6]:assert r['hits'][f]==byhist[r['trial']]['hits'][f]
 previous=byold[r['trial']]
 for k in set(r)|set(previous):
  if r.get(k)!=previous.get(k):changes[k]+=1
 if r['E8_only']!=previous['E8_only']:trials.append(r['trial'])
 characters+=r['nchar'];passages+=len(r['passages']);certificates+=len(r['graph']['closure_certificates'])
assert changes=={'auxiliary':256,'E8_only':1}
assert trials==[234310050]
assert len(rows)==256 and characters==256*1027
results={};tests=res['result']['tests'];nselect={l:sum(r['onset'] for r in rows if r['language']==l) for l in ('en','fi')};den=comb(128,nselect['en'])*comb(128,nselect['fi'])
for field in FIELDS:
 exact=tail(rows,field);assert exact==Fraction(a['tests'][field]['p']);z=tests[field];assert z['denominator']==den and Fraction(z['numerator'],den)==exact
 observed=0;mean=Fraction(0)
 for lang in ('en','fi'):
  group=[r for r in rows if r['language']==lang];k=nselect[lang]
  vals=[int(r['hits'][field]) if field in FIELDS[:6] else Fraction(r[field]) for r in group]
  if field not in FIELDS[:6]:vals=ranks(vals)
  observed+=sum(v for v,r in zip(vals,group) if r['onset']);mean+=Fraction(k*sum(vals),len(group))
 assert z['observed']==observed and Fraction(z['mean'])==mean
 assert Fraction(z['holm_adjusted']['numerator'],z['holm_adjusted']['denominator'])==Fraction(a['tests'][field]['holm']) and z['reject_at_0.01']==a['tests'][field]['reject']
 results[field]={'p':str(exact),'raw_numerator':z['numerator'],'raw_denominator':den,'observed':observed,'expectation':str(mean),'holm':a['tests'][field]['holm']}
comparison=json.loads((D/'comparison_informed.json').read_text());assert not comparison['mismatches'] and not comparison['unmatched_fields'] and not comparison['unknown_closures']
metadata=[]
for p in [historical/'generated/census.jsonl',historical/'generated/aggregate.json',historical/'RESULT_257.json',Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029/generated/main_v2_scores.jsonl')]:
 b=p.read_bytes();metadata.append({'path':str(p),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
manifest=json.loads((historical/'GENERATED_MANIFEST_257.json').read_text());pins={Path(x['path']).name:x for x in manifest['files'] if x['path'].endswith(('/census.jsonl','/aggregate.json'))};assert all(x['sha256']==pins[Path(x['path']).name]['sha256'] for x in metadata[:2]);assert metadata[-1]['sha256']=='12a23155e68b434c5f4d15be8a6ba646d73bb431b479d87b8529d9e7cc64695d'
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS_INFORMED','physical_packets':len(rows),'ciphertext_characters':characters,'passage_witnesses':passages,'closure_certificates':certificates,'triangle_disagreement_packets':sum(r['graph']['triangle_failures']>0 for r in rows),'closure_statuses':dict(Counter(r['graph']['closure_status'] for r in rows)),'primary_onsets_independently_checked':len(rows),'changed_floors':0,'original_to_informed_changed_fields':dict(changes),'e8_changed_trial':trials,'tests':results,'historical_result_equals_aggregate':True,'historical_files':metadata,'elapsed_seconds':time.monotonic()-t}
(P/'VALIDATION_310.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
