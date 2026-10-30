#!/usr/bin/env python3
"""Supplemental artificial-only validation; does not access Eye input or comparison receipts."""
import copy, hashlib, importlib.util, itertools, json, time
from pathlib import Path
P=Path('results/eye_first_hazard_independent_recount_20261030'); G=P/'generated'
spec=importlib.util.spec_from_file_location('frozen472',P/'recount472.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
t0=time.monotonic()
bodies=[]
for i in range(9):
 b=[472000000+k for k in range(25)]+[472010000+1000*i+k for k in range(95)]
 bodies.append(b)
# Hand-set a first return and later recurrence on a dyad, with the first masked.
bodies[1][26]=bodies[0][26];bodies[1][30]=bodies[0][30]
passages=[]
for k,(i,j) in enumerate(list(itertools.combinations(range(9),2))[:18]):
 a=40+k%5; b=70+k%5; length=5
 arrows=sorted(set(zip(bodies[i][a:a+length],bodies[j][b:b+length])))
 passages.append(dict(id=f'P{k+1:02}',i=i,j=j,start=a,end=a+length,other_start=b,other_end=b+length,offset=b-a,length=length,arrows=[list(x) for x in arrows],distinct=len(arrows),literal_equalities=sum(x==y for x,y in zip(bodies[i][a:a+length],bodies[j][b:b+length]))))
fixture={'messages':{name:{'values':[472900000+i]+bodies[i]} for i,name in enumerate(m.N)},'passages':passages}
path=G/'supplement_fixture.json';m.dump(path,fixture)
loaded=json.loads(path.read_text()); projection=m.project(loaded);assert projection==bodies
endpoint=m.masks(projection,loaded['passages'],True);assert len(passages)==18
# Independent reconstruction from endpoint ranges, including passages with deleted partners.
independent=[set() for _ in range(9)]
for q in loaded['passages']:
 for k in range(q['length']):
  independent[q['i']].add(q['start']+k);independent[q['j']].add(q['other_start']+k)
assert endpoint==independent
out=m.build(projection,loaded['passages'],True);prose=m.report(out)
assert len(out)==9 and [len(out[k]['pair_set']) for k in (0,3,6)]==[36,35,21]
assert all(out[8]['masks'][i]==sorted(set(range(m.CUT[i]))|independent[i]) for i in range(2,9))
m.dump(G/'supplement_projection.json',projection);m.dump(G/'supplement_counts.json',out);(G/'supplement_report.md').write_text(prose)
# Empty-storage reconstruction: read only serialized synthetic projection and witness records,
# independently reconstruct masks and take the separate event-list route.
reloaded=json.loads((G/'supplement_projection.json').read_text());witness=json.loads(path.read_text())['passages']
new=[set() for _ in range(9)]
for q in witness:
 for idx,start in ((q['i'],q['start']),(q['j'],q['other_start'])):
  for pos in range(start,start+q['length']):new[idx].add(pos)
rebuilt=m.compute(reloaded,new,'list');assert rebuilt==json.loads((G/'supplement_counts.json').read_text()) and m.report(rebuilt)==(G/'supplement_report.md').read_text()
# All witnesses must fail when arrows or bounds are corrupted.
rejected=0
for k in range(18):
 for field in ('arrows','end'):
  mutant=copy.deepcopy(witness)
  if field=='arrows':mutant[k][field][0][1]+=1
  else:mutant[k][field]=10000
  try:m.masks(reloaded,mutant,True)
  except (AssertionError,IndexError):rejected+=1
  else:raise AssertionError((k,field))
assert rejected==36
# Exercise exact comparison with mock claims only, including disagreement and undefined values.
def compare(setting,claims):
 s=setting['summary'];return {k:{'computed':s[k],'claimed':v,'equal':s[k]==v} for k,v in claims.items()}
comparison=compare(out[0],{'h1_4':out[0]['summary']['h1_4'],'h5_8':'5/124','H':None})
assert comparison['h1_4']['equal'] and not comparison['h5_8']['equal']
allmasked=m.compute(projection,[set(range(120)) for _ in range(9)],'list')[2]
assert allmasked['summary']['h1_4'] is None and allmasked['summary']['h5_8'] is None and allmasked['summary']['H'] is None
receipt={'status':'pass','synthetic_only':True,'witnesses':18,'witness_mutations_rejected':rejected,'pair_set_sizes':[36,35,21],'both_reducers_and_independent_endpoint_rebuild_agree':True,'exact_mock_comparison':comparison,'undefined_hazards_checked':True,'seconds':round(time.monotonic()-t0,6),'eye_target_reads':0}
m.dump(P/'SYNTHETIC_SUPPLEMENT_472.json',receipt)
