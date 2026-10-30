import json,hashlib,datetime
from pathlib import Path
import main583 as m
P=m.P;G=m.G
# Finalizers are pure and do not touch Eye data or launch subsequent stages.
def finalizer(control,power,forecast):
 if not control:return 'FAILED_CONTROL'
 if power<.8:return 'UNPOWERED'
 if forecast>=5400:return 'BUDGET_STOP'
 return 'PASS'
assert [finalizer(False,1,0),finalizer(True,.79,0),finalizer(True,.8,5400),finalizer(True,.8,5399)]==['FAILED_CONTROL','UNPOWERED','BUDGET_STOP','PASS']
rows=json.loads((G/'rows.json').read_text());out={}
for source in ('factory','U3'):
 for fam in ('K0','TC6'):
  for kind in ('carrier','null'):
   subset=[x for x in rows if (x['source'],x['family'],x['kind'])==(source,fam,kind)];key='/'.join((source,fam,kind));out[key]={}
   for L in ('16','24','32'):
    out[key][L]={'eligible_window_count_per_group_band':m.qr([sum(x['lengths'][L]['eligible_windows_by_body']) for x in subset]),'eligible_comparison_count_band':m.qr([x['lengths'][L]['eligible_pairs'] for x in subset])}
   if kind=='null':out[key]['attempts_max']=max(max(x['null_attempts']) for x in subset)
pins=json.loads(Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/lf4_k0_fresh_replication_20261030/FACTORY_PINS.json').read_text())['pins'];checked={}
for path,expected in pins.items():
 f=m.F/path
 if f.exists():checked[path]=hashlib.sha256(f.read_bytes()).hexdigest()==expected
 else:checked[path]='missing'
extra=Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/lf4_k0_fresh_replication_20261030/encoders.cjs');checked['570 encoders.cjs']=hashlib.sha256(extra.read_bytes()).hexdigest();assert all(v is True for k,v in checked.items() if k!='570 encoders.cjs')
manifest={}
for f in sorted(G.rglob('*')):
 if f.is_file():
  b=f.read_bytes();manifest[str(f.relative_to(G))]={'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
m.save(P/'EXTRA.json',{'eligible_distributions':out,'finalizer_tests':['FAILED_CONTROL','UNPOWERED','BUDGET_STOP','PASS'],'factory_pins_verified':checked,'concurrency_exception':'A 0.8-second fixture rerun overlapped the pilot slow check after editing the oracle; single-worker rule was breached briefly.'});m.save(P/'GENERATED_MANIFEST.json',manifest);m.clock('closeout checks checkpoint')
