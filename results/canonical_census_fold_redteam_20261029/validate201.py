import json,math,hashlib,collections,datetime
from pathlib import Path
from verifier201 import mismatch
from aggregate201 import REF,MREF,STRUCT
from export201 import export
R=Path(__file__).parent;G=R/'generated';P=Path('/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029')
def unclean(x):
 if x=='+Infinity':return math.inf
 if x=='-Infinity':return -math.inf
 if isinstance(x,list):return [unclean(v) for v in x]
 if isinstance(x,dict):return {k:unclean(v) for k,v in x.items()}
 return x
def summary(values,ref):
 vals=sorted(x for x in values if x is not None);n=len(vals);lo=math.ceil(.025*n);hi=math.ceil(.975*n);le=sum(x<=ref for x in vals);ge=sum(x>=ref for x in vals)
 return dict(n=n,missing=len(values)-n,infinite=sum(math.isinf(x) for x in vals),order_ranks=[lo,hi] if n else [None,None],central95=[vals[lo-1],vals[hi-1]] if n else [None,None],contains=bool(n and vals[lo-1]<=ref<=vals[hi-1]),le=le,ge=ge,lower_add_one=[1+le,n+1],upper_add_one=[1+ge,n+1],published=ref)
def run():
 errors=[];missing=[];checked=collections.Counter()
 def compare(a,b,label):
  errs=mismatch(a,b,label);errors.extend(errs[:10]);checked[label.split('/')[0]]+=1
 # Access starts only after census seal exists and its hashes verify.
 for line in (R/'CENSUS_SEAL.sha256').read_text().splitlines():
  expected,path=line.split('  ',1);actual=hashlib.sha256(Path(path).read_bytes()).hexdigest()
  if actual!=expected:raise RuntimeError('census seal mismatch '+path)
 names=['CENSUS.json','COHORTS.json','VALIDATION.json','PREPARATION.json','CAPABILITY.json','GENERATED_MANIFEST.json']
 objs={}
 for name in names:
  path=P/name
  if not path.exists():missing.append(str(path));continue
  objs[name]=unclean(json.loads(path.read_text()))
 if missing:return export(R,{'VALIDATION_201.json':{'missing':missing,'errors':errors}},missing,errors)
 manifest=objs['GENERATED_MANIFEST.json']; gen=P/'generated/RESCORED.jsonl'
 # The source manifest must name and authenticate the reference file.
 def walk(o):
  if isinstance(o,dict):
   yield o
   for v in o.values():yield from walk(v)
  elif isinstance(o,list):
   for v in o:yield from walk(v)
 candidates=[x for x in walk(manifest) if any(isinstance(v,str) and v.endswith('RESCORED.jsonl') for v in x.values())]
 if not candidates or not gen.exists():missing.append('manifest-named '+str(gen))
 else:
  sha=hashlib.sha256(gen.read_bytes()).hexdigest();pins=[v for x in candidates for k,v in x.items() if 'sha' in k.lower() and isinstance(v,str)]
  if sha not in pins:errors.append('step172 generated RESCORED hash mismatch or manifest schema')
 ours={x['uid']:unclean(x) for x in map(json.loads,(G/'ROWS.jsonl').open())}; groups=collections.defaultdict(list)
 for x in ours.values():groups[x['cohort']].append(x['score'])
 if not missing:
  theirs={x['uid']:unclean(x) for x in map(json.loads,gen.open())}
  compare(set(ours),set(theirs),'row_identifiers')
  for uid in ours.keys()&theirs.keys():
   a=ours[uid];b=theirs[uid];v=a['score'];common=set(v)&set(b)
   for field in common:compare(v[field],b[field],'row/'+field)
   compare(a['language'],b['language'],'identity/language');compare(a['trial'],b['trial'],'identity/trial');compare(a['book']['id'],b['book'],'identity/book')
   corner=v['b']>=110.904 and v['S2']<=66;triple=corner and v['C6']>=32.5091324;defined=v['E8'] is not None;onset=triple and defined and v['E8']<=.227;old=corner and defined and v['E8']<=15/66;exact=triple and defined and v['E8']<=15/66;shape=v['S2']>0 and v['D66']<=7.814727903251179
   derived={'corner':corner,'triple':triple,'onset':onset,'onset_134':old,'onset_exact':exact,'shape_inside':shape,'onset_shape':onset and shape,'counts':v['bins'],'bin_opportunities':[sum(v['opportunities'][a:b]) for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))]}
   for field,value in derived.items():
    if field in b:compare(value,b[field],'derived/'+field)
  if len(theirs)!=3200 or len(ours)!=3200:errors.append('row count mismatch')
 tables={x['cohort']:x for x in objs['COHORTS.json']}; local=unclean(json.loads((G/'full/cohorts.json').read_text()));compare(set(tables),set(local),'cohort_identifiers')
 for name in tables.keys()&local.keys():
  t=tables[name];o=local[name];rs=groups[name]
  for k,ref in list(REF.items())[:6]:compare(summary([r[k] for r in rs],ref),t['scalars'][k],'cohort_scalar/'+k)
  for label,field,ref in [('S2','S2',66),('E8','E8',.227),('E8_exact','E8',15/66),('D66','D66',.5686394154512553)]:compare(summary([r[field] for r in rs],ref),t[label],'cohort_interval/'+label)
  for i,key in enumerate(['F_early','F_late','log_rate_slope','R_early_over_R_flat']):compare(summary([r['marginals'][i] for r in rs],MREF[i]),t['marginals155'][key],'cohort_marginal/'+key)
  for key in STRUCT:
   x=o['structure'][key];compare({'hits':x['hits'],'unknown':x['unknown'],'required':x['required'],'pass_':x['pass']},t['structure'][key],'cohort_structure/'+key)
  for a,b in [('J','card_v2_S2_joint'),('v3','v3'),('v5','v5_cohort'),('current_primary','current_card_primary'),('zero_doubles','zero_doubles')]:compare(o[a],t[b],'cohort_verdict/'+a)
  for a,b in [('corner','corner'),('triple','triple'),('old_onset','historical_onset'),('current_onset','onset')]:compare(o['counts'][a],t['counts'][b],'cohort_counts/'+a)
  compare(o['counts']['old_onset_shape'],t['historical_v4_raw_onset_shape'],'cohort_counts/old_shape')
  finite=[r['marginals'] for r in rs if all(x is not None and math.isfinite(x) for x in r['marginals'])];n=len(finite);means=[math.fsum(r[i] for r in finite)/n for i in range(4)];matrix=[[math.fsum((r[i]-means[i])*(r[j]-means[j]) for r in finite)/(n-1) for j in range(4)] for i in range(4)]
  compare(dict(n_complete_finite=n,excluded=len(rs)-n,divisor='n-1',mean=means,matrix=matrix),t['covariance_complete_finite'],'cohort_covariance')
 census=objs['CENSUS.json'];compare(len(ours),census['records'],'census/records');compare(len(local),census['cohorts'],'census/cohorts');compare(sum(x['v5'] for x in local.values()),census['v5_cohorts'],'census/v5');compare(sum(x['v3'] for x in local.values()),census['v3_cohorts'],'census/v3')
 info={'status':'INCOMPLETE' if missing else 'DISCREPANCY' if errors else 'PASS','rows':len(ours),'cohorts':len(local),'checks':dict(checked),'errors':errors[:100],'missing':missing,'prior_statuses':{k:objs[k].get('status') for k in ['CENSUS.json','VALIDATION.json','PREPARATION.json','CAPABILITY.json']},'limitation':'Unpublished or absent fields remain unverified; no new population evidence.'}
 return export(R,{'VALIDATION_201.json':info},missing,errors)
if __name__=='__main__':print(json.dumps(run()))
