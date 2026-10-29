import json,sys,hashlib
from pathlib import Path
main=Path(sys.argv[1]); replay=Path(sys.argv[2]); targets={309100005,309100000}
def chosen(p):
 d={}
 with p.open('rb') as f:
  for line in f:
   r=json.loads(line)
   if r['trial'] in targets:d[(r['trial'],r.get('arm',r.get('id')),r.get('n',-1))]=hashlib.sha256(line).hexdigest()
 return d
a,b=chosen(main),chosen(replay);assert a==b and len(a)==1024
pairs={}
with main.open() as f:
 for line in f:
  r=json.loads(line)
  if r['kind']=='original':pairs.setdefault(r['trial'],[]).append((r['source_hash'],r['base_key_hash'],r['language']))
assert len(pairs)==8 and all(len(v)==2 and v[0]==v[1] for v in pairs.values())
print(json.dumps({'paired_groups':len(pairs),'replayed_lines':len(a),'targets':sorted(targets)}))
