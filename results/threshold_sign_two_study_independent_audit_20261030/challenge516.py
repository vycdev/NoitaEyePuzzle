#!/Users/vycdev/eyeloop/venv/bin/python
"""Post-seal actual-output wrong-family semantic challenge."""
import importlib.util,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent;G=R/'generated';s=importlib.util.spec_from_file_location('frozen',R/'audit516.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
data=json.loads((G/'score_projection.json').read_text()); good=json.loads((G/'sealed_result.json').read_text());bad=json.loads(m.dumps(good));
for stage in ('484pilot','484main'):
 rows=data[stage];nat={r['trial']:r['E8'] for r in rows if r['id']=='NAT'}
 for arm in m.A:
  pairs=[r['E8']-nat[r['trial']] for r in rows if r['id']==arm and r['E8'] is not None and nat[r['trial']] is not None];ab=sum(v>0 for v in pairs);be=sum(v<0 for v in pairs)
  for direction,k in (('above',ab),('below',be)):
   t=bad['tests'][stage][arm+':'+direction];t['raw_p']=float(m.tail(k,ab+be));t['above']=ab;t['below']=be
 bad['family']['484']='paired arm-minus-NAT sign tests'
blob=m.dumps(bad);(G/'wrong_family_rehashed.json').write_text(blob);digest=hashlib.sha256(blob.encode()).hexdigest();rejected=False
try:m.verify(data,json.loads(blob))
except AssertionError:rejected=True
assert rejected
(R/'WRONG_FAMILY_CHALLENGE.json').write_text(m.dumps({'sha256':digest,'rehash':'fresh digest of mutated output','semantic_recalculation':'REJECTED','scope':'actual 484 score projection, both stages'}))
