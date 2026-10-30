#!/Users/vycdev/eyeloop/venv/bin/python
import hashlib,json,pathlib,shutil
D=pathlib.Path(__file__).resolve().parent; R=D.parents[1]; S=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10'); base='results/r63_fine_strength_sweep_20261030/'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
m=json.loads((R/base/'GENERATED_MANIFEST.json').read_text()); checked=[]
for x in m['files']:
 if not x['path'].startswith(base+'generated/closure/'): continue
 p=S/x['path']; ok=p.is_file() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256']; checked.append({'path':x['path'],'ok':ok})
 if ok:
  q=D/'generated'/x['path'].split('/generated/',1)[1];q.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,q)
assert all(x['ok'] for x in checked),[x for x in checked if not x['ok']]
b=(R/base/'discovery651.py').read_bytes(); restored=b[:-1]+b'\n'+b[-1:]; assert sha(R/base/'discovery651.py')=='4354a633b6bc7f5151fa3aabc7f369e35eb4b74ea79616287431db1c78c05086'; assert hashlib.sha256(restored).hexdigest()=='d2443eadee91545307c8e748f6525917f0227cf71e536b58804c6226d23fa216'
(D/'AUTH_CLOSURE.json').write_text(json.dumps({'files':checked,'frozen_discovery_difference':'one extra final blank line; authenticated by reconstruction','committed_hash':sha(R/base/'discovery651.py'),'reconstructed_hash':hashlib.sha256(restored).hexdigest()},indent=2)+'\n')
print('authenticated',len(checked),'closure files')
