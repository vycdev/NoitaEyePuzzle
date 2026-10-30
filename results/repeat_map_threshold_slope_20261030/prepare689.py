import pathlib,json,hashlib,shutil,datetime
D=pathlib.Path(__file__).resolve().parent; root=D.parents[1];G=D/'generated';G.mkdir(exist_ok=True);F=G/'factory';F.mkdir(exist_ok=True)
old=root/'results/repeat_map_delay_tension_20261030';remote=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/old.relative_to(root)
mani=json.load(open(old/'GENERATED_MANIFEST.json'));pins=[]
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for c in iter(lambda:f.read(1048576),b''):h.update(c)
 return h.hexdigest()
for r in mani['files']:
 marker='results/repeat_map_delay_tension_20261030/generated/public/'
 if r['path'].startswith(marker):
  src=remote/'generated/public'/r['path'][len(marker):];assert src.stat().st_size==r['bytes'] and digest(src)==r['sha256'];dst=F/'generated/public'/r['path'][len(marker):];dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);pins.append({'path':str(src),'bytes':r['bytes'],'sha256':r['sha256']})
assert pins
for p in (old/'reused611').rglob('*'):
 if p.is_file() and '__pycache__' not in p.parts:
  dst=F/'reused611'/p.relative_to(old/'reused611');dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(p,dst);assert digest(dst)==digest(p)
shutil.copyfile(old/'worker661.cjs',F/'worker661.cjs')
controls=['analysis689.py','rebuild689.py','controls_full689.py','audit689.py']
v={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'factory':'byte-copy of committed 661 worker and reused611 closure; public source copies verified against 661 generated manifest','public_pins':pins,'factory_files':sum(p.is_file() for p in F.rglob('*')),'frozen_analysis':{n:digest(D/n) for n in controls},'thresholds':{str(p):[(p*x+99)//100 for x in (363,111,252)] for p in (100,95,90,80,70)},'policy':'synthetic carriers only; sample chosen by fixed storage order, independent of event values'}
(D/'FREEZE.json').write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
