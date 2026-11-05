"""Final reservation/source-hash checks and explicit CL certificate controls."""
from rt1037_common import *
import re

clock('pre-fresh source hash validation')
receipt=read(R/'RESERVATIONS1037.json');audit=read(G/'AUDIT_REFRESH1037.json')
assert receipt['metadata_files']>=1000
assert set([1004,*range(1006,1037)])-{1009}<=set(receipt['numbered_coverage'])
collisions=[]
for book in receipt['books']:
    hashes=[book['raw']['sha256'],book['normalized_sha256'],book['collapsed_sha256']]
    for field in audit['fields']:
        if 'skeleton_census_1034_' in field['path']:continue
        for h in hashes:
            if h in json.dumps(field['value']):collisions.append(dict(book=book['book'],path=field['path'],sha256=h))
assert not collisions
receipt['raw_normalized_collapsed_hash_collisions_outside1034']=collisions
receipt['metadata_name_exclusions']='Eye/menu/input/output/answer-named files; source/reservation/gate/model metadata retained'
receipt['hash_validation_utc']=dt.datetime.now(dt.timezone.utc).isoformat()
write(R/'RESERVATIONS1037.json',receipt)
subprocess.run([PY,str(ROOT/'scripts/rt1037_certificate_controls.py')],check=True)
subprocess.run([PY,str(ROOT/'scripts/rt1037_gate.py')],check=True)
