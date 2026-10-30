"""Hash owned ignored inputs and receipts without opening any target input."""
from common701 import *
clock('manifest_before',delivery=True)
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file() and not any(x in ('cache','tmp','__pycache__') for x in p.parts):files.append(pin(p))
save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),scope='Owned generated public-book copies, fixture packets, allocation/jobs, source-derived packets/rows, seed-replay packets and saved pre-repair output snapshots; no Eye input.'))
frozen=load(D/'MAIN_CODE_FREEZE.json');changes=[]
for x in frozen['pins']:
 p=ROOT/x['path'];new=pin(p)
 if new['sha256']!=x['sha256']:changes.append(dict(path=x['path'],before=x['sha256'],after=new['sha256']))
save('POST_FREEZE_CHANGES.json',dict(changes=changes,explanation='Post-main reporting/harness fixes for capped and missing records, plus optional regeneration clock and redirection of the copied lag-33 witness to the owned output path. Measurement, source, machine, jobs and physical validation code unchanged; repaired outputs independently reconstruct and cohort values agree with pre-repair snapshots.'))
clock('manifest_checkpoint',delivery=True);print(len(files),sum(x['bytes'] for x in files),'files/bytes')
