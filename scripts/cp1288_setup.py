"""Restore pure frozen helpers from Git, without importing historical runtimes.

Run in a fresh output checkout before the staged commands. Existing anchors
and historical receipts are preserved. Graded ignored development packets and
warm tables remain explicit hash-pinned input dependencies, not silently
substituted new fits.
"""
import datetime,hashlib,json,pathlib,subprocess,time
ROOT=pathlib.Path(__file__).resolve().parents[1];G=ROOT/'generated/cp1288'
for suffix in ('','tmp','cache','frozen','inputs','answers','outputs','books'):(G/suffix).mkdir(parents=True,exist_ok=True)
if not(G/'anchor.json').exists():
 (G/'anchor.json').write_text(json.dumps(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic()))+'\n')
pins=json.loads((ROOT/'results/tccore_1268_20261110/PINS1268.json').read_text())['pins']
for p in pins:
 if '/frozen/'not in p['path']:continue
 target=G/'frozen'/pathlib.Path(p['path']).name
 if target.exists():
  assert hashlib.sha256(target.read_bytes()).hexdigest()==p['sha256'];continue
 source='scripts/'+target.name
 revisions=['679f53478']+subprocess.check_output(['git','log','--all','--format=%H','--',source],cwd=ROOT,text=True).splitlines()
 found=None
 for revision in dict.fromkeys(revisions):
  try:b=subprocess.check_output(['git','show',revision+':'+source],cwd=ROOT,stderr=subprocess.DEVNULL)
  except subprocess.CalledProcessError:continue
  if hashlib.sha256(b).hexdigest()==p['sha256']:found=b;break
 assert found is not None,('FROZEN_HELPER_NOT_IN_GIT',source,p['sha256'])
 target.write_bytes(found)
dependencies=ROOT/'results/tcpool_1288_20261110/INPUT_DEPENDENCIES.json'
if dependencies.exists():
 missing=[]
 for p in json.loads(dependencies.read_text())['files']:
  path=ROOT/p['path']
  if not path.exists():missing.append(p['path']);continue
  assert hashlib.sha256(path.read_bytes()).hexdigest()==p['sha256'],('DEV_INPUT_HASH',p['path'])
 if missing:
  raise SystemExit('Exact graded development dependencies missing; retrieve retained ignored packets from owner lane2 archive. Public prose can be restored with wf1261_restore.py / wd1259_regenerate.py, but new wall-capped warm fits are not bit-identical historical tables: '+', '.join(missing))
print('TCPOOL helper restoration and available graded input hashes pass')
