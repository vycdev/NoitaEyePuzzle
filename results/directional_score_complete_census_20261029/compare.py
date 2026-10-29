import json,hashlib,bisect,datetime,collections,math
from pipeline import load
from pathlib import Path
P=Path(__file__).resolve().parent;B=Path('/Users/vycdev/code/NoitaEyePuzzle-lane13/results/continuous_directional_score_capability_20261029')
seal=json.loads((P/'SEAL.json').read_text())
for f in seal['files']:
 b=(P/f['path']).read_bytes();assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256']
o=json.loads((P/'generated/run1/census.json').read_text());r=json.loads((P/'generated/run2/census.json').read_text());sp=json.loads((B/'SPLITS.json').read_text());hist=json.loads((B/'PILOT.json').read_text());post=json.loads((B/'POSTHOC_VERIFICATION.json').read_text());reh=json.loads((B/'CONTINUATION_REHEARSAL.json').read_text());manifest=json.loads((B/'GENERATED_MANIFEST.json').read_text()); item=next(x for x in manifest['files'] if x['path'].endswith('/generated/scored.jsonl'));p=B/'generated/scored.jsonl';data=p.read_bytes();assert len(data)==item['bytes'] and hashlib.sha256(data).hexdigest()==item['sha256']
ref=collections.defaultdict(list)
for line in data.splitlines():
 x=json.loads(line);ref[x['kind']].append(x)
errs=[];maxerr=0.;compared=0
for arm,kind in [('tb3','pilot_TB3'),('shift','pilot_shift'),('q4','pilot_Q4'),('o3','pilot_O3')]:
 rows=o['arms'][arm]; h=ref[kind]
 if len(rows)!=len(h):errs.append(f'{arm} length')
 for x,y in zip(rows,h):
  compared+=1;maxerr=max(maxerr,abs(x['score']-y['score']))
  for k,v in [('uid',x['id']),('values',x['raw']),('numerator',x['num']),('denominator',x['den'])]:
   if y.get(k)!=v:errs.append(f'{arm}:{x["id"]}:{k}')
  if abs(x['score']-y['score'])>1e-12 or (y['numerator']/y['denominator']<=.01)!=x['detected']:errs.append(f'{arm}:{x["id"]}:score/decision')
cal=ref['calibration'];assert len(cal)==256
_,_,cal_raw,_=load()
for i,(uid,s,y) in enumerate(zip(o['calibration_ids'],o['calibration'],cal)):
 maxerr=max(maxerr,abs(s-y['score']))
 if uid!=y['uid'] or cal_raw[i]!=y['values'] or abs(s-y['score'])>1e-12 or abs(s-y['independent_score'])>1e-12:errs.append(f'calibration:{i}')
for k,v in [('TB3','tb3'),('shift','shift'),('Q4','q4'),('O3','o3')]:
 if hist['counts'][k]!=o['summary']['arms'][v]['pooled']['detected']:errs.append(f'{k} count')
for k,v in [('independent_arithmetic_floor','arithmetic_floor'),('independent_attainable_floor','endpoint_floor')]:
 if reh[k]!=o['summary'][v]:errs.append(k)
if hist['sd']!=o['training']['sample_sd']:errs.append('sd')
# Independently check inclusive sorted ranks, tie multiplicity, summaries, floors and strata.
cs=sorted(o['calibration']);summary=o['summary'];validation=[]
for a,rows in o['arms'].items():
 for x in rows:
  n=1+len(cs)-bisect.bisect_left(cs,x['score']);ties=bisect.bisect_right(cs,x['score'])-bisect.bisect_left(cs,x['score'])
  if (n,x['ties'],n/257<=.01)!=(x['num'],ties,x['detected']):validation.append(a+':rank')
 for lang in ('pooled','en','fi'):
  q=[x for x in rows if lang=='pooled' or x['language']==lang];s=summary['arms'][a][lang]
  if (len(q),sum(x['detected'] for x in q),sum(x['score'] is None for x in q))!=(s['n'],s['detected'],s['missing']):validation.append(a+':'+lang)
if summary['endpoint_numerator']!=1+len(cs)-bisect.bisect_left(cs,summary['endpoint_score']):validation.append('endpoint')
if summary['arithmetic_floor']!=1/257 or summary['endpoint_floor']!=summary['endpoint_numerator']/257:validation.append('floors')
counts={k:v['pooled']['detected'] for k,v in summary['arms'].items()};g={'arithmetic_floor':1/257<.01,'endpoint_floor':summary['endpoint_floor']<.01,'tb3':counts['tb3']==0,'shift':counts['shift']>=52,'q4':counts['q4']>=52}
if g!=summary['gates'] or summary['status']!=('PASS' if all(g.values()) else 'CAPABILITY_STOP'):validation.append('gate')
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pilot_rows_compared':compared,'calibration_rows_compared':len(cal),'max_score_error':maxerr,'historical_discrepancies':errs,'sorted_rank_and_summary_errors':validation,'reproduction_scientific_equal':o==r,'historical_unverifiable':['per-row explicit decision, language and tie multiplicity absent; decisions derived from numerator and denominator','historical fitted tables not named by manifest; unavailable for direct table comparison','arithmetic and endpoint floors compared to continuation rehearsal, not directly present in PILOT'],'historical_pilot_sha256':hashlib.sha256((B/'PILOT.json').read_bytes()).hexdigest(),'historical_scored_sha256':item['sha256'],'posthoc_numerator_discrepancies':post['numerator_discrepancies']}
(P/'COMPARISON.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
