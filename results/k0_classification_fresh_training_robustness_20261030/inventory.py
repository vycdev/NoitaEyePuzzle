"""Post-computation input/code verification and ignored-bulk manifest."""
from common import *
from saved_vector import read_json

def run():
 clock('Delivery before closed-writer inventory')
 for seal in ['INPUT_PINS.json','CODE_FREEZE.json','DELIVERY_CODE_SEAL.json']:
  for p in load(seal)['files']:assert pin(p['path'])==p,p['path']
 names=['pilot','pilot_reconstruction','c0','c0_reconstruction','c1','c1_reconstruction','c2','c2_reconstruction'];calls=0;mx=0.;objectives=0.;costs={}
 for name in names:
  base=CODE/'generated'/name;z=read_json(base/'RESULT.json');certs=list(rows(base/'generated/fit_certificates.jsonl'))
  assert len(certs)==4662 and all(c['max_abs_gradient']<=1e-8 and c['converged'] for c in certs)
  calls+=len(certs);mx=max(mx,z['fits']['max_independent_gradient'],max(c['max_abs_gradient'] for c in certs));objectives=max(objectives,z['fits']['max_objective_gap']);costs[name]=read_json(base/'COMPLETE.json')['elapsed_seconds']
 assert calls==37296
 save('NUMERICAL_TOTALS.json',dict(scientific_numerical_calls_including_pilot_and_regeneration=calls,original_main_calls=3*4662,original_pilot_calls=4662,regenerated_calls=4*4662,failed_calls=0,max_certificate_or_independent_gradient=mx,max_independent_objective_gap=objectives,full_cohort_runtimes_seconds=costs,all_input_and_code_seals_unchanged=True))
 files=[]
 for p in sorted((CODE/'generated').rglob('*')):
  if not p.is_file():continue
  h=hashlib.sha256()
  with p.open('rb') as f:
   for block in iter(lambda:f.read(4*1024*1024),b''):h.update(block)
  files.append(dict(path=str(p.relative_to(CODE)),bytes=p.stat().st_size,sha256=h.hexdigest()))
 save('GENERATED_MANIFEST.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=files,total_files=len(files),total_bytes=sum(p['bytes'] for p in files),writers_stopped=True,commands='REPRODUCE.md and MAIN_SELECTORS_FROZEN.json',all_bulk_ignored=True))
 clock('Delivery inventory complete checkpoint')
if __name__=='__main__':run()
