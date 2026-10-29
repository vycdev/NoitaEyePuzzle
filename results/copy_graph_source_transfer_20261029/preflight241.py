"""Expected rejection controls for physical/provenance corruption; no production data."""
from common241 import *
from validate241 import physical,reconstruct
import copy
clock('stage2_before_negative_provenance_controls')
q=next(q for q in rows('pilot_packets.jsonl') if q['c']==4)
physical(q)
checks=[]
for name,mutate in [('quota',lambda z:z.update(K=z['K']+1)),('cyclic_lineage',lambda z:z['copy_events'][0].update(source_body=z['copy_events'][0]['body'])),('duplicate_destination',lambda z:z['copy_events'].append(copy.deepcopy(z['copy_events'][0]))),('corrupt_key',lambda z:z['key']['deck'].__setitem__(0,z['key']['deck'][1])),('corrupt_ciphertext',lambda z:z['S'][0].__setitem__(0,(z['S'][0][0]+1)%83))]:
    z=copy.deepcopy(q);mutate(z)
    try:physical(z)
    except (AssertionError,KeyError):checks.append(name)
    else:raise AssertionError('Corruption not rejected: '+name)
assert len(checks)==5
save('NEGATIVE_PROVENANCE_CONTROLS.json',dict(status='PASS',expected_rejections=checks,valid_control=True,production_data_used=False))
save('IMPLEMENTATION_NOTES.json',dict(preproduction_corrections=['Coordinate-only topology generation initially invoked a plaintext prefix-tree check on its zero dummy values; coordinate-only mode now skips only that content check and is independently regenerated.', 'Report rehearsal assertion used lowercase step241 although the valid exported title is Step241; assertion corrected, report renderer unchanged.'],unexpected_scientific_check_failures=0,old224_exposure=read('EXPOSURE.json')))
clock('stage2_negative_provenance_checkpoint_PASS')
