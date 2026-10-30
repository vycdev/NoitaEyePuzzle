import itertools as it,json
from fractions import Fraction as Q
from pathlib import Path
C=Q(7836693,500000000);n=4;region={0,1};pairs=list(it.combinations(range(n),2));weights={}
for x,y in pairs:
 weights[x,y]=C/n*(Q(1,2)+Q(1,2)) if (x in region)!=(y in region) else (1-C)*Q(2,n)
groups={};raw=Q(0)
for x,y in it.product(pairs,repeat=2):
 action=list(range(n))
 for i,j in (x,y):action[i],action[j]=action[j],action[i]
 w=weights[x]*weights[y];groups.setdefault(tuple(action),[]).append(w);raw+=w
aggregated=sum((sum(v,Q()) for v in groups.values()),Q())
wrong=sum((len(v)*sum(v,Q()) for v in groups.values()),Q())
assert raw==aggregated==1 and wrong!=raw and max(map(len,groups.values()))>1
result={'literal_recipe_count':len(pairs)**2,'distinct_effective_actions':len(groups),'largest_fibre':max(map(len,groups.values())),'literal_mass':str(raw),'aggregated_mass':str(aggregated),'erroneous_double_count_mass':str(wrong),'equal':True,'explanation':'Recipes partition by effective action; all members share legality for fixed S and readers. Sum their probabilities once before applying the action-level legal normalizer.'}
Path(__file__).with_name('AGGREGATION.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result))
