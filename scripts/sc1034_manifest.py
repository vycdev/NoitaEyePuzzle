"""Authenticate only task-owned ignored bulk, in small committed manifest parts."""
from sc1034_common import *
clock('stage6_manifest_start');files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
parts=[]
for i,start in enumerate(range(0,len(files),2000)):
 p=R/f'GENERATED_MANIFEST1034_PART{i:02}.json';write(p,dict(files=files[start:start+2000]));parts.append(pin(p))
write(R/'GENERATED_MANIFEST1034.json',dict(files=len(files),bytes=sum(p['bytes']for p in files),parts=parts,regeneration='See REPRODUCE1034.md; snapshots, allseeds, pins and committed freeze are recorded; scientific streams were sealed before independent grading; no fresh gate or naming run was admitted.',ignored_root=str(G.relative_to(ROOT)),bulk_contains='Pinned copied action tables, compiled serial census binary, copied null library, public reserved books, exact input/output streams, null ciphertexts and certificates, independent physical root checks, audit metadata. No private fixture or historical Eye answer.'))
clock('stage6_manifest_complete',files=len(files),bytes=sum(p['bytes']for p in files),parts=len(parts))
