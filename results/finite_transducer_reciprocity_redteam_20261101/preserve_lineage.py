"""Preserve original commit objects and verify frozen bytes, administrative only."""
import sys,json,hashlib,subprocess,datetime
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True)
pins=json.loads((D/'FROZEN_PINS.json').read_text());freeze=pins['freeze'];original='c7aad5008067b83128d8ef4ebafec2362a4c4cd8'
p=D/'ORIGINAL_DELIVERY_COMMIT.txt'
if p.exists():original=p.read_text().strip()
else:p.write_text(original+'\n')
raw=git('cat-file','commit',original);encoded=raw.encode();assert hashlib.sha1(b'commit '+str(len(encoded)).encode()+b'\0'+encoded).hexdigest()==original
checks={}
for rel,blob in freeze['blobs'].items():
 data=(ROOT/rel).read_bytes();actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest();checks[rel]=dict(original_blob=blob,current_blob=actual,equal=actual==blob)
assert all(x['equal'] for x in checks.values())
record=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),original_paper=pins['paper']['commit'],original_freeze=freeze['commit'],original_freeze_utc=freeze['utc'],original_delivery=original,original_delivery_utc=git('show','-s','--format=%cI',original).strip(),original_delivery_raw_commit=raw,current_head=git('rev-parse','HEAD').strip(),frozen_bytes=checks,all_frozen_bytes_equal=True,whole_task='USEFUL_PARTIAL_REQUIRED_RESERVE_GATE_FAILED_DISCOVERED_AFTER_MAIN')
(D/'DELIVERY_LINEAGE.json').write_text(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n')
print('All original freeze blobs unchanged:',len(checks),'original delivery',original)
