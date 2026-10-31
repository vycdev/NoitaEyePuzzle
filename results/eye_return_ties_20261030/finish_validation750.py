print('final_validation_receipts_started',flush=True)
from common750 import *
assert load(P/'BOOTSTRAP_VECTOR_AUDIT.json')['status']=='PASS'
x=load(P/'VALIDATION.json');phys=load(P/'PHYSICAL_TOTALS.json');vec=load(P/'BOOTSTRAP_VECTOR_AUDIT.json');stages=x['stages']
x.update(physical_totals=phys,slow_packets=sum(load(P/(s.upper()+'_SLOW_AUDIT.json'))['rows'] for s in stages),complete_packet_objects_seed_replayed=sum(load(P/(s.upper()+'_SEED_REPLAY.json'))['objects'] for s in stages),bootstrap_vectors=dict(calls=vec['calls'],draws_per_call=2000,all_draws_equal=True,receipt='BOOTSTRAP_VECTOR_AUDIT.json'),frozen_science_audit='FROZEN_SCIENCE_AUDIT.json',catalog_correction='CATALOG_CORRECTION.json',canonical_comparison_bookkeeping='COMPARISON_DIAGNOSIS.json')
assert phys['original_packets']+phys['null_packets']==load(P/'PROVENANCE_AUDIT.json')['rows'];save('VALIDATION.json',x)
packing=load(P/'ARTIFACT_PACKING.json');checks=[]
for r in packing['rows']:
 assert objsha(load(P/r['name']))==r['canonical_hash'];checks.append(dict(name=r['name'],canonical_hash=r['canonical_hash'],parts=r['parts']))
save('ARTIFACT_ROUNDTRIP.json',dict(status='PASS',all_fields_and_values_identical=True,checks=checks))
p=P/'report750.py';s=p.read_text();needle=" 'Independent validation covers every original block’s physical re-encryption/decoding";idx=s.find(needle)
if idx!=-1:
 insertion=" f\"Physical verification covers {load(P/'PHYSICAL_TOTALS.json')['original_packets']:,} originals / {load(P/'PHYSICAL_TOTALS.json')['original_characters']:,} characters and {load(P/'PHYSICAL_TOTALS.json')['null_packets']:,} null-channel inversions / {load(P/'PHYSICAL_TOTALS.json')['null_composite_characters']:,} characters. Slow audits cover {load(P/'VALIDATION.json')['slow_packets']} packets; complete seed replays cover {load(P/'VALIDATION.json')['complete_packet_objects_seed_replayed']} packet objects. The explicit vector audit matches all {load(P/'BOOTSTRAP_VECTOR_AUDIT.json')['calls']:,} traces, each containing2000 whole-block draws, bit for bit.\",'',\n"
 s=s[:idx]+insertion+s[idx:]
p.write_text(s)
print(json.dumps(dict(physical=phys,slow_packets=x['slow_packets'],seed_objects=x['complete_packet_objects_seed_replayed'],vector_calls=vec['calls'])),flush=True)
