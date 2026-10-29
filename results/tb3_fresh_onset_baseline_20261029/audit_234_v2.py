import json,math,hashlib,collections,itertools,statistics
from fractions import Fraction
from pathlib import Path
from scipy.stats import beta
import pipeline_234_v2 as P
O=P.O;G=P.G;C=P.C
P.clock('independent table audit before')
rows=P.rows(G/'main_v2_scores.jsonl');q=P.rows(G/'main_v2_packets.jsonl');z=json.loads((O/'RESULT_V2.json').read_text());assert len(rows)==len(q)==512

def uninf(x):return math.inf if x=='+Infinity' else -math.inf if x=='-Infinity' else x
def check_dist(x,target,ref=None):
 a=sorted(t for t in x if t is not None);n=len(a);target={k:uninf(v) if not isinstance(v,list) else [uninf(y) for y in v] for k,v in target.items()}
 assert target['n']==n and target['missing']==len(x)-n and target['infinity']==sum(math.isinf(t) for t in a)
 if n:
  assert target['median']==statistics.median(a)
  lo=(n+39)//40;hi=(39*n+39)//40;assert target['ranks']==[lo,hi] and target['interval']==[a[lo-1],a[hi-1]]
  if ref is not None:assert target['contains']==(a[lo-1]<=ref<=a[hi-1]) and target['le']==sum(t<=ref for t in a) and target['ge']==sum(t>=ref for t in a)
for arm,label in [('TB3','tb3'),('T0','t0')]:
 for lang in ['pooled','en','fi']:
  a=[r for r in rows if r['id']==arm and (lang=='pooled' or r['language']==lang)];v=z[label][lang];n=len(a);assert n==v['n']
  for row in a:
   b=Fraction(*row['b_fraction']);c=Fraction(*row['C6_fraction']);s=row['S2'];early=sum(row['lag_counts'][:8]);corner=b>=Fraction('110.904') and s<=66;triple=corner and c>=Fraction('32.5091324');onset=triple and s>0 and 1000*early<=227*s
   assert (corner,triple,onset)==(row['corner'],row['triple'],row['onset'])
  for k in ['corner','triple','onset']:
   count=sum(r[k] for r in a);ci=v['binomial'][k];assert ci['count']==count and ci['n']==n and ci['proportion']==count/n
   limits=[0 if not count else beta.ppf(.025,count,n-count+1),1 if count==n else beta.ppf(.975,count+1,n-count)];assert ci['clopper_pearson_95']==limits
  for k,ref in C.SCALARS.items():check_dist([r[k] for r in a],v['scalars'][k],ref)
  check_dist([r['S2'] for r in a],v['S2'],66);check_dist([r['E8'] for r in a],v['E8'],.227);check_dist([r['E8'] for r in a],v['E8_historical'],15/66);check_dist([r['C6'] for r in a],v['C6'])
  for i,k in enumerate(C.MARGINAL_NAMES):check_dist([r['marginals'][i] for r in a],v['marginals'][k],C.PUBLISHED[i])
  for k in C.FLOORS:
   n_hit=sum(r['hits'][k] is True for r in a);r=v['structure'][k];assert (r['hits'],r['required'],r['pass'],r['rate'])==(n_hit,(n+9)//10,n_hit>=(n+9)//10,n_hit/n)
  joint=all(v['scalars'][k]['contains'] for k in C.SCALARS) and v['S2']['contains'] and all(t['pass'] for t in v['structure'].values()) and not any(r['doubles'] for r in a)
  assert v['v3']==bool(joint and v['E8_historical']['contains']);assert v['v5']==bool(joint and v['E8']['contains'] and all(t['contains'] for t in v['marginals'].values()))
base=[r for r in rows if r['id']=='T0'];edited=[r for r in rows if r['id']=='TB3'];assert len(base)==len(edited)==256
for k in ['b','C6','S2','E8']:check_dist([b[k]-a[k] if a[k] is not None and b[k] is not None else None for a,b in zip(base,edited)],z['paired_changes'][k])
assert z['books']==dict(collections.Counter(str(x['book']['id']) for x in edited))
assert z['rejected_plans']==sum(x['rejections']['opening_tree'] for x in q if x['id']=='TB3');assert sum(x['rejections']['doubles'] for x in q if x['id']=='TB3')==0
assert z['S2_zero']==sum(x['S2']==0 for x in edited)
for name in ['replay','pilot','pilot_v2','main_v2','seed_replay_v2']:
 io=json.loads((G/(name+'_packets.jsonl.IO.json')).read_text());allowed={x['path'] for x in json.loads((O/'INPUT_CLOSURE.json').read_text())['files']}
 assert all(x in allowed or '/tb3_fresh_onset_baseline_20261029/generated/' in x for x in io['files'])
alljobs=json.loads((O/'PROTOCOL_V2.json').read_text());jobs=alljobs['pilot_jobs'][::2]+alljobs['main_jobs'][::2];assert len(jobs)==288
assert len({x['trial'] for x in jobs})==len({x['source_trial'] for x in jobs})==len({x['key_trial'] for x in jobs})==288
old=[]
for stage in ['pilot','screen','confirm']:
 old += json.loads((Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated')/(stage+'_jobs.json')).read_text())
oldtrials={x['trial'] for x in old};assert not oldtrials & {x['trial'] for x in jobs};assert not oldtrials & {x['source_trial'] for x in jobs};assert not oldtrials & {x['key_trial'] for x in jobs}
def seed(tags):return int.from_bytes(hashlib.sha256(json.dumps(tags,separators=(',',':')).encode()).digest()[:4],'little')
edit=[seed([234000000,'source','TB3',x['trial']]) for x in jobs];keys=[seed([109000000,'key',16,3,x['key_trial']]) for x in jobs];oldkeys={seed([109000000,'key',16,3,t]) for t in oldtrials}
seed_audit=dict(groups=288,distinct_source_trials=288,distinct_key_trials=288,edit_32bit_collisions=len(edit)-len(set(edit)),key_32bit_collisions=len(keys)-len(set(keys)),key_32bit_overlap_with_121=len(set(keys)&oldkeys),key_and_source_trial_overlap_with_121=0)
mathrefs={}
for name,ref,field in [('b',Fraction(8096,73),'b_fraction'),('flatness',Fraction(159644,1027),'flat_fraction')]:
 x=sorted(Fraction(*r[field]) for r in edited);lo=(len(x)+39)//40;hi=(39*len(x)+39)//40
 mathrefs[name]=dict(reference=str(ref),interval=[str(x[lo-1]),str(x[hi-1])],le=sum(t<=ref for t in x),equal=sum(t==ref for t in x),ge=sum(t>=ref for t in x),contains=x[lo-1]<=ref<=x[hi-1])
P.dump(O/'INDEPENDENT_TABLE_AUDIT_V2.json',dict(status='PASS',six_complete_cohorts=True,exact_flags=True,binomial_intervals=True,all_components_and_paired_deltas=True,seed_audit=seed_audit,mathematical_reference_summaries=mathrefs,read_closure='PASS'))
P.clock('independent table audit checkpoint')
