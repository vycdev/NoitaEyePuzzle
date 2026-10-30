import json,pathlib,collections,functools,math
P=pathlib.Path(__file__).resolve().parent;F=P.parent/'cross_body_repeat_fixtures_menu_rehearsal_20261030/generated/final';names=['cross16','cross24','cross32','cross40','cross48','cross_two_pairs','within_only','identity','551_32','551_36','551_40','551_44','551_48','551_52','551_identity'];cut=[25,25,25,6,10,6,21,21,21];fails=[]
@functools.lru_cache(None)
def ways(group,prior):
 if not group and not prior:return 1
 total=0
 for count,multiplicity in collections.Counter(group).items():
  remain=list(group);remain.remove(count)
  if prior:remain.append(prior)
  total+=multiplicity*ways(tuple(sorted(remain)),count-1)
 return total
for name in names:
 x=json.load(open(F/(name+'.json')));p=x['positive'];b=x['baseline']
 for i,(a,z) in enumerate(zip(p,b)):
  if a[:cut[i]]!=z[:cut[i]] or sorted(a[cut[i]:])!=sorted(z[cut[i]:]) or any(v==w for v,w in zip(a,a[1:])) or any(v==w for v,w in zip(z,z[1:])):fails.append([name,i,'tail'])
  c=collections.Counter(a[cut[i]:]);prev=c.pop(a[cut[i]-1],0);num=ways(tuple(sorted(c.values())),prev);den=math.factorial(sum(c.values())+prev)
  for k in list(c.values())+[prev]:den//=math.factorial(k)
  expected=x['probabilities'][i]
  if str(num)!=expected['numerator'] or str(den)!=expected['denominator'] or 1000*num<den:fails.append([name,i,'probability'])
 if x['kind']=='positive':
  v=x['proof'];bound=v['witness_score']-v['ratio']*v['same8_exact']-v['baseline_contrast_exact']
  if bound<=0 or v['measured_rise']<bound-1e-9:fails.append([name,'proof'])
result={'expected':'all 135 shuffle-count exact numerators and denominators agree and probability >= 1/1000; protected prefix and histograms equal; all tails have no doubles; six witness bounds positive and met','cases':len(names),'tail_checks':len(names)*9,'failures':fails,'status':'PASS' if not fails else 'FAILED_CONTROL'}
(P/'generated/fixture_audit.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result))
