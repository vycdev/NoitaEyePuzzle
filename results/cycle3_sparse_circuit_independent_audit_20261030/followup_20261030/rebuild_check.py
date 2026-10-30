import json,hashlib,itertools
from audit import P,G,dump,actions
R=P.parent/'cycle3_sparse_trajectory_factorization_20261030';E=G/'empty_rebuild'
load=lambda x:json.loads(x.read_text())
a=load(P/'CENSUS_SEAL.json');b=load(E/'CENSUS_SEAL.json');assert all(a[k]==b[k] for k in ('fibres','legal_keys','nonempty','empty','sum'))
assert load(P/'UNUSED.json')==load(E/'UNUSED.json')
x=load(P/'ORIGINAL_RECONSTRUCTION_SEAL.json')['rows'];y=load(E/'ORIGINAL_RECONSTRUCTION_SEAL.json')['rows']
for i,j in zip(x,y):
 for k in ('seed','arm','packet_hash','cnf_hash','full_signed_clause_check','output_hash','actual_output_hash','expected_output_hash'):assert i[k]==j[k]
assert load(P/'NUMERICAL_COMPARISON.json')==load(E/'NUMERICAL_COMPARISON.json')
rows=[{'cipher':list(t),'physical_keys':a['fibres'][','.join(map(str,t))]['count']} for t in itertools.product(range(4),repeat=4)]
p=G/'reconstructed_barrier_fibres.json';dump(p,rows)
item=next(x for x in load(R/'GENERATED_MANIFEST.json')['files'] if x['path']=='generated/barrier_fibres.json');raw=p.read_bytes();assert len(raw)==item['bytes'] and hashlib.sha256(raw).hexdigest()==item['sha256']
dump(P/'REBUILD_COMPARISON.json',{'empty_rebuild':'passed','256_fibre_key_hashes':'identical','unused_150':'identical','16_original_cnf_and_output_hashes':'identical','numerical_report':'identical','reconstructed_barrier_count_file_manifest_hash':'identical','saved_barrier_file_contains':'packet counts only, not key sets'})
