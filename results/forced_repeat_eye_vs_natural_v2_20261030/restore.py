"""Restore only the exact pinned synthetic/public closure; never read Eye input."""
import pathlib,json,hashlib,shutil
P=pathlib.Path(__file__).resolve().parent;R=P.parents[1]
def pin(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
rows=json.loads((P/'INPUT_PINS.json').read_text())
for row in rows:
 if row['destination']=='stage2-only prior fixtures':continue
 src=R/row['source'];dst=R/row['destination']
 assert src.resolve().is_relative_to(R) and dst.resolve().is_relative_to(P)
 expected={k:row[k] for k in ['bytes','sha256']}
 assert pin(src)==expected,src
 if dst.exists():assert pin(dst)==expected,dst
 else:
  dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
print('PASS: exact prior source/code/book closure restored or verified; no Eye read')
