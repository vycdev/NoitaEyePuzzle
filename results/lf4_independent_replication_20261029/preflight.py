#!/usr/bin/env python3
import hashlib,json,re,datetime
from pathlib import Path
O=Path(__file__).resolve().parent; root=Path('/Users/vycdev/code/NoitaEyePuzzle')
pins=json.loads((O/'INPUTS.json').read_text())['paths']; allowed={p['path']:p for p in pins}
entry=root/'results/marathon18_late_resync_20261029/source.cjs'; todo=[entry, root/'results/marathon18_late_resync_20261029/encoders.cjs']; seen=set(); missing=[]
while todo:
 p=todo.pop().resolve()
 if str(p) in seen: continue
 seen.add(str(p))
 if str(p) not in allowed: missing.append(str(p));continue
 raw=p.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=allowed[str(p)]['sha256']: raise ValueError(f'pin changed {p}')
 for s in re.findall(r"require\(['\"](\.[^'\"]+)['\"]\)",raw.decode()):
  dep=(p.parent/s).resolve()
  if not dep.suffix: dep=dep.with_suffix('.cjs')
  todo.append(dep)
 # Explicit ROOT-based requires in source and tc109.
 for s in re.findall(r"require\(ROOT\s*\+\s*['\"](/[^'\"]+)['\"]\)",raw.decode()): todo.append(root/ s.lstrip('/'))
 for s in re.findall(r"require\(['\"](/Users/vycdev/code/NoitaEyePuzzle/[^'\"]+)['\"]\)",raw.decode()): todo.append(Path(s))
for v in pins:
 p=Path(v['path']); b=p.read_bytes()
 if len(b)!=v['bytes'] or hashlib.sha256(b).hexdigest()!=v['sha256']:raise ValueError('pin changed '+str(p))
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'static_modules':sorted(seen),'unlisted_static_dependencies':sorted(missing),'all_pins_verified':True,'status':'PASS' if not missing else 'FAIL'}
(O/'PREFLIGHT.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
