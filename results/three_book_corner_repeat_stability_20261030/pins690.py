import hashlib,json,pathlib
import measure690 as m,pilot690 as p
p.clock('dependency_auth_before');out={}
for study in ('644','661'):
 folder=p.FOLDERS[study];auth=json.loads((m.D.parent/folder/'AUTHENTICATION.json').read_text());entries=(auth['code']+auth['generated']) if study=='644' else auth['files'];ok=[];missing=[];bad=[]
 for e in entries:
  path=p.ROOT/e['path']
  if not path.is_file():missing.append(e['path']);continue
  h=hashlib.sha256(path.read_bytes()).hexdigest()
  if h!=e['sha256'] or path.stat().st_size!=e['bytes']:bad.append(e['path'])
  else:ok.append(e['path'])
 out[study]={'checked':len(ok),'missing':missing,'mismatched':bad}
(m.D/'DEPENDENCY_PINS.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');p.clock('dependency_auth_checkpoint');print(json.dumps(out))
