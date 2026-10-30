#!/Users/vycdev/eyeloop/venv/bin/python
import pathlib,json,hashlib
A=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle');B=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3');a=A/'results/r63_held_out_card_20261030';b=B/'results/dice_parity_lock_20261030';entries=[]
def add(path,expected=None,size=None,kind=None):
 data=path.read_bytes();digest=hashlib.sha256(data).hexdigest();assert (expected is None or digest==expected) and (size is None or len(data)==size),(str(path),digest,expected);entries.append({'path':str(path),'bytes':len(data),'sha256':digest,'expected':expected,'kind':kind})
m=json.loads((a/'GENERATED_MANIFEST.json').read_text())
for e in m['files']:
 if '/generated/public/' in e['path']:add(A/e['path'],e['sha256'],e['bytes'],'644 source manifest')
pins=json.loads((b/'INPUT_PINS.json').read_text())
for e in pins['files']:add(B/e['path'],e['sha256'],e['bytes'],'662 source/dependency pin')
for name,h in pins['copied'].items():add(b/name,h,None,'662 copied dependency pin')
for path in [a/'PROTOCOL_644.json',a/'MAIN_ALLOCATION.json',a/'reused611/second599.py',a/'worker621.cjs',b/'PROTOCOL.json',b/'MAIN_JOBS_1024.json',b/'PROTOTYPES.json',b/'discover646.cjs']:add(path,kind='historical closure; recorded hash')
print(json.dumps({'status':'PASS','files':entries},indent=2))
