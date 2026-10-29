import hashlib,json,itertools
from fractions import Fraction
from pathlib import Path
P=Path(__file__).resolve().parent;rows=json.loads((P/'generated/closed_sufficient.json').read_text());check=0
for row in rows:
 for k,h in row['histograms'].items():
  for field,stat in [('characters','flat'),('transitions','transition_flat')]:
   c=h[field];B=len(c);N=sum(c);v=str(Fraction(sum((B*x-N)**2 for x in c),B*N)) if N else None
   assert row['stats'][k][stat]==v;check+=1
 per=list(row['per_b'].values());n=sum(map(sum,per));q=sum((Fraction(166,n)*(Fraction(x)-Fraction(sum(a),83))*(Fraction(y)-Fraction(sum(b),83)) for a,b in itertools.combinations(per,2) for x,y in zip(a,b)),Fraction()) if n else None
 assert row['C6']==str(q);check+=1
 hits=[0]*64;opp=[0]*64;runs=[]
 for i,j,d,vector in row['lag']['pairs']:
  for k,x in enumerate(vector):
   if x is not None:opp[k]+=1;hits[k]+=x
  for val,group in itertools.groupby(vector):
   count=len(list(group))
   if val==1:runs.append(count)
 C=[sum(hits[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]];O=[sum(opp[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
 assert C==row['lag']['counts'] and O==row['lag']['opportunities'];assert row['lag']['RF']==[sum(x for x in runs if x>=2),sum(runs)];check+=3
(P/'REGENERATION.json').write_text(json.dumps({'status':'PASS','exact_checks':check,'source':'closed_sufficient.json; no public-input read'},indent=2)+'\n')
(P/'MASKS.json').write_text(json.dumps([{'selector':x['removed'] or 'full','cuts':x['cuts'],'primary':x['masks']['bc'],'subset':x['masks']['subset_bc']} for x in rows],separators=(',',':'))+'\n')
(P/'PASSAGES.json').write_text(json.dumps([{'selector':x['removed'] or 'full','induced':x['induced'],'detector':x['passages']} for x in rows],separators=(',',':'))+'\n')
print('regeneration PASS',check)
