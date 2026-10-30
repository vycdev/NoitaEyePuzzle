"""Static literal import walk, before factory execution; exact paths only."""
import re,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1]
def pin(p):
 b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
manifest=json.loads((D/'SOURCE_PINS.json').read_text());todo=[D/n for n in ['source.cjs','tc109.cjs','core.cjs','encoders.cjs']];seen=set();extra=[]
while todo:
 p=todo.pop().resolve()
 if p in seen:continue
 assert '/scratch/' not in str(p);seen.add(p);s=p.read_text()
 for root,rel in re.findall(r"require\((ROOT\+)?['\"]([^'\"]+)['\"]\)",s):
  if root:q=Path(str(ROOT)+rel)
  elif rel.startswith('.'):q=p.parent/rel
  else:continue
  q=q.resolve();assert q.suffix=='.cjs' and q.is_relative_to(ROOT),str(q)
  todo.append(q)
for p in sorted(seen):
 if str(p) not in manifest['pins']:extra.append(pin(p))
manifest['static_import_closure']=extra
manifest['static_import_policy']='literal require closure read before runtime; no module main entry points invoked; scientific source calls synthetic only'
(D/'SOURCE_PINS.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
print('static import closure',len(seen),'additional pins',len(extra))
