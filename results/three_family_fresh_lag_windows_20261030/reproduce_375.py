#!/usr/bin/env python3
import hashlib,json
from pathlib import Path
import study_375 as s

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
freeze=json.loads((s.O/'FREEZE.json').read_text())
for p,h in freeze['files'].items():assert digest(s.O/p)==h,p
for v in json.loads((s.O/'DEPENDENCIES.json').read_text())['files']:
 p=Path(v['path']);assert p.stat().st_size==v['bytes'] and digest(p)==v['sha256'],p
root=s.G/'reproduction';root.mkdir(exist_ok=False)
for label,base,n in [('pilot',375010000,8),('main',375100000,32)]:
 ids=s.select(base,n);dest=root/label;groups,rows=s.draw_and_write(dest,ids)
 seal=json.loads((s.O/(label.upper()+'_SEAL.json')).read_text())
 assert all(digest(dest/k)==v for k,v in seal['scientific_hashes'].items())
 s.finalizer(dest/'rows.json',groups,ids);s.analyse(dest,groups,rows)
 for name in ('groups.json','rows.json','draws.json','report.json'):
  assert digest(dest/name)==digest(s.G/label/name),name
 print(label,'PASS',flush=True)
