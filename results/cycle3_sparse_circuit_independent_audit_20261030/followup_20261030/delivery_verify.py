# Reporting-only post-freeze comparison; it does not build or solve formulas.
import json,hashlib,itertools,os,pathlib
P=pathlib.Path(__file__).parent; E=P/'generated'/'empty_rebuild';R=pathlib.Path(os.environ['AUDIT_PRODUCER'])
read=lambda p:json.loads(p.read_text())
hashfile=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
f=read(P/'FREEZE.json');assert all(hashfile(P/name)==value for name,value in f['sha256'].items())
a=read(P/'CENSUS_SEAL.json');b=read(E/'CENSUS_SEAL.json')
assert all(a[k]==b[k] for k in ('fibres','legal_keys','nonempty','empty','sum'))
assert a['unused_component']==read(E/'UNUSED.json')['count']==150
for name in ('ORIGINAL_RECONSTRUCTION_SEAL.json','OWN_CERTIFICATE_SEAL.json'):
 x=read(P/name)['rows'];y=read(E/name)['rows'];assert len(x)==len(y)==16
 for i,j in zip(x,y):
  fields=('seed','arm','packet_hash','cnf_hash','full_signed_clause_check','output_hash','actual_output_hash','expected_output_hash') if name.startswith('ORIGINAL') else ('seed','arm','status','packet_hash_match','physical','owned_full_assignment','variables','clauses')
  assert all(i[k]==j[k] for k in fields)
assert read(P/'NUMERICAL_COMPARISON.json')==read(E/'NUMERICAL_COMPARISON.json')
rows=[{'cipher':list(t),'physical_keys':a['fibres'][','.join(map(str,t))]['count']} for t in itertools.product(range(4),repeat=4)]
raw=(json.dumps(rows,sort_keys=True,indent=2)+'\n').encode();manifest=next(x for x in read(R/'GENERATED_MANIFEST.json')['files'] if x['path']=='generated/barrier_fibres.json');assert hashlib.sha256(raw).hexdigest()==manifest['sha256'] and len(raw)==manifest['bytes']
output={'frozen_source_hashes':'all match','256_fibre_key_set_hashes':'all match','unused_component_keys':150,'16_own_assignments':'all match','16_original_cnf_and_output_hashes':'all match','numerical_report':'identical','barrier_count_file_manifest_hash':'matched','no_solver_timing_rerun':True}
(P/'DELIVERY_REBUILD.json').write_text(json.dumps(output,sort_keys=True,indent=2)+'\n')
