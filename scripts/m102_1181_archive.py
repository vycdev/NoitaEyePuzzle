"""Recover exact original resource receipts after two own log tags collided.

The append-only CHILDREN journal retains every original supervisor field.
Only logs containing the supervisor's single line can be reconstructed; byte
hash equality is mandatory. No historical research record is edited.
"""
from m102_1181_common import *
rows=[json.loads(x) for x in (R/'CHILDREN1181.jsonl').read_text().splitlines()];receipts=[]
keys=['queue_wait_seconds','reason','returncode','seconds','cap_seconds','memory_cap_bytes','peak_rss_bytes','wait4_ru_maxrss','wait4_rss_bytes','reaped','successful_libproc_samples','max_consecutive_faults','last_errno','self_report','command']
for i,row in enumerate(rows):
 for what in ('log','receipt'):
  old=row[what];p=ROOT/old['path']
  if p.exists() and pin(p)['sha256']==old['sha256']:continue
  obj={k:row[k] for k in keys};raw=('OWN_CHILD_LIMIT '+json.dumps(obj)+'\n' if what=='log' else json.dumps(obj,indent=2)+'\n').encode()
  assert hashlib.sha256(raw).hexdigest()==old['sha256'],(i,what,'Cannot reconstruct exact bytes')
  q=G/f'logs/archived_initial/{i}_{Path(old["path"]).name}';q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw);receipts.append(dict(record_index=i,kind=what,original=old,archival=pin(q),byte_exact=True))
write(R/'RECEIPT_ARCHIVE1181.json',dict(reason='Initial and v2 A1 passes reused a1_NAME tags. Original audit bytes were restored from the immutable journal into owned archive paths, not replaced or silently regraded. All subsequent child logs have a collision-free generation suffix.',recovered=receipts))
print('Recovered',len(receipts),'original byte-exact log/monitor files')
