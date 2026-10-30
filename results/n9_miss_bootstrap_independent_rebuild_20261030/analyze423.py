#!/usr/bin/env python3
import json,pathlib,sys,math,itertools,statistics,hashlib,datetime
from fractions import Fraction as F
from rebuild423 import load,dump,vectors,bootstrap,dist,classify,wquant
R=pathlib.Path(__file__).parent
G=R/'generated'
meta={r['tag']:r for r in load(R/'PLANT_METADATA.json')}
vs=vectors(8); assert len(vs)==6435 and sum(m for _,m in vs)==8**8
ind={tuple(map(int,ln.split()[:8])):int(ln.split()[8]) for ln in (G/'ordered_counts.txt').read_text().splitlines()}; assert len(ind)==6435 and all(ind[tuple(v)]==m for v,m in vs)
# Full ordered four-draw verification on distinct artificial rational seed contributions.
A=[F(1,7),F(2,9),F(3,11),F(4,13)];B=[F(1,17),F(1,19),F(1,23),F(1,29)];T=[F(2,7),F(3,9),F(4,11),F(5,13)]
def val(v):return sum(v[i]*(A[i]-B[i]) for i in range(4))/sum(v[i]*T[i] for i in range(4))
v4=vectors(4); ordered=sorted(val([r.count(i) for i in range(4)]) for r in itertools.product(range(4),repeat=4)); pairs=[(val(v),m) for v,m in v4]
assert len(ordered)==256
for q in (F(0),F(1,40),F(1,2),F(39,40),F(1)):
 pos=q*255; lo=pos.numerator//pos.denominator; hi=math.ceil(pos); exact=ordered[lo]+(ordered[hi]-ordered[lo])*(pos-lo)
 assert wquant(pairs,q)==exact
 # Independent CDF inversion via cumulative count, distinct from expanded order.
 sortedpairs=sorted(pairs); get=lambda rank:next(x for x in sorted({x for x,_ in sortedpairs}) if sum(m for y,m in sortedpairs if y<=x)>rank)
 assert get(lo)==ordered[lo] and get(hi)==ordered[hi]
results=[]
for tag in (289100001,289100003,289100005,289100007):
 p=load(G/('pool001.json' if tag==289100001 else f'pool{tag}.json')); n=len(p['tokens']); selected=p['selected']; total=F(p['total']); draws=p['draw_total']; info=meta[tag]; compat=[]
 if info['planted_class_discovered']:
  for j in range(n):
   conditional=sum(F(p['conditional'][i][j])*p['draws'][i] for i in range(8))/draws
   posterior=float(F(p['weights'][j])/total) if total else None
   if conditional==F(info['planted_class_discovered_conditional_mass']) and posterior is not None and abs(posterior-info['pooled_planted_class_posterior'])<=1e-12: compat.append(j)
 seed=p['seed_selected']; agreement=sum(i is not None and p['balls'][i]==p['balls'][selected] for i in seed) if selected is not None else 0
 different=len({tuple(p['balls'][i]) if i is not None else () for i in seed})>1
 options=[]
 for j in compat:
  b=bootstrap(p,j,vs); b.update({'plant_sha256':p['hashes'][j],'distance':dist(p['tokens'][selected],p['tokens'][j]),'class_posterior':float(F(p['weights'][j])/total)})
  b['classification_without_reversal']=classify(8,True,agreement,different,False,b['distance']>9,b['interval'][0] if b['interval'] else None,b['delta'],b['seed_sd']);options.append(b)
 result={'tag':tag,'draws':p['draws'],'draw_total':draws,'classes':n,'positive_classes':sum(F(v)>0 for v in p['weights']),'selected_hash':p['hashes'][selected] if selected is not None else None,'seed_hashes':[p['hashes'][i] if i is not None else None for i in seed], 'agreement':agreement,'different_seed_balls':different,'compatible_count':len(compat),'options':options,'classification_without_reversal':'DISCOVERY' if not info['planted_class_discovered'] else (options[0]['classification_without_reversal'] if len(options)==1 else 'AMBIGUOUS_OR_INCOMPATIBLE')}
 results.append(result)
out={'results':results,'vector_count':len(vs),'multiplicity_total':sum(m for _,m in vs),'ordered_histogram_exact_match':True,'toy_cdf_quantile_exact_match':True}
dump(G/'own_measurements.json',out)
print(json.dumps(out,indent=2))
