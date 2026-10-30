"""Independent saved-scan consumer: recompute tables and paired resamples."""
import json,sys,collections,random,pathlib
from scipy.stats import beta
A=('R_6_3','R_6_3_NULL','K0','LF4_TC6','QT_TC6_3','R_4_3','R_8_0')
def hist(values):
 c=collections.Counter(values)
 return {str(k):c[k] for k in sorted(c,key=lambda x:tuple(int(y) for y in str(x).split(',')))}
def compute(rows):
 result={}
 for language in ('all','en','fi'):
  result[language]={}
  for scope in ('all','corner'):
   result[language][scope]={}
   for arm in A:
    population=[r for r in rows if r['id']==arm and (language=='all' or r['language']==language) and (scope=='all' or r['corner'])]
    if not population:continue
    valid=[r for r in population if r['scan'] is not None];n=len(valid);exact=sum(r['scan']['distance']==0 for r in valid)
    nearest=sorted(valid,key=lambda r:(r['scan']['distance'],r['trial']))
    prefixes=[];prior=n
    for j in range(5):
     success=sum(all(k==0 for k in r['scan']['signature'][:j+1]) for r in valid)
     prefixes.append(dict(count=success,unconditional_denominator=n,conditional_denominator=prior));prior=success
    ci=[float(beta.ppf(.025,exact,n-exact+1)) if exact else 0.,float(beta.ppf(.975,exact+1,n-exact)) if exact<n else 1.] if n else None
    result[language][scope][arm]=dict(attempted=len(population),defined=n,undefined=len(population)-n,distance_hist=hist([r['scan']['distance'] for r in valid]),signature_hist=hist([','.join(map(str,r['scan']['signature'])) for r in valid]),segments=[dict(hist=hist([r['scan']['signature'][i] for r in valid]),exact=sum(r['scan']['signature'][i]==0 for r in valid),denominator=n) for i in range(5)],exact=exact,exact_cp95=ci,prefixes=prefixes,nearest=dict(trial=nearest[0]['trial'],**nearest[0]['scan']) if nearest else None)
 by={(r['id'],r['trial']):r for r in rows if r['scan'] is not None}; rng=random.Random(666644);out={}
 for arm in A[1:]:
  groups=collections.defaultdict(list);diffs=[]
  for r in rows:
   if r['id']!=A[0] or r['scan'] is None:continue
   q=by.get((arm,r['trial']))
   if q is not None:
    assert (r['language'],r['book'])==(q['language'],q['book'])
    d=r['scan']['distance']-q['scan']['distance'];groups[(r['language'],r['book'])].append(d);diffs.append(d)
  if not diffs:continue
  sample=[]
  for _ in range(2000):
   total=0
   for values in groups.values():
    for unused in values:total+=values[rng.randrange(len(values))]
   sample.append(total/len(diffs))
  sample.sort();out[arm]={'n_common':len(diffs),'mean_R_minus_arm':sum(diffs)/len(diffs),'bootstrap95':[sample[49],sample[1949]],'strata':{f'{k[0]}:{k[1]}':len(v) for k,v in sorted(groups.items())}}
 return result,out

def markdown(z,c):
 text=['|Language|Scope|Arm|attempted/defined|nearest|exact / defined|segment exact counts|prefix successes (conditional denominator)|','|---|---|---|---:|---:|---:|---|---|']
 for language in z:
  for scope in z[language]:
   for arm,v in z[language][scope].items():
    nearest=v['nearest']['distance'] if v['nearest'] else 'undefined'
    seg='/'.join(str(s['exact']) for s in v['segments']); prefix=', '.join(f"{p['count']}/{p['conditional_denominator']}" for p in v['prefixes'])
    text.append(f"|{language}|{scope}|{arm}|{v['attempted']}/{v['defined']}|{nearest}|{v['exact']}/{v['defined']}|{seg}|{prefix}|")
 text+=['','|Reference R_6_3 minus arm|common blocks|mean distance difference|stratified bootstrap 95%|','|---|---:|---:|---|']
 for a,v in c.items():text.append(f"|{a}|{v['n_common']}|{v['mean_R_minus_arm']:.6f}|{v['bootstrap95']}|")
 return '\n'.join(text)+'\n'

def main(scan,ref,dest):
 rows=[json.loads(x) for x in pathlib.Path(scan).read_text().splitlines()]; z,c=compute(rows);dest=pathlib.Path(dest);dest.mkdir(exist_ok=False)
 for name,value in [('SUMMARY.json',z),('CONTRASTS.json',c)]:
  (dest/name).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n');assert json.loads((pathlib.Path(ref)/name).read_text())==value,name
 (dest/'TABLES.md').write_text(markdown(z,c));assert (dest/'TABLES.md').read_bytes()==(pathlib.Path(ref)/'TABLES.md').read_bytes()
 print('PASS independent consumer',len(rows),flush=True)
if __name__=='__main__':main(*sys.argv[1:])
