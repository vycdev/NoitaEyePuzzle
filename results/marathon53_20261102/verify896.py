from common896 import *
clock('delivery_checks_before');t=time.monotonic();freeze=read(D/'FREEZE.json')
for path,h in freeze['pins'].items():assert sha(D/path)==h,('FROZEN_SOURCE',path)
for path,h in freeze['native'].items():assert sha(D/path)==h,('FROZEN_NATIVE',path)
s=read(D/'SCREEN.json');sel=read(D/'PILOT.json')['survivors'];assert len(sel)==6
for law in sel+['REF']:
 for arm,n in [('REAL',1024),('NONE',512),('759',512)]:assert s['groups'][law+'__'+arm]['n']==n
assert s['label']=='SMALL_KEY_PARTIAL'and all(v['label']=='SMALL_KEY_PARTIAL'for v in s['parts'].values())
for law,v in s['parts'].items():assert v['half_REF_clauses']==dict(LATE5=True,CMm5=True,JOINT51=False)and v['vs_NONE']['p']<.002
assert read(D/'RECHECK.json')['passed']and read(D/'CONTROLS.json')['passed']and read(D/'CLOSE.json')['passed']
for item in read(D/'GENERATED_MANIFEST.json')['files']:
 p=D/item['path'];assert p.stat().st_size==item['bytes']and sha(p)==item['sha256'],('GENERATED_MANIFEST',str(p))
required=['PROPOSALS.md','FORECASTS.json','NULLS.json','CONTROLS.json','PILOT.json','SCREEN.json','RECHECK.json','KEY_BITS.json','CLOCK.jsonl']
assert all((D/f).is_file()for f in required)
assert read(D/'CLOSE.json')['machine_seconds']<2700
checkpoint('delivery_checks_complete',seconds=time.monotonic()-t,pins=len(freeze['pins']),native_pins=len(freeze['native']),screen_cells=21,corner_rows=read(D/'RECHECK.json')['corner_rows'],passed=True)
