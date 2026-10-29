# Supplemental post-seal historical comparison; never changes sealed census output.
import json,hashlib,sys,collections
from pathlib import Path
from fractions import Fraction
D=Path('results/exact_rational_census_independent_20261029/generated/main')
BASE=Path('/Users/vycdev/code/NoitaEyePuzzle-lane11')
m=json.load(open(BASE/'results/exact_rational_scalar_census_20261029/GENERATED_MANIFEST.json'))
def hist(name):
 x=next(x for x in m['files'] if Path(x['path']).name==name);p=BASE/x['path'];b=p.read_bytes();assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256'];return b
own={r['uid']:r for r in map(json.loads,open(D/'ROWS.jsonl'))}; tabs=json.load(open(D/'TABLES.json')); old=[json.loads(x) for x in hist('ROWS.jsonl').splitlines()]; ht=json.loads(hist('TABLES.json'));dist=json.loads(hist('DISTRIBUTIONS.json')); mismatches=[]
for x in old:
 y=own.get(x['uid'])
 if y is None: mismatches.append([x['uid'],'missing']);continue
 for field in ('flatness','b','C6','S2','opportunities'):
  if y[field]!=x['scalars'][field]:mismatches.append([x['uid'],field,y[field],x['scalars'][field]])
 for field in ('language','book','key_hash','source_hash'):
  if y[field]!=x[field]:mismatches.append([x['uid'],field,y[field],x[field]])
assert len(old)==len(own)==3200 and len({x['uid'] for x in old})==3200
for cohort,v in ht.items():
 for mode,fields in v.items():
  for field,h in fields.items():
   a=tabs[cohort]['ranks'][mode][field]
   for key in ('n','lower','equal','upper','reference','endpoints'):
    if h[key]!=a[key]:mismatches.append([cohort,mode,field,key,a[key],h[key]])
   for side in ('lower','upper'):
    if h[side+'_add_one']!=[a[side+'_numerator'],a['denominator']]:mismatches.append([cohort,mode,field,side+'_add_one'])
   if h['order_ranks']!=[(a['n']+39)//40,(39*a['n']+39)//40]:mismatches.append([cohort,mode,field,'order_ranks'])
 for field,values in dist[cohort].items():
  vals=[[x,1] if isinstance(x,int) else x for x in values]
  if vals!=tabs[cohort]['ranks']['mathematical'][field]['sorted']:mismatches.append([cohort,field,'distribution'])
# Per-packet float replay and original corner/triple predicates.
refs={'flatness':155.4469328140214,'b':110.9041095890411,'C6':32.5091324,'S2':66}
relations={}; corner_diff=[]; maxerr={}; witness=[]
for label,p in [('172','/Users/vycdev/code/NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated/RESCORED.jsonl'),('201','/Users/vycdev/code/NoitaEyePuzzle-lane15/results/canonical_census_fold_redteam_20261029/generated/ROWS.jsonl')]:
 relations[label]=[];maxerr[label]=0; seen=set()
 for z in map(json.loads,open(p)):
  id=z['uid'];seen.add(id);o=own[id];v=z.get('score',z)
  for field,ref in refs.items():
   fr=Fraction(*o[field]);r=Fraction(159644,1027) if field=='flatness' else Fraction(8096,73) if field=='b' else Fraction('32.5091324') if field=='C6' else Fraction(66)
   hv=v[field];maxerr[label]=max(maxerr[label],abs(float(fr)-hv));a=(fr>r)-(fr<r);b=(hv>ref)-(hv<ref)
   if a!=b:relations[label].append({'uid':id,'field':field,'exact_relation':a,'float_relation':b,'fraction':o[field]})
  if label=='172':
   corner=Fraction(*o['b'])>=Fraction('110.904') and Fraction(*o['S2'])<=66
   triple=corner and Fraction(*o['C6'])>=Fraction('32.5091324')
   if corner!=z['corner'] or triple!=z['triple']:corner_diff.append(id)
 assert len(seen)==3200
res={'227_rows':len(old),'227_cohorts':len(ht),'227_mismatches':mismatches,'float_relation_changes':relations,'float_max_errors':maxerr,'172_corner_triple_differences':corner_diff,'comparison_code_timing':'supplement written after output seal; no census code or outputs changed'}
Path('results/exact_rational_census_independent_20261029/HISTORICAL_COMPARISON.json').write_text(json.dumps(res,indent=2)+'\n')
print('227 mismatches',len(mismatches),'relations', {k:len(v) for k,v in relations.items()},'corner diffs',len(corner_diff),'maxerror',maxerr)
