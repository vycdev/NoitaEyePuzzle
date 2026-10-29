"""Deterministic global bijection control through the production reducer."""
import sys
import run_360 as R
R.clock('global relabel start')
tag=sys.argv[1];obs=R.read(R.G/(tag+'_observations.jsonl'));base=[v for v in obs if v['quota']==[0,1]];perm=[(2*x+7)%83 for x in range(83)]
packets=[[ [perm[x] for x in body] for body in v['S']] for v in base]
d=R.node_detect(packets,tag+'_global_bijection');other=[]
for v,s,z in zip(base,packets,d):
 n={**v,'S':s,'H':z['H'],'cuts':z['cuts'],'score':R.score(s,z['H'])};assert n['score']==v['score'];other.append(n)
# Repeat each baseline row at every quota only to exercise the real reducer; no damage inferred.
rows=[]
for v in other:
 for q in R.D.QUOTAS:rows.append({**v,'quota':list(q)})
a=R.tables(rows)
for group in a:
 for k in R.KEYS:
  expected=sum((v['score']['joint'] if k=='joint' else v['score']['hits'][k]) is True for v in base if group=='pooled' or group==v['language'] or group=='book:'+str(v['book']['id']))
  assert a[group]['0/1']['floors'][k]['hit']==expected
R.dump(R.G/(tag+'_relabel.json'),{'status':'PASS','groups':len(base),'bijection':'(2*x+7) mod 83','scope':'baseline packet six floors and all raw graph scores','all_reducer_groups':'PASS'})
R.clock('global relabel checkpoint')
